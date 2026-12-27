"""Build independent, versioned monthly Lichess packages, never a TWIC release."""
import argparse
from collections import Counter
from contextlib import closing
import datetime as dt
import json
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

import zstandard
from src.api.generate_manifest import calculate_sha256
from src.database.catalog import BROADCASTS
from src.database.master_builder import MasterDatabase
from src.parser.broadcasts import read_games

BASE = 'https://database.lichess.org/broadcast/'
LICENSE = 'https://creativecommons.org/licenses/by-sa/4.0/'
CHANGES = ('Arcana Chess Data seleccionó partidas estándar con resultado, validó la línea '
           'principal, eliminó variantes y comentarios, normalizó PGN y creó índices SQLite.')
CREDIT = f'Lichess Broadcasts · {BROADCASTS.origin}\nCC BY-SA 4.0 · {LICENSE}\n{CHANGES}\n'


def index(text):
    result = {}
    for digest, month in re.findall(
            r'^([a-f0-9]{64})\s+lichess_db_broadcast_(\d{4}-(?:0[1-9]|1[0-2]))\.pgn\.zst$', text, re.M):
        if month in result:
            raise ValueError('Repeated month')
        result[month] = digest
    if not result:
        raise ValueError('No verified months found')
    return result


def build(month, archive, checksum, out):
    if not re.fullmatch(r'\d{4}-(?:0[1-9]|1[0-2])', month) or calculate_sha256(str(archive)) != checksum:
        raise ValueError('Invalid month or Lichess checksum')
    out.mkdir(exist_ok=True, parents=True)
    batch = int(month.replace('-', ''))
    url = f'{BASE}lichess_db_broadcast_{month}.pgn.zst'
    name = f'arcana_lichess_broadcasts_{month}'
    stats = Counter()
    metadata = dict(source=BROADCASTS.key, origin=url, source_sha256=checksum,
                    license=BROADCASTS.license, license_url=LICENSE, attribution=CREDIT, month=month)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        folder = Path(tmp)
        db = MasterDatabase(BROADCASTS.database(folder))
        with zstandard.open(archive, 'rt', encoding='utf-8-sig') as stream:
            count = db.ingest_games(batch, read_games(stream, stats))
        print(month, dict(stats), flush=True)
        with closing(db.get_connection()) as conn:
            with conn:
                conn.executemany('INSERT INTO metadata(key,value) VALUES (?,?)', metadata.items())
            if conn.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                raise ValueError('SQLite integrity check failed')
        pgn = folder / (name + '.pgn')
        if db.export_master_pgn(str(pgn)) != count:
            raise ValueError('Export count mismatch')
        db.checkpoint()
        with closing(db.get_connection()) as conn:
            if conn.execute('PRAGMA journal_mode=DELETE').fetchone()[0] != 'delete':
                raise RuntimeError('Monthly snapshots must be readable without WAL sidecars')
        bundle = folder / (name + '.pgn.zip')
        with zipfile.ZipFile(bundle, 'w', zipfile.ZIP_DEFLATED) as z:
            z.write(pgn, pgn.name)
            z.writestr('LICENSE.txt', CREDIT + url + '\n')
        packed = folder / (name + '.db.zst')
        with db.db_path.open('rb') as original, packed.open('wb') as target:
            zstandard.ZstdCompressor(level=8).copy_stream(original, target)
        metadata.update(games=count, stats=dict(stats), files={})
        for asset in (bundle, packed):
            metadata['files'][asset.name] = dict(bytes=asset.stat().st_size, sha256=calculate_sha256(str(asset)))
            asset.replace(out / asset.name)
    return metadata


def download(url, path):
    subprocess.run(['curl', '--fail', '--silent', '--show-error', '--location',
                    '--retry', '3', '--retry-delay', '60', '--max-time', '600',
                    '--output', str(path), url], check=True)


def pending(sums, previous, today):
    if previous and previous.get('source') != BROADCASTS.key:
        raise ValueError('Wrong catalog')
    known = previous.get('months', {})
    return [month for month in sorted(sums, reverse=True)
            if month < today.strftime('%Y-%m') and
            known.get(month, {}).get('source_sha256') != sums[month]]


def release(folder, tag, metadata):
    # A separate tag keeps legacy releases/latest and the TWIC updater intact.
    files = [str(folder / name) for name in metadata['files']]
    notes = CREDIT + metadata['origin']
    if subprocess.run(['gh', 'release', 'view', tag], stdout=subprocess.DEVNULL).returncode:
        subprocess.run(['gh', 'release', 'create', tag, '--latest=false', '--title',
                        'Lichess Broadcasts ' + metadata['month'], '--notes', notes, *files], check=True)
    else:
        subprocess.run(['gh', 'release', 'upload', tag, '--clobber', *files], check=True)
    assets = json.loads(subprocess.check_output(['gh', 'api', 'repos/{owner}/{repo}/releases/tags/' + tag]))['assets']
    for name, info in metadata['files'].items():
        asset = next(a for a in assets if a['name'] == name)
        if asset['size'] != info['bytes'] or asset.get('digest') != 'sha256:' + info['sha256']:
            raise ValueError('Remote asset mismatch')
        info['download_url'] = asset['browser_download_url']


def sync(path, limit, publish=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    catalog = json.loads(path.read_text()) if path.exists() else {}
    with tempfile.TemporaryDirectory() as tmp:
        sums_path = Path(tmp) / 'sha256sums.txt'
        download(BASE + 'sha256sums.txt', sums_path)
        sums = index(sums_path.read_text())
        now = dt.datetime.now(dt.timezone.utc)
        months = pending(sums, catalog, now)
        available = sorted(m for m in sums if m < now.strftime('%Y-%m'))
        print(len(months), 'months pending', flush=True)
        for month in months[:limit]:
            name = f'lichess_db_broadcast_{month}.pgn.zst'
            archive = Path(tmp) / name
            download(BASE + name, archive)
            folder = Path('dist/lichess') / month
            item = build(month, archive, sums[month], folder)
            archive.unlink()
            if publish:
                tag = f"broadcasts-{month}-{sums[month][:12]}"
                release(folder, tag, item)
            catalog.update(version='1.0', source=BROADCASTS.key, origin=BROADCASTS.origin,
                           license=BROADCASTS.license, license_url=LICENSE, attribution=CREDIT)
            known = catalog.setdefault('months', {})
            known[month] = item
            catalog.update(latest=max(known), available_months=available,
                           total_games=sum(m['games'] for m in known.values()))
            draft = path.with_suffix('.tmp')
            draft.write_text(json.dumps(catalog, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
            draft.replace(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int, default=1)
    parser.add_argument('--publish', action='store_true')
    args = parser.parse_args()
    if args.limit < 1:
        parser.error('limit must be positive')
    sync(Path('web' if args.publish else 'dist/lichess') / 'broadcasts.json', args.limit, args.publish)
