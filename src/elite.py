"""Build monthly Elite editions from the official standard rated PGN."""
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
import hashlib
import io
import json
import logging
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import time
import zipfile

import chess.pgn
import zstandard as zstd
from src.api.generate_manifest import calculate_sha256
from src.database.master_builder import MasterDatabase
from src.parser.broadcasts import Mainline
from src.parser.pgn_cleaner import CleanedGame

MONTH = '2026-11'
URL = 'https://database.lichess.org/standard/lichess_db_standard_rated_2026-11.pgn.zst'
SHA = '6e38c29d29932374257debcf3cf8aab1c19d4aa4f5cccb798a370b9771530774'
SIZE = 30885485643
GAMES = 95146393
NAME = 'arcana_lichess_elite_2026-11'
LICENSE = 'https://creativecommons.org/publicdomain/zero/1.0/'
HEADERS = re.compile(rb'^\[(\w+) "(.*)"\]\r?$', re.M)
HIGH = re.compile(rb'\[WhiteElo "(?:2[4-9]|[3-9][0-9])[0-9]{2}"\]')


def records(source, stats, size=4 << 20):
    """Carry incomplete games across reads, including the last PGN without a newline."""
    tail = b''
    while data := source.read(size):
        stats['uncompressed_bytes'] += len(data)
        parts = (tail + data).split(b'\n[Event "')
        tail = parts.pop()
        for part in parts:
            yield part if part.startswith(b'[Event "') else b'[Event "' + part
        if len(tail) > 16 << 20:
            raise ValueError('Unexpected PGN layout')
    if tail.strip():
        yield tail if tail.startswith(b'[Event "') else b'[Event "' + tail


def select(block):
    if not HIGH.search(block):
        return 'rating'
    h = dict(HEADERS.findall(block.partition(b'\n\n')[0]))
    try:
        a, b = int(h[b'WhiteElo']), int(h[b'BlackElo'])
    except (KeyError, ValueError):
        return 'rating'
    if min(a, b) < 2400:
        return 'rating'
    if b'BOT' in (h.get(b'WhiteTitle'), h.get(b'BlackTitle')):
        return 'bot'
    if h.get(b'Result') not in (b'1-0', b'0-1', b'1/2-1/2'):
        return 'result'
    try:
        clock, increment = map(int, h[b'TimeControl'].split(b'+'))
    except (KeyError, ValueError):
        return 'clock'
    if clock + 40 * increment < 180:
        return 'clock'
    return 'candidate'


def validate(batch):
    logging.getLogger('chess.pgn').setLevel(logging.CRITICAL)
    for_export = []
    counts = Counter()
    for block in batch:
        try:
            game = chess.pgn.read_game(io.StringIO(block.decode('utf8')), Visitor=Mainline)
            if not game or game.errors or any(not move for move in game.mainline_moves()):
                counts['invalid'] += 1
                continue
            if game.end().ply() < 20:
                counts['short'] += 1
                continue
            h = game.headers
            text = game.accept(chess.pgn.StringExporter(columns=None, variations=False, comments=False))
            row = CleanedGame(h['Event'], h['Site'], h['Date'], h['Round'], h['White'], h['Black'],
                              h['Result'], int(h['WhiteElo']), int(h['BlackElo']), h.get('ECO', ''),
                              text.split('\n\n', 1)[-1], text+'\n', h['Site'])
            clock, inc = map(int, h['TimeControl'].split('+'))
            seconds = clock + 40 * inc
            for_export.append((row, 'blitz' if seconds < 480 else 'rapid' if seconds < 1500 else 'classical'))
        except (KeyError, UnicodeError, ValueError, IndexError):
            counts['invalid'] += 1
    return counts, for_export


def filtered(source, stats, workers=2):
    queue, batch, seen = deque(), [], set()

    def collect():
        skipped, games = queue.popleft().result()
        stats.update(skipped)
        for row, speed in games:
            if row.site in seen:
                stats['duplicate'] += 1
                continue
            seen.add(row.site)
            stats[speed] += 1
            yield row

    with ProcessPoolExecutor(max_workers=workers) as pool:
        for block in records(source, stats):
            stats['raw'] += 1
            key = select(block)
            stats[key] += 1
            if key == 'candidate':
                batch.append(block)
                if len(batch) == 96:
                    queue.append(pool.submit(validate, batch))
                    batch = []
                    if len(queue) >= workers * 3:
                        yield from collect()
            if stats['raw'] % 1000000 == 0:
                print(stats['raw'], 'read,', len(seen), 'accepted so far', flush=True)
        if batch:
            queue.append(pool.submit(validate, batch))
        while queue:
            yield from collect()


