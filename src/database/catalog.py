"""One SQLite file per provider. Combined searches never modify the originals."""
import re
import sqlite3
from contextlib import contextmanager, closing
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Source:
    key: str
    origin: str
    license: str

    def __post_init__(self):
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,39}", self.key):
            raise ValueError("Invalid provider key")

    def database(self, root):
        return Path(root) / f"arcana_{self.key}_master.db"


TWIC = Source("twic", "https://theweekinchess.com/twic", "pending")
BROADCASTS = Source("lichess_broadcasts", "https://database.lichess.org/#broadcasts", "CC-BY-SA-4.0")
ONLINE = Source("lichess_online", "https://database.lichess.org/#standard_games", "CC0-1.0")


@contextmanager
def library(root, sources):
    """Query all_games, optionally filtering by source. IDs are local to each source."""
    with closing(sqlite3.connect(":memory:", uri=True)) as db:
        sources = list(sources)
        queries = []
        for i, source in enumerate(sources):
            alias = f"provider{i}"
            uri = source.database(root).resolve().as_uri() + "?mode=ro"
            db.execute(f"ATTACH DATABASE ? AS {alias}", (uri,))
            queries.append(f"SELECT '{source.key}' AS source, twic_issue AS batch, * FROM {alias}.games")
        if not queries or len({s.key for s in sources}) != len(queries):
            raise ValueError("Choose distinct sources")
        db.execute("CREATE TEMP VIEW all_games AS " + " UNION ALL ".join(queries))
        db.execute("PRAGMA query_only=ON")
        yield db


def snapshot(root, sources, destination):
    """Optional local export, with provenance. Never uploaded by the weekly job."""
    sources = list(sources)
    destination = Path(destination)
    with library(root, sources) as db:
        # Reserve a new file exclusively. Never overwrite a provider's original.
        destination.touch(exist_ok=False)
        try:
            db.execute("PRAGMA query_only=OFF")
            db.execute("ATTACH DATABASE ? AS snapshot", (str(destination.resolve()),))
            with db:
                db.execute("CREATE TABLE snapshot.sources(source TEXT PRIMARY KEY, origin TEXT, license TEXT)")
                db.executemany("INSERT INTO snapshot.sources VALUES(?,?,?)",
                               [(s.key, s.origin, s.license) for s in sources])
                db.execute("CREATE TABLE snapshot.games AS SELECT * FROM all_games")
                db.execute("CREATE UNIQUE INDEX snapshot.source_game ON games(source,id)")
                db.execute("CREATE INDEX snapshot.by_white ON games(white)")
                db.execute("CREATE INDEX snapshot.by_black ON games(black)")
        except Exception:
            destination.unlink(missing_ok=True)
            raise
