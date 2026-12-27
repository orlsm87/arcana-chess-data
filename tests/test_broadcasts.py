import datetime
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import zstandard
from src import broadcasts as b


def sample(num, moves='1. e4 e5', variant='Standard', result='1-0'):
    return f'''[Event "Campeche"]
[White "Álvarez"]
[Black "Robles"]
[WhiteFideId "123"]
[BlackFideId "456"]
[GameURL "https://lichess.org/broadcast/test/{num}"]
[Variant "{variant}"]
[Result "{result}"]

{moves} {result}

'''


class TestBroadcasts(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        self.archive = self.root / "file.zst"
        pgn = (sample(1, '1. e4 {nota} e5 (1... c5)') + sample(1) + sample(2, '1. e5')
               + sample(3, variant='Chess960') + sample(4, result='*') + sample(5))
        self.archive.write_bytes(zstandard.ZstdCompressor().compress(pgn.encode()))
        self.sha = b.calculate_sha256(str(self.archive))

    def test_files(self):
        m = b.build('2025-12', self.archive, self.sha, self.root)
        self.assertEqual(m['stats'], dict(raw=6, included=2, duplicate=1, invalid=1,
                                         variant=1, incomplete=1))
        for name, info in m['files'].items():
            self.assertEqual(b.calculate_sha256(str(self.root/name)), info['sha256'])
        with zipfile.ZipFile(next(self.root.glob('*.zip'))) as z:
            self.assertIn(b.LICENSE, z.read('LICENSE.txt').decode())
            text = z.read(z.namelist()[0]).decode()
            self.assertIn('[WhiteFideId "123"]', text)
            self.assertIn('GameURL', text)
            self.assertNotIn('nota', text)
            self.assertNotIn('c5', text)
            self.assertIn('1-0\n\n[Event', text)
        with zstandard.open(next(self.root.glob('*.db.zst')), 'rb') as f:
            (self.root/'test.db').write_bytes(f.read())
        with sqlite3.connect(self.root/'test.db') as db:
            self.assertEqual(db.execute('PRAGMA journal_mode').fetchone()[0], 'delete')
            self.assertEqual(db.execute('SELECT COUNT(*) FROM games WHERE twic_issue=202512').fetchone()[0], 2)
            self.assertEqual(db.execute("SELECT value FROM metadata WHERE key='license'").fetchone()[0], 'CC-BY-SA-4.0')

    def test_integrity(self):
        with self.assertRaises(ValueError):
            b.build('2026-01', self.archive, '0'*64, self.root)
        self.assertFalse(list(self.root.glob('*.zip')))

    def test_planning(self):
        sums = b.index(''.join(f'{self.sha}  lichess_db_broadcast_{m}.pgn.zst\n'
                               for m in ('2025-11','2025-12','2026-01','2026-02')))
        today = datetime.date(2026, 2, 1)
        old = dict(source='lichess_broadcasts', months={'2025-12': dict(source_sha256=self.sha)})
        self.assertEqual(b.pending(sums, old, today), ['2026-01','2025-11'])
        sums['2025-12'] = 'a'*64
        self.assertEqual(len(b.pending(sums, old, today)), 3)
        with self.assertRaises(ValueError):
            b.pending(sums, {'source':'twic'}, today)

    def test_replay(self):
        path = self.root/'catalog.json'
        def fake(url, file):
            if url.endswith('.txt'):
                file.write_text(f'{self.sha}  lichess_db_broadcast_2025-01.pgn.zst\n')
            else:
                file.write_bytes(self.archive.read_bytes())
        with patch.object(b, 'download', fake), patch.object(b, 'release') as publish, patch.object(
                b, 'build', return_value=dict(source_sha256=self.sha, games=2)):
            b.sync(path, 1, True)
            b.sync(path, 1, True)
            publish.assert_called_once()
        self.assertEqual(json.loads(path.read_text())['total_games'], 2)

    def test_backfill_resumes_and_reports_coverage(self):
        path = self.root/'catalog.json'
        def fake(url, file):
            if url.endswith('.txt'):
                file.write_text(''.join(f'{self.sha}  lichess_db_broadcast_{m}.pgn.zst\n'
                                        for m in ['2020-01', '2025-01', '2099-01']))
            else:
                file.write_bytes(self.archive.read_bytes())
        with patch.object(b, 'download', fake), patch.object(b, 'release') as publish, patch.object(
                b, 'build', return_value=dict(source_sha256=self.sha, games=2)):
            b.sync(path, 1, True)
            partial = json.loads(path.read_text())
            self.assertEqual(partial['available_months'], ['2020-01', '2025-01'])
            self.assertEqual(list(partial['months']), ['2025-01'])
            b.sync(path, 1, True)
            b.sync(path, 1, True)
            self.assertEqual(publish.call_count, 2)
        complete = json.loads(path.read_text())
        self.assertEqual(sorted(complete['months']), complete['available_months'])
        self.assertEqual(complete['total_games'], 4)
        self.assertEqual(complete['latest'], '2025-01')

    def test_local_library(self):
        from src import assemble_broadcasts as a
        from src.database.catalog import library, BROADCASTS
        from shutil import copyfile
        months = ['2025-12','2026-01']
        items = {}
        for month in months:
            item = b.build(month, self.archive, self.sha, self.root)
            for name, info in item['files'].items():
                info['download_url'] = 'https://github.com/orlsm87/arcana-chess-data/releases/download/test/' + name
            items[month] = item
        catalog = dict(source=BROADCASTS.key, license=BROADCASTS.license, months=items)
        with patch.object(a, 'download', lambda url, dest: copyfile(self.root/Path(url).name, dest)):
            catalog['available_months'] = ['2025-11', *months]
            with patch.object(Path, 'read_text', return_value=json.dumps(catalog)):
                a.main(['--all', '--directory', str(self.root)])
            with self.assertRaises(FileExistsError):
                a.assemble(catalog, months, self.root)
        with library(self.root,[BROADCASTS]) as conn:
            self.assertEqual(conn.execute('SELECT batch,count(*) FROM all_games GROUP BY batch ORDER BY batch').fetchall(),
                             [(202512,2),(202601,2)])
