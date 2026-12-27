import hashlib
import io
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zstandard
from src import elite

GAME = b'''[Event "Rated Blitz"]
[Site "https://lichess.org/game/abcdef01"]
[Date "2026.11.02"]
[White "A"]
[Black "B"]
[WhiteElo "2400"]
[BlackElo "2500"]
[Result "1-0"]
[TimeControl "180+0"]

1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 Nf6 5. O-O Be7 6. Re1 b5 7. Bb3 d6 8. c3 O-O 9. h3 Nb8 10. d4 Nbd7 1-0

'''


class EliteTests(unittest.TestCase):
    def test_stream(self):
        for width in (1, 11, 200, 6000):
            rows = list(elite.records(io.BytesIO(GAME*3), Counter(), width))
            self.assertEqual([row.strip() for row in rows], [GAME.strip()]*3)

    def test_filters(self):
        for old,new,reason in [(b'2400', b'2399', 'rating'),(b'2500',b'2200','rating'),
                               (b'180+0',b'60+2','clock'),(b'180+0',b'60+3','candidate'),
                               (b'1-0',b'*','result'),(b'[White ',b'[BlackTitle "BOT"]\n[White ','bot')]:
            self.assertEqual(elite.select(GAME.replace(old,new)), reason)
        counts, games = elite.validate([GAME, GAME.replace(b'e4 e5',b'e4 e4'), GAME.split(b'5. O-O')[0]])
        self.assertEqual((counts['invalid'], counts['short'], len(games)), (1,1,1))

    def test_verified_outputs(self):
        data = zstandard.ZstdCompressor().compress(GAME*2)
        with TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                elite.build(io.BytesIO(data), Path(tmp), 'bad', 2, len(data))
            self.assertFalse(list(Path(tmp).iterdir()))
            report = elite.build(io.BytesIO(data), Path(tmp), hashlib.sha256(data).hexdigest(), 2, len(data))
            self.assertEqual(report['included'],1)
            self.assertEqual(report['stats']['duplicate'],1)

class LocalEliteTests(unittest.TestCase):
    def test_local_reader_and_resume(self):
        from scripts import elite_local as local
        from unittest.mock import patch
        with TemporaryDirectory() as tmp, patch.object(local, 'SIZE', 8), patch.object(local, 'BLOCK', 4), patch.object(local, 'PIECE', 2):
            root = Path(tmp)
            paths = [root/'0.part',root/'1.part']
            paths[0].write_bytes(b'abcd')
            paths[1].write_bytes(b'efgh')
            hashes = b''.join(hashlib.sha1(piece).digest() for piece in [b'ab',b'cd',b'ef',b'gh'])
            with patch.object(local.subprocess,'run') as curl:
                for i, path in enumerate(paths):
                    self.assertEqual(local.fetch(root,i,hashes),path)
                curl.assert_not_called()
            reader = local.Reader(paths)
            self.assertEqual(b''.join(iter(lambda: reader.read(3),b'')), b'abcdefgh')
            paths[1].write_bytes(b'efgi')
            self.assertFalse(local.valid(paths[1],1,hashes))
            paths[1].write_bytes(b'efg')
            self.assertFalse(local.valid(paths[1],1,hashes))

    def test_crosscheck_rejects_different_pgn(self):
        import sqlite3
        from contextlib import closing
        from scripts.verify_elite import compare
        with closing(sqlite3.connect(':memory:')) as db:
            db.execute('CREATE TABLE games(id,white_elo,black_elo,pgn)')
            db.execute('INSERT INTO games VALUES(1,2400,2500,?)', (GAME.decode(),))
            self.assertEqual(compare(db, io.BytesIO(GAME+b'\n'), 1)['replayed'], 1)
            with self.assertRaises(ValueError):
                compare(db, io.BytesIO(GAME.replace(b'2400', b'2410')+b'\n'), 1)