class Input:
    def __init__(self, stream):
        self.stream = stream
        self.digest = hashlib.sha256()
        self.size = 0

    def read(self, size):
        data = self.stream.read(size)
        self.digest.update(data)
        self.size += len(data)
        return data


def sha_stream(stream):
    digest = hashlib.sha256()
    while data := stream.read(1 << 20):
        digest.update(data)
    return digest.hexdigest()


def build(stream, folder, checksum=SHA, expected=GAMES, length=SIZE, *, month=MONTH, origin=URL, selection=None):
    """Verify the input stream. For a candidate extract keep the original monthly provenance."""
    name = 'arcana_lichess_elite_' + month
    issue = int(month.replace('-', ''))
    start = time.monotonic()
    source = Input(stream)
    stats = Counter()
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        root = Path(tmp)
        db = MasterDatabase(root/(name+'.db'))
        with zstd.ZstdDecompressor().stream_reader(source, closefd=False, read_across_frames=True) as reader:
            count = db.ingest_games(issue, filtered(reader, stats))
        if (source.size != length or source.digest.hexdigest() != checksum or stats['raw'] != expected
                or count + stats['invalid'] + stats['short'] + stats['duplicate'] != stats['candidate']
                or count != stats['blitz'] + stats['rapid'] + stats['classical']):
            raise ValueError(f'Input or count mismatch: {source.size}, {source.digest.hexdigest()}, {stats}')
        if selection is not None:
            require_stats = selection['stats']
            if stats['candidate'] != require_stats['candidate'] or not count:
                raise ValueError('Inconsistent Elite candidates')
            stats.update({k:v for k,v in require_stats.items() if k not in ('raw','candidate','uncompressed_bytes','both')})
            stats['raw'] = require_stats['raw']
            stats['uncompressed_bytes'] = require_stats['uncompressed_bytes']
            checksum, length = selection['sha256'], selection['bytes']
        print('Source verified', stats, flush=True)
        with closing(db.get_connection()) as conn, conn:
            conn.executemany('INSERT OR REPLACE INTO metadata VALUES (?,?)', [
                ('source','lichess_elite'), ('month',month), ('origin',origin), ('license','CC0-1.0'),
                ('source_sha256',checksum), ('total_games',str(count)), ('latest_issue',str(issue))])
        pgn = root/(name+'.pgn')
        if db.export_master_pgn(str(pgn)) != count:
            raise ValueError('PGN count mismatch')
        db.checkpoint()
        with closing(db.get_connection()) as conn:
            if conn.execute('PRAGMA journal_mode=DELETE').fetchone()[0] != 'delete':
                raise ValueError('WAL still active')
        with closing(sqlite3.connect(db.db_path)) as conn:
            if conn.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
                raise ValueError('SQLite integrity failed')
            actual = conn.execute("""SELECT count(*), count(distinct site) FROM games
                                     WHERE min(white_elo,black_elo)>=2400 AND twic_issue=?
                                     AND result IN ('1-0','0-1','1/2-1/2')""",(issue,)).fetchone()
            if actual != (count, count):
                raise ValueError('SQLite selection mismatch')
        packed = root/(name+'.db.zst')
        with db.db_path.open('rb') as original, packed.open('wb') as target:
            zstd.ZstdCompressor(level=8).copy_stream(original, target)
        with zstd.open(packed,'rb') as check:
            digest = sha_stream(check)
        if digest != calculate_sha256(str(db.db_path)):
            raise ValueError('SQLite roundtrip failed')
        bundle = root/(name+'.pgn.zip')
        with zipfile.ZipFile(bundle, 'w', zipfile.ZIP_DEFLATED) as z:
            z.write(pgn, pgn.name)
            z.writestr('SOURCE.txt', 'Lichess standard rated · CC0 1.0\n'+origin+'\n'+LICENSE+'\nArcana Elite 2400+, 180s+, 20 plies minimum.\n')
        with zipfile.ZipFile(bundle) as z, z.open(pgn.name) as fh:
            if sha_stream(fh) != calculate_sha256(str(pgn)):
                raise ValueError('PGN roundtrip failed')
        report = dict(origin=origin, source_bytes=length, sha256=checksum, stats=stats,
                      included=count, seconds=round(time.monotonic()-start,2),
                      files={f.name:dict(bytes=f.stat().st_size,sha256=calculate_sha256(str(f)))
                             for f in (db.db_path, pgn, packed, bundle)})
        path = root/'report.json'
        path.write_text(json.dumps(report, indent=2)+'\n')
        print(path.read_text())
        if selection is not None:
            db.db_path.replace(folder/db.db_path.name)
        for asset in (packed,bundle,path):
            asset.replace(folder/asset.name)
        return report


if __name__ == '__main__':
    build(sys.stdin.buffer, Path('dist/elite'))
