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
