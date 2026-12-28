"""Create and audit both monthly Masters packages from the verified two-title extract."""
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
import io
import json
from pathlib import Path
import re
import shutil
import sqlite3
import sys
import tempfile
import zipfile

import chess.pgn
import zstandard as zstd

from scripts.masters_source import FIDE, TITLES
from scripts.verify_elite import require
from src.api.generate_manifest import calculate_sha256
from src.database.master_builder import MasterDatabase
from src.elite import GAMES, SHA, SIZE, URL, LICENSE, records, sha_stream
from src.parser.broadcasts import Mainline, rating
from src.parser.pgn_cleaner import CleanedGame

PREFIX = 'arcana_elite_masters_2026-11'
SPEEDS = ('ultrabullet','bullet','blitz','rapid','classical','unknown')


def speed(clock):
    if not re.fullmatch(r'\d+\+\d+', clock):
        return 'unknown'
    base, inc = map(int, clock.split('+'))
    return SPEEDS[sum(base+40*inc >= k for k in (30,180,480,1500))]


def parse(batch):
    result = []
    errors = Counter()
    for raw in batch:
        game = chess.pgn.read_game(io.StringIO(raw.decode()), Visitor=Mainline)
        if not game or game.errors or not game.variations or any(not m for m in game.mainline_moves()):
            errors['invalid'] += 1
            continue
        h = game.headers
        require(h.get('WhiteTitle') in TITLES and h.get('BlackTitle') in TITLES, 'Unexpected player')
        if h['Result'] not in ('1-0','0-1','1/2-1/2'):
            errors['unfinished'] += 1
            continue
        require(h['Site'].startswith('https://lichess.org/'), 'Invalid site')
        text = game.accept(chess.pgn.StringExporter(columns=None, variations=False, comments=False))
        row = CleanedGame(h['Event'],h['Site'],h['Date'],h['Round'],h['White'],h['Black'],h['Result'],
                          rating(h.get('WhiteElo')),rating(h.get('BlackElo')),h.get('ECO',''),
                          text.split('\n\n',1)[-1],text+'\n',h['Site'])
        result.append((row, speed(h.get('TimeControl','')), game.end().ply()))
    return result, errors


def selected(stream, counts, comparable):
    seen = set()
    queue = deque()

    def collect():
        rows, errors = queue.popleft().result()
        counts.update(errors)
        for row, pace, plies in rows:
            key = row.site.rstrip('/').split('/')[-1]
            if key in seen:
                counts['duplicate'] += 1
                continue
            seen.add(key)
            if comparable:
                if pace not in ('blitz','rapid','classical'):
                    counts['excluded_speed'] += 1
                    continue
                if plies < 20:
                    counts['short'] += 1
                    continue
            counts[pace] += 1
            yield row

    with ProcessPoolExecutor(max_workers=5) as pool:
        batch = []
        for raw in records(stream, counts):
            counts['raw'] += 1
            batch.append(raw)
            if len(batch) >= 128:
                queue.append(pool.submit(parse, batch))
                batch = []
                if len(queue) >= 12:
                    yield from collect()
            if counts['raw'] % 25000 == 0:
                print('validated input', counts['raw'], flush=True)
        if batch:
            queue.append(pool.submit(parse,batch))
        while queue:
            yield from collect()


