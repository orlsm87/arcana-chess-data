"""Assemble selected, verified Broadcasts shards into a separate local database."""
import argparse
import os
from contextlib import closing
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile

import zstandard
from src.api.generate_manifest import calculate_sha256
from src.broadcasts import BROADCASTS, CREDIT, download
from src.database.master_builder import MasterDatabase


def assemble(catalog, months, directory, *, update=False):
    if (catalog.get('source') != BROADCASTS.key or catalog.get('license') != BROADCASTS.license
            or not months or len(set(months)) != len(months)):
        raise ValueError('Select distinct Broadcasts months')
    dest = BROADCASTS.database(directory)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if update and not dest.is_file():
        raise FileNotFoundError(dest)
    if not update and dest.exists():
        raise FileExistsError(dest)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        root = Path(tmp).resolve()
        target = root / dest.name
        pending = sorted(months)
        if update:
            # Never replace the original until all downloads and database checks pass.
            with closing(sqlite3.connect(dest.resolve().as_uri() + '?mode=ro', uri=True)) as src:
                src.execute('PRAGMA trusted_schema=OFF')
                meta = dict(src.execute('SELECT key,value FROM metadata'))
                if meta.get('source') != BROADCASTS.key or meta.get('license') != BROADCASTS.license:
                    raise ValueError('Not a Broadcasts master database')
                existing = {f'{issue // 100:04}-{issue % 100:02}': count for issue, count in
                            src.execute('SELECT issue,games_count FROM processed_issues')}
                if not existing or not existing.keys() <= set(months):
                    raise ValueError('Incomplete or stale catalog')
                pending = [m for m in pending if existing.get(m) != catalog['months'][m]['games']
                           or json.loads(meta[m])['source_sha256'] != catalog['months'][m]['source_sha256']]
                if not pending:
                    return dest
                with closing(sqlite3.connect(target)) as copy:
                    src.backup(copy)
        db = MasterDatabase(target)
        for month in pending:
            item = catalog['months'][month]
            asset = item['files'][f'arcana_lichess_broadcasts_{month}.db.zst']
            url = asset['download_url']
            if not url.startswith('https://github.com/orlsm87/arcana-chess-data/releases/download/'):
                raise ValueError('Unexpected download host')
            packed, shard = root/'input.zst', root/'input.db'
            download(url, packed)
            if calculate_sha256(str(packed)) != asset['sha256']:
                raise ValueError('Invalid monthly package')
            with zstandard.open(packed, 'rb') as source, shard.open('wb') as target:
                shutil.copyfileobj(source, target)
            batch = int(month.replace('-', ''))
            with closing(sqlite3.connect(db.db_path.as_uri(), uri=True)) as conn, conn:
                conn.execute('PRAGMA trusted_schema=OFF')
                conn.execute('ATTACH DATABASE ? AS part', (shard.as_uri()+'?immutable=1',))
                meta = dict(conn.execute('SELECT key,value FROM part.metadata'))
                if (meta.get('source') != BROADCASTS.key or meta.get('license') != BROADCASTS.license
                        or meta.get('month') != month or meta.get('source_sha256') != item['source_sha256']):
                    raise ValueError('Mismatched provenance')
                if update:
                    conn.execute('DELETE FROM games WHERE twic_issue=?', (batch,))
                    conn.execute('DELETE FROM processed_issues WHERE issue=?', (batch,))
                    conn.execute('DELETE FROM metadata WHERE key=?', (month,))
                cols = 'twic_issue,event,site,date,round,white,black,result,white_elo,black_elo,eco,pgn'
                rows = conn.execute(f'INSERT INTO games({cols}) SELECT {cols} FROM part.games WHERE twic_issue=?',
                                    (batch,)).rowcount
                if rows != item['games'] or not rows:
                    raise ValueError('Mismatched count')
                conn.execute('INSERT INTO processed_issues VALUES(?,CURRENT_TIMESTAMP,?)', (batch, rows))
                conn.execute('INSERT INTO metadata VALUES(?,?)', (month, json.dumps(meta)))
        with closing(db.get_connection()) as conn, conn:
            conn.executemany('INSERT OR REPLACE INTO metadata VALUES(?,?)', [
                ('source', BROADCASTS.key), ('license', BROADCASTS.license), ('attribution', CREDIT),
                ('total_games', str(sum(catalog['months'][m]['games'] for m in months))),
                ('latest_issue', max(months).replace('-', ''))])
            actual = dict(conn.execute('SELECT twic_issue,count(*) FROM games GROUP BY twic_issue'))
            expected = {int(m.replace('-', '')): catalog['months'][m]['games'] for m in months}
            if actual != expected or conn.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
                raise ValueError('Invalid assembled database')
        db.checkpoint()
        with closing(db.get_connection()) as conn:
            if conn.execute('PRAGMA journal_mode=DELETE').fetchone()[0] != 'delete':
                raise RuntimeError('Monthly snapshots must be readable without WAL sidecars')
        # A hard link publishes the complete snapshot only if no library exists.
        if update:
            if any(Path(str(dest) + suffix).exists() for suffix in ('-wal', '-shm', '-journal')):
                raise RuntimeError('Close the database before updating')
            os.replace(db.db_path, dest)
        else:
            os.link(db.db_path, dest)
    return dest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('months', nargs='*')
    parser.add_argument('--update', action='store_true', help='Update a closed Broadcasts master in place')
    parser.add_argument('--all', action='store_true', help='Include all published months in the local catalog')
    parser.add_argument('--directory', type=Path, default=Path('data'))
    args = parser.parse_args(argv)
    if sum([args.all, args.update, bool(args.months)]) != 1:
        parser.error('Specify individual months, --all or --update')
    catalog = json.loads(Path('web/broadcasts.json').read_text())
    months = sorted(catalog['months']) if args.all or args.update else args.months
    return assemble(catalog, months, args.directory, update=args.update)


if __name__ == '__main__':
    print(main())
