"""Resumable local November pilot. Retain compressed blocks until verification."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import shutil
import sys
import time
import subprocess
from src.elite import SIZE, URL, build

PIECE = 1 << 20
BLOCK = 64 * PIECE
N = (SIZE + BLOCK - 1)//BLOCK


def checksums(root):
    path = root/'source.torrent'
    if not path.exists():
        data = subprocess.check_output(['curl','-fsSL','--retry','4',URL+'.torrent'])
        path.write_bytes(data)
    total = 20*((SIZE + PIECE - 1)//PIECE)
    marker = f'12:piece lengthi{PIECE}e6:pieces{total}:'.encode()
    data = path.read_bytes().partition(marker)[2][:total]
    if len(data) != total:
        raise ValueError('Unexpected official torrent layout')
    return data


def valid(path, i, hashes):
    expected = min(BLOCK, SIZE-i*BLOCK)
    if not path.exists() or path.stat().st_size != expected:
        return False
    start = (i*BLOCK//PIECE)*20
    with path.open('rb') as fh:
        while part := fh.read(PIECE):
            if hashlib.sha1(part).digest() != hashes[start:start+20]:
                return False
            start += 20
    return True


def fetch(root, i, hashes):
    path = root/f'{i}.part'
    if valid(path, i, hashes):
        return path
    a, b = BLOCK*i, min(SIZE, BLOCK*(i+1))-1
    for attempt in range(16):
        if shutil.disk_usage(root).free < 6*1024**3:
            raise OSError('Insufficient disk space')
        r = subprocess.run(['curl','-fsSL','--connect-timeout','30','--max-time','900',
                            '--speed-limit','8192','--speed-time','90','--range',f'{a}-{b}',
                            '--max-filesize',str(b-a+1),'-o',str(path),URL])
        if r.returncode == 0 and valid(path, i, hashes):
            print(time.strftime('%H:%M:%S'), 'Verified block', i+1, 'of', N, flush=True)
            return path
        time.sleep(min(300,30*(attempt+1)))
    raise RuntimeError(f'Block {i+1} failed')


class Reader:
    def __init__(self, paths):
        self.paths = iter(paths)
        self.current = None

    def read(self, size):
        while True:
            if self.current is None:
                path = next(self.paths, None)
                if path is None:
                    return b''
                self.current = path.open('rb')
            data = self.current.read(size)
            if data:
                return data
            self.current.close()
            self.current = None


def run(output):
    root = output/'trabajo'
    root.mkdir(exist_ok=True, parents=True)
    hashes = checksums(root)
    with ThreadPoolExecutor(max_workers=4) as pool:
        paths = pool.map(lambda i: fetch(root, i, hashes), range(N))
        build(Reader(paths), output)


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve())
