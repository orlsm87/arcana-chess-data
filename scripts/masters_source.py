"""Keep only November PGNs with two player titles, prior to any clock/rating filters."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time

import zstandard as zstd
from scripts.elite_local import Reader, N, checksums, valid
from src.elite import SIZE, SHA, GAMES, HEADERS, Input, records, URL

FIDE = frozenset('GM IM FM CM WGM WIM WFM WCM'.split())
TITLES = FIDE | {'NM', 'WNM'}


def title_pair(block):
    if b'[WhiteTitle "' not in block or b'[BlackTitle "' not in block:
        return None
    tags = dict(HEADERS.findall(block.partition(b'\n\n')[0]))
    return tuple(tags.get(key, b'').decode('ascii') for key in (b'WhiteTitle', b'BlackTitle'))


def verified_paths(root):
    hashes = checksums(root)
    for i in range(N):
        path = root/f'{i}.part'
        while not valid(path, i, hashes):
            time.sleep(5)
        yield path


def extract(output):
    source = Input(Reader(verified_paths(output/'trabajo')))
    stats = Counter()
    pairs = Counter()
    tmp = output/'trabajo'/'players.tmp'
    start = time.monotonic()
    with zstd.ZstdDecompressor().stream_reader(source, closefd=False, read_across_frames=True) as reader, \
            zstd.open(tmp,'wb') as dest:
        for block in records(reader, stats):
            stats['raw'] += 1
            pair = title_pair(block)
            if pair:
                pairs['-'.join(pair)] += 1
                if all(t in TITLES for t in pair):
                    dest.write(block.rstrip()+b'\n\n')
                    stats['both'] += 1
                    if all(t in FIDE for t in pair):
                        stats['both_fide'] += 1
            if stats['raw'] % 1000000 == 0:
                print(stats['raw'], 'read,', stats['both'], 'two titles', flush=True)
    if (source.digest.hexdigest(), source.size, stats['raw']) != (SHA, SIZE, GAMES):
        raise ValueError('Source verification failed')
    digest = hashlib.sha256()
    with tmp.open('rb') as stream:
        while chunk := stream.read(1 << 20):
            digest.update(chunk)
    stats['seconds'] = round(time.monotonic()-start, 2)
    report = dict(stats=stats, pairs=pairs, url=URL, sha256=SHA, bytes=SIZE,
                  selected_sha256=digest.hexdigest(), selected_bytes=tmp.stat().st_size)
    tmp.replace(output/'trabajo'/'players.pgn.zst')
    (output/'source.json').write_text(json.dumps(report,indent=2)+'\n')
    print(stats)


if __name__ == '__main__':
    extract(Path(sys.argv[1]))
