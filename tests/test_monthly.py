from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import zstandard
from tests.test_elite import GAME
from tests.test_masters import titled
from scripts import elite_month as m


class Monthly(unittest.TestCase):
    def test_calendar(self):
        sha = 'f'*64
        rows = '\n'.join(sha+'  lichess_db_standard_rated_'+month+'.pgn.zst'
                         for month in ['2026-10','2026-12','2026-11','2027-01'])
        self.assertEqual(m.available(rows,'2027-01',{}), ('2026-11',sha))
        self.assertEqual(m.available(rows,'2027-01',{'2026-11'}), ('2026-12',sha))
        self.assertIsNone(m.available(rows,'2026-12',{'2026-11'}))
        with self.assertRaises(ValueError):
            m.available('', '2027-01', {})

    def test_single_pass(self):
        data = zstandard.ZstdCompressor().compress(GAME+titled().replace(b'abcdef01',b'abcdef02'))
        source = m.Month('2027-01',hashlib.sha256(data).hexdigest(),len(data),2)
        with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(4) as pool, \
                patch.object(m,'download',side_effect=lambda s,a,b:data[a:b+1]) as get:
            root = Path(tmp)
            m.extract(m.Blocks(source,pool,17),source,root)
            self.assertEqual(sorted(i for c in get.call_args_list for i in range(c.args[1],c.args[2]+1)),list(range(len(data))))
            stats = json.loads((root/'source.json').read_text())['stats']
            self.assertEqual((stats['raw'],stats['candidate'],stats['both']),(2,1,1))
            with self.assertRaises(ValueError):
                m.extract(m.Blocks(source,pool),m.Month('2027-01','bad',len(data),2),root)
            self.assertFalse((root/'source.json').exists())
