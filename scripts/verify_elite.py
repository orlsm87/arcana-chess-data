"""Independently verify SQLite against every exported PGN and replay a sample."""
from collections import Counter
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
import zstandard
from src.api.generate_manifest import calculate_sha256
from src.elite import MONTH, SHA, SIZE, GAMES


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_file(path, report):
    expected = report['files'][path.name]
    require(path.stat().st_size == expected['bytes'] and
            calculate_sha256(str(path)) == expected['sha256'], path.name)


def compare(db, pgn, count):
    stats = Counter()
    checks = {round((count - 1)*i/999)+1 for i in range(1000)}
    for idx, a, b, text in db.execute('SELECT id,white_elo,black_elo,pgn FROM games ORDER BY id'):
        encoded = (text+'\n').encode()
        require(pgn.read(len(encoded)) == encoded, f'PGN differs at {idx}')
        tags = dict(re.findall(r'^\[(\w+) "(.*)"\]$', text, re.M))
        require(min(a,b) >= 2400 and a == int(tags['WhiteElo']) and b == int(tags['BlackElo']), idx)
        require('BOT' not in [tags.get('WhiteTitle'),tags.get('BlackTitle')], idx)
        base, inc = map(int,tags['TimeControl'].split('+'))
        t = base + 40*inc
        require(t >= 180, idx)
        stats['blitz' if t < 480 else 'rapid' if t < 1500 else 'classical'] += 1
        if idx in checks:
            game = chess.pgn.read_game(io.StringIO(text))
            require(game and not game.errors and len(list(game.mainline_moves())) >= 20, idx)
            stats['replayed'] += 1
    require(not pgn.read(1) and stats['replayed'] == len(checks), 'Incomplete comparison')
    return stats


def audit(folder, month=MONTH, checksum=SHA, size=SIZE, games=GAMES):
    name = 'arcana_lichess_elite_' + month
    issue = int(month.replace('-', ''))
    report = json.loads((folder/'report.json').read_text())
    require(report['sha256'] == checksum and report['source_bytes'] == size and
            report['stats']['raw'] == games, 'Unexpected source')
    with tempfile.TemporaryDirectory() as tmp:
        dbpath = Path(tmp)/(name+'.db')
        packed = folder/(name+'.db.zst')
        bundle = folder/(name+'.pgn.zip')
        verify_file(packed, report)
        verify_file(bundle, report)
        with zstandard.open(packed,'rb') as f, dbpath.open('wb') as target:
            shutil.copyfileobj(f,target)
        verify_file(dbpath, report)
        n = report['included']
        with closing(sqlite3.connect(dbpath.as_uri()+'?mode=ro',uri=True)) as db:
            require(db.execute('PRAGMA integrity_check').fetchall() == [('ok',)], 'SQLite integrity')
            require(db.execute('SELECT count(*),count(distinct site) FROM games').fetchone() == (n,n), 'Duplicates')
            require(db.execute('SELECT issue,games_count FROM processed_issues').fetchall() == [(issue,n)], 'Batch')
            require(dict(db.execute('SELECT key,value FROM metadata'))['source_sha256'] == checksum, 'Provenance')
            print('Dates', db.execute('SELECT min(date),max(date),count(distinct date) FROM games').fetchone())
            with zipfile.ZipFile(bundle) as arc, arc.open(bundle.stem) as pgn:
                stats = compare(db,pgn,n)
            for key in ['blitz','rapid','classical']:
                require(stats[key] == report['stats'].get(key,0), key)
            print('Elite verified', n, stats)


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