def audit(dbpath, bundle, counts, comparable, elite=None):
    n = sum(counts.get(k, 0) for k in SPEEDS)
    observations = Counter()
    pair_counts = Counter()
    samples = {round((n-1)*i/999)+1 for i in range(1000)}
    with closing(sqlite3.connect(dbpath.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        require(db.execute('PRAGMA integrity_check').fetchall()==[('ok',)], 'Integrity')
        require(db.execute('SELECT count(*),count(distinct site) FROM games').fetchone()==(n,n), 'Count')
        observations['days'] = db.execute('SELECT count(distinct date) FROM games').fetchone()[0]
        if elite:
            db.execute('ATTACH DATABASE ? AS previous', (elite.resolve().as_uri()+'?mode=ro',))
            observations['overlap'] = db.execute('SELECT count(*) FROM (SELECT site FROM main.games INTERSECT SELECT site FROM previous.games)').fetchone()[0]
        with zipfile.ZipFile(bundle) as arc, arc.open(bundle.stem) as pgn:
            for idx, a, b, text in db.execute('SELECT id,white_elo,black_elo,pgn FROM main.games ORDER BY id'):
                data = (text+'\n').encode()
                require(data == pgn.read(len(data)), idx)
                tags = dict(re.findall(r'^\[(\w+) "(.*)"\]$',text,re.M))
                w, k = tags['WhiteTitle'], tags['BlackTitle']
                require(w in TITLES and k in TITLES, idx)
                pair_counts[w+'-'+k] += 1
                if w in FIDE and k in FIDE:
                    observations['both_fide'] += 1
                if not a or not b or min(a,b) < 2400:
                    observations['outside_rating'] += 1
                pace = speed(tags.get('TimeControl',''))
                observations[pace] += 1
                require(not comparable or pace in ('blitz','rapid','classical'), idx)
                if idx in samples:
                    game = chess.pgn.read_game(io.StringIO(text))
                    require(game and not game.errors and game.end().ply() >= (20 if comparable else 1), idx)
                    observations['replayed'] += 1
            require(not pgn.read(1) and observations['replayed']==len(samples), 'Sample')
        for pace in SPEEDS:
            require(counts.get(pace, 0) == observations[pace], pace)
    return dict(checks=observations,pairs=pair_counts)


def package(output, comparable=False, elite=None, *, month='2026-11', checksum=SHA,
            size=SIZE, games=GAMES, origin=URL):
    source = json.loads((output/'source.json').read_text())
    require((source['sha256'],source['bytes'],source['stats']['raw']) == (checksum,size,games), 'Wrong input')
    raw = output/'trabajo'/'players.pgn.zst'
    require(calculate_sha256(str(raw)) == source['selected_sha256'], 'Damaged extract')
    name = 'arcana_elite_masters_' + month + ('_180s' if comparable else '')
    counts = Counter()
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        root = Path(tmp)
        db = MasterDatabase(root/(name+'.db'))
        with zstd.open(raw,'rb') as stream:
            n = db.ingest_games(int(month.replace('-','')),selected(stream,counts,comparable))
        excluded = sum(counts[k] for k in ('excluded_speed','short','invalid','unfinished','duplicate'))
        require(n+excluded == counts['raw'] == source['stats']['both'], 'Mismatch')
        rule = 'Two titles, no online rating minimum. ' + ('180s+, 20 plies minimum.' if comparable else 'All speeds, at least one ply.')
        with closing(db.get_connection()) as conn, conn:
            conn.executemany('INSERT OR REPLACE INTO metadata VALUES(?,?)',[
                ('source','lichess_elite_masters'),('origin',origin),('source_sha256',checksum),
                ('license','CC0-1.0'),('month',month),('selection',rule),('titles',','.join(sorted(TITLES)))])
        pgn = root/(name+'.pgn')
        require(db.export_master_pgn(str(pgn)) == n,'PGN count')
        db.checkpoint()
        with closing(db.get_connection()) as conn:
            require(conn.execute('PRAGMA journal_mode=DELETE').fetchone()[0]=='delete','WAL')
        packed = root/(name+'.db.zst')
        with db.db_path.open('rb') as f, packed.open('wb') as out:
            zstd.ZstdCompressor(level=8).copy_stream(f,out)
        with zstd.open(packed,'rb') as f:
            require(sha_stream(f)==calculate_sha256(str(db.db_path)), 'Invalid compressed database')
        bundle = root/(name+'.pgn.zip')
        with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as arc:
            arc.write(pgn,pgn.name)
            arc.writestr('SOURCE.txt','Lichess · CC0 1.0\n'+origin+'\n'+LICENSE+'\n'+rule+'\n')
        report = dict(included=n,stats=counts,rule=rule,source_sha256=checksum,
                      files={p.name:dict(bytes=p.stat().st_size,sha256=calculate_sha256(str(p)))
                             for p in (db.db_path,packed,pgn,bundle)})
        report.update(audit(db.db_path,bundle,counts,comparable,elite))
        info = root/(name+'.json')
        info.write_text(json.dumps(report,indent=2)+'\n')
        for path in [db.db_path,packed,bundle,info]:
            path.replace(output/path.name)
        print(name,n,report['checks'],flush=True)
        return report


if __name__ == '__main__':
    output = Path(sys.argv[1])
    previous = Path(sys.argv[2]) if len(sys.argv)>2 else None
    for subset in [False,True]:
        package(output,subset,previous)
