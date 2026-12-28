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

    def test_end_to_end(self):
        from scripts.elite_release import prepare, record, check_remote, assets
        import io
        game = titled().replace(b'1500', b'2410')
        data = zstandard.ZstdCompressor().compress(game + GAME.replace(b'abcdef01',b'abcdef02') +
                  titled().replace(b'abcdef01',b'abcdef03').replace(b'180+0',b'60+0'))
        source = m.Month('2027-01',hashlib.sha256(data).hexdigest(),len(data),3)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            m.extract(io.BytesIO(data),source,root)
            entry = prepare(root,source)
            self.assertEqual([v['included'] for v in entry['editions'].values()],[2,2,1])
            remote = {'assets':[dict(name=name,size=f['bytes'],digest='sha256:'+f['sha256'])
                                for name,f in assets(entry)]}
            self.assertEqual(len(remote['assets']),6)
            check_remote(entry, remote, 'elite-2027-01')
            remote['assets'][0]['size'] += 1
            with self.assertRaises(ValueError):
                check_remote(entry,remote,'elite-2027-01')
            record(root,entry)
            with self.assertRaises(ValueError):
                record(root,entry)
            self.assertEqual(json.loads((root/'elite.json').read_text())['latest'],'2027-01')
            self.assertEqual(set(json.loads((root/'masters.json').read_text())['editions']),{'all','study'})

    def test_resume_trusted_artifact(self):
        source = m.Month('2026-11','abc',50,2)
        runs = {'workflow_runs': [dict(event='pull_request',head_repository={'full_name':'org/repo'}),
                                  dict(id=42,event='schedule',head_repository={'full_name':'org/repo'},run_attempt=2)]}
        artifact = {'artifacts':[dict(name='candidates-2026-11-2',expired=False)]}
        with tempfile.TemporaryDirectory() as tmp, patch.dict(m.os.environ, GITHUB_REPOSITORY='org/repo'), \
                patch.object(m.subprocess,'check_output') as api, patch.object(m.subprocess,'run') as download:
            root = Path(tmp)
            (root/'source.json').write_text(json.dumps(dict(source=m.asdict(source))))
            api.side_effect = [json.dumps(runs),json.dumps(artifact)]
            self.assertTrue(m.restore(source,root))
            self.assertEqual(download.call_args.args[0][3],'42')
            artifact['artifacts'][0]['expired'] = True
            api.side_effect = [json.dumps(runs),json.dumps(artifact)]
            self.assertFalse(m.restore(source,root))
            download.assert_called_once()
