"""Publish a single verified SQLite snapshot of all catalogued Broadcasts months."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile

import zstandard

from src.assemble_broadcasts import assemble
from src.broadcasts import BROADCASTS, CREDIT, calculate_sha256, release


def publish_master(catalog, manifest, publish=False):
    months = sorted(catalog['months'])
    if not months or catalog['source'] != BROADCASTS.key or catalog['license'] != BROADCASTS.license:
        raise ValueError('Invalid Broadcasts catalog')
    count = sum(catalog['months'][m]['games'] for m in months)
    if count != catalog['total_games']:
        raise ValueError('Invalid catalog count')
    revision = hashlib.sha256(json.dumps(catalog['months'], sort_keys=True).encode()).hexdigest()
    if manifest.exists() and json.loads(manifest.read_text()).get('revision') == revision:
        print('Snapshot already current')
        return
    manifest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        db = assemble(catalog, months, Path(tmp))
        output = manifest.parent / (db.name + '.zst') if not publish else db.with_suffix('.db.zst')
        with db.open('rb') as src, output.open('wb') as dst:
            zstandard.ZstdCompressor(level=8).copy_stream(src, dst)
        with zstandard.open(output, 'rb') as stream:
            digest = hashlib.sha256()
            for block in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(block)
        if digest.hexdigest() != calculate_sha256(str(db)):
            raise ValueError('Compressed database mismatch')
        metadata = dict(source=BROADCASTS.key, license=BROADCASTS.license, attribution=CREDIT,
                        origin=BROADCASTS.origin, revision=revision, months=months, games=count,
                        month=f'SQLite · {months[0]} – {months[-1]} ({len(months)})',
                        files={output.name: dict(bytes=output.stat().st_size,
                                                sha256=calculate_sha256(str(output)))})
        if publish:
            release(output.parent, 'lichess-master-' + revision[:16], metadata)
        draft = manifest.with_suffix('.tmp')
        draft.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n')
        draft.replace(manifest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--publish', action='store_true')
    args = parser.parse_args()
    folder = Path('web' if args.publish else 'dist/lichess')
    publish_master(json.loads(Path('web/broadcasts.json').read_text()),
                   folder/'broadcast-master.json', args.publish)
