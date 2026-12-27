import json
import sqlite3
import tempfile
import unittest
import zipfile
from pathlib import Path

from src.api.generate_manifest import calculate_sha256
from src.api.sync import prepare_updates
from src.database.master_builder import MasterDatabase
from src.database.catalog import TWIC, ONLINE, library
from src.parser.pgn_cleaner import stream_pgn_games


def games(n):
    return stream_pgn_games(f'''[Event "Test {n}"]
[Site "MX"]
[White "Álvarez, Juan"]
[Black "Beta"]
[Result "1-0"]

1. e4 e5 2. Nf3 1-0

'''.splitlines())


class SyncTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.db = MasterDatabase(TWIC.database(self.root))
        self.db.ingest_games(10, games(10))

    def publish(self, old, target, fetch=games):
        return prepare_updates(self.db, TWIC, 10, target, old, "https://example.org", fetch, self.root)

    def test_backfill_and_replay(self):
        self.db.ingest_games(12, games(12))
        calls = []
        added, manifest = self.publish({}, 13, lambda i: calls.append(i) or games(i))
        self.assertEqual(calls, [11, 13])
        self.assertEqual(added, 2)
        self.assertEqual([d['issue'] for d in manifest['deltas']], [11, 12, 13])
        self.assertEqual(self.publish(manifest, 13), (0, manifest))
        self.assertEqual(self.db.ingest_games(11, games(11)), 0)
        self.assertEqual(self.db.get_stats()['total_games'], 4)
        for item in manifest['deltas']:
            n = item['issue']
            file = self.root / f'twic_{n}.zip'
            self.assertEqual(calculate_sha256(file), item['sha256'])
            with zipfile.ZipFile(file) as archive:
                rows = json.loads(archive.read('games.json'))
                self.assertEqual(archive.read(f'twic_{n}.pgn').decode().strip(), rows[0]['pgn'].strip())
            with self.db.get_connection() as db:
                self.assertEqual(rows[0]['pgn'], db.execute('SELECT pgn FROM games WHERE twic_issue=?', (n,)).fetchone()[0])

    def test_atomic_failure(self):
        def broken():
            yield from games(11)
            raise ValueError("interrupted")
        with self.assertRaises(ValueError):
            self.db.ingest_games(11, broken(), batch_size=1)
        with self.assertRaises(ValueError):
            self.publish({}, 13, lambda n: [])
        self.assertFalse(self.db.is_issue_processed(11))
        self.assertEqual(self.db.get_stats()['total_games'], 1)

    def test_separate_and_combined(self):
        other = MasterDatabase(ONLINE.database(self.root))
        other.ingest_games(10, games(10))
        with library(self.root, [TWIC, ONLINE]) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM all_games').fetchone()[0], 2)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM all_games WHERE source='twic'").fetchone()[0], 1)
            with self.assertRaises(sqlite3.OperationalError):
                db.execute('DELETE FROM provider0.games')
        with self.assertRaises(ValueError):
            self.publish({"source": ONLINE.key}, 12)

    def test_snapshot_preserves_overlapping_ids(self):
        from src.database.catalog import snapshot
        other = MasterDatabase(ONLINE.database(self.root))
        other.ingest_games(10, games(10))
        dest = self.root / "combined.db"
        snapshot(self.root, [TWIC, ONLINE], dest)
        with sqlite3.connect(dest) as combined:
            rows = combined.execute("SELECT source,id FROM games ORDER BY source").fetchall()
            self.assertEqual(rows, [(ONLINE.key, 1), (TWIC.key, 1)])
            self.assertEqual(combined.execute("SELECT COUNT(*) FROM sources").fetchone()[0], 2)
        with self.assertRaises(FileExistsError):
            snapshot(self.root, [TWIC], dest)
