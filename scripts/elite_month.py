"""One bounded, ordered HTTPS stream for both Elite selections."""
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import http.client
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.request

import zstandard as zstd
from scripts.masters_source import title_pair, TITLES
from scripts.verify_elite import require
from src.elite import Input, records, select
from src.api.generate_manifest import calculate_sha256

BASE = 'https://database.lichess.org/'
FIRST = '2026-11'


@dataclass(frozen=True)
class Month:
    month: str
    sha256: str
    size: int
    games: int

    @property
    def url(self):
        return BASE + f'standard/lichess_db_standard_rated_{self.month}.pgn.zst'

    @property
    def issue(self):
        return int(self.month.replace('-', ''))


def available(text, current, done):
    rows = re.findall(r'^([0-9a-f]{64})\s+lichess_db_standard_rated_(\d{4}-(?:0[1-9]|1[012]))\.pgn\.zst$', text, re.M)
    require(rows and len(dict((m,h) for h,m in rows)) == len(rows), 'Invalid Lichess index')
    for sha, month in sorted(rows, key=lambda r:r[1]):
        if FIRST <= month < current and month not in done:
            return month, sha
    return None


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read().decode()


def discover():
    index = Path('web/elite.json')
    done = json.loads(index.read_text())['months'] if index.exists() else {}
    nxt = available(fetch(BASE+'standard/sha256sums.txt'),
                    datetime.now(timezone.utc).strftime('%Y-%m'), done)
    if not nxt:
        return None
    month, sha = nxt
    source = Month(month, sha, 0, 0)
    match = re.search(r'<td[^>]*>([0-9,]+)</td>\s*<td><a href="' +
                      re.escape(source.url[len(BASE):]) + '"', fetch(BASE))
    require(match, 'Missing official game count')
    with urllib.request.urlopen(urllib.request.Request(source.url, method='HEAD'), timeout=60) as response:
        size = int(response.headers['Content-Length'])
    return Month(month, sha, size, int(match[1].replace(',', '')))


def download(source, start, end):
    req = urllib.request.Request(source.url, headers={'Range': f'bytes={start}-{end}'})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=90) as response:
                require(response.status == 206 and response.headers['Content-Range'] ==
                        f'bytes {start}-{end}/{source.size}', 'Unexpected byte range')
                chunk = response.read(end-start+2)
                require(len(chunk) == end-start+1, 'Incomplete block')
                return chunk
        except (OSError, ValueError, http.client.HTTPException) as error:
            if attempt == 5:
                raise
            print('Retry', start, error, flush=True)
            time.sleep(min(120, 10*2**attempt))


class Blocks:
    def __init__(self, source, pool, block=32 << 20):
        self.chunk = io.BytesIO()
        self.starts = iter(range(0, source.size, block))
        self.queue = deque()
        self.source, self.pool, self.block = source, pool, block

    def read(self, size):
        if data := self.chunk.read(size):
            return data
        while len(self.queue) < 8:
            start = next(self.starts, None)
            if start is None:
                break
            end = min(start+self.block, self.source.size)-1
            self.queue.append(self.pool.submit(download, self.source, start, end))
        if not self.queue:
            return b''
        self.chunk = io.BytesIO(self.queue.popleft().result())
        return self.chunk.read(size)


def extract(stream, source, root):
    work = root/'trabajo'
    work.mkdir(parents=True, exist_ok=True)
    info = root/'source.json'
    info.unlink(missing_ok=True)
    players, high = work/'players.pgn.zst', work/'elite.pgn.zst'
    inp = Input(stream)
    stats = Counter()
    with zstd.ZstdDecompressor().stream_reader(inp, closefd=False, read_across_frames=True) as reader, \
            zstd.open(players,'wb') as masters, zstd.open(high,'wb') as elite:
        for raw in records(reader, stats):
            stats['raw'] += 1
            reason = select(raw)
            stats[reason] += 1
            if reason == 'candidate':
                elite.write(raw.rstrip()+b'\n\n')
            pair = title_pair(raw)
            if pair and all(t in TITLES for t in pair):
                masters.write(raw.rstrip()+b'\n\n')
                stats['both'] += 1
            if stats['raw'] % 1000000 == 0:
                print(stats['raw'], '/', source.games, inp.size, 'bytes', flush=True)
    require((inp.size, inp.digest.hexdigest(), stats['raw']) ==
            (source.size, source.sha256, source.games), 'Incorrect source size, checksum or game count')
    require(stats['candidate'] and stats['both'], 'Empty selection')
    report = dict(source=asdict(source), sha256=source.sha256, bytes=source.size, stats=stats,
                  selected_sha256=calculate_sha256(str(players)), elite_sha256=calculate_sha256(str(high)))
    info.write_text(json.dumps(report, indent=2)+'\n')
    print(report)


def restore(source, root):
    """Reuse a successful main-branch extraction after a downstream failure."""
    runs = json.loads(subprocess.check_output([
        'gh','api','repos/{owner}/{repo}/actions/workflows/elite_monthly.yml/runs'
        '?branch=main&status=success&per_page=10']))['workflow_runs']
    for run in runs:
        if (run['event'] not in ('schedule','workflow_dispatch') or
                (run.get('head_repository') or {}).get('full_name') != os.environ['GITHUB_REPOSITORY']):
            continue
        name = f"candidates-{source.month}-{run['run_attempt']}"
        artifacts = json.loads(subprocess.check_output([
            'gh','api',f"repos/{{owner}}/{{repo}}/actions/runs/{run['id']}/artifacts"]))['artifacts']
        if not any(a['name']==name and not a['expired'] for a in artifacts):
            continue
        subprocess.run(['gh','run','download',str(run['id']),'-n',name,'-D',str(root)],check=True)
        data = json.loads((root/'source.json').read_text())
        if data['source'] == asdict(source):
            print('Reusing verified candidates from',run['id'])
            return True
        break
    return False


if __name__ == '__main__':
    source = discover()
    print(source or 'Up to date', flush=True)
    if source:
        root = Path('dist/month')
        if not (os.getenv('GH_TOKEN') and os.getenv('GITHUB_REPOSITORY') and restore(source, root)):
            with ThreadPoolExecutor(max_workers=4) as pool:
                extract(Blocks(source,pool), source, root)
        with open(sys.argv[1], 'a') as out:
            print('month='+source.month, file=out)
