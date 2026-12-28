import json
from pathlib import Path
import tempfile
import unittest
import zstandard
from tests.test_elite import GAME
from scripts import masters_source as source, masters_build as m


def titled(white=b'CM', black=b'WIM'):
    return GAME.replace(b'[White ', b'[WhiteTitle "'+white+b'"]\n[BlackTitle "'+black+b'"]\n[White ').replace(b'2400',b'1500')


class TestMasters(unittest.TestCase):
    def test_title_policy(self):
        self.assertIsNone(source.title_pair(GAME))
        self.assertIsNone(source.title_pair(GAME.replace(b'[White ',b'[WhiteTitle "GM"]\n[White ')))
        for tag in (b'BOT', b'LM', b'Unknown'):
            self.assertFalse(set(source.title_pair(titled(tag))) <= source.TITLES)
        self.assertTrue(set(source.title_pair(titled(b'NM', b'WNM'))) <= source.TITLES)
        self.assertTrue(set(source.title_pair(titled())) <= source.FIDE)

    def test_boundaries(self):
        self.assertEqual([m.speed(str(k)+'+0') for k in (29,30,179,180,479,480,1499,1500)],
                         ['ultrabullet','bullet','bullet','blitz','blitz','rapid','rapid','classical'])
        self.assertEqual(m.speed('60+3'),'blitz')
        self.assertEqual(m.speed('-'),'unknown')

    def test_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'trabajo').mkdir()
            one = titled()
            two = titled(b'NM').replace(b'abcdef01',b'abcdef02').replace(b'180+0',b'60+0')
            three = titled().replace(b'abcdef01',b'abcdef03').split(b'2. Nf3')[0]+b'1-0\n\n'
            four = titled().replace(b'abcdef01',b'abcdef04').replace(b'[WhiteElo "1500"]\n',b'')
            path = root/'trabajo'/'players.pgn.zst'
            path.write_bytes(zstandard.ZstdCompressor().compress(one+two+three+four+one))
            data = dict(sha256=m.SHA,bytes=m.SIZE,stats=dict(raw=m.GAMES,both=5),selected_sha256=m.calculate_sha256(str(path)))
            (root/'source.json').write_text(json.dumps(data))
            all_games = m.package(root)
            self.assertEqual(all_games['included'],4)
            self.assertEqual(all_games['checks']['both_fide'],3)
            self.assertEqual(all_games['checks']['outside_rating'],4)
            self.assertEqual(all_games['stats']['duplicate'],1)
            subset = m.package(root,True, root/(m.PREFIX+'.db'))
            saved = json.loads((root/(m.PREFIX+'_180s.json')).read_text())
            verified = m.audit(root/(m.PREFIX+'_180s.db'),root/(m.PREFIX+'_180s.pgn.zip'),saved['stats'],True)
            self.assertEqual(verified['pairs'],subset['pairs'])
            self.assertEqual(subset['included'],2)
            self.assertEqual(subset['checks']['overlap'],2)
            self.assertEqual(subset['stats']['short'],1)
            path.write_bytes(b'bad')
            with self.assertRaises(ValueError):
                m.package(root)
