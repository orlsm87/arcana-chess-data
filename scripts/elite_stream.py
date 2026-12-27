"""Resume interrupted HTTPS transfers at the next compressed byte, without buffering the month."""
import subprocess
import sys
import time
from src.elite import URL, SIZE


def transfer():
    offset = 0
    for attempt in range(10):
        with subprocess.Popen(['curl','-fsSL','--connect-timeout','30','--speed-time','90',
                               '--speed-limit','32768','--range',f'{offset}-',URL],
                              stdout=subprocess.PIPE) as proc:
            while chunk := proc.stdout.read(1024*1024):
                if offset + len(chunk) > SIZE:
                    raise ValueError('Server returned more bytes than the pinned file')
                sys.stdout.buffer.write(chunk)
                offset += len(chunk)
        if offset == SIZE:
            return
        print('Resuming at', offset, file=sys.stderr, flush=True)
        time.sleep(30)
    raise RuntimeError('Incomplete download')


if __name__ == '__main__':
    transfer()
