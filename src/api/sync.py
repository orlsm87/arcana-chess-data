"""Publish a contiguous set of immutable, verified updates per provider."""
from pathlib import Path
from contextlib import closing
from src.api.generate_manifest import calculate_sha256


def prepare_updates(db, source, baseline, target, previous, release_url, fetch_games, output="dist"):
    if previous.get("source", "twic") != source.key:
        raise ValueError("Unexpected provider")
    if db.db_path.name != source.database(".").name:
        raise ValueError("Unexpected database")
    added = 0
    for issue in db.missing_batches(target, baseline):
        added += db.ingest_games(issue, fetch_games(issue))
    old = {item["issue"]: item for item in previous.get("deltas", [])}
    entries = []
    with closing(db.get_connection()) as conn:
        for issue in range(baseline+1, target+1):
            count = conn.execute("SELECT games_count FROM processed_issues WHERE issue=?", (issue,)).fetchone()[0]
            item = old.get(issue)
            if not item or item["games_count"] != count or len(item.get("sha256", "")) != 64:
                path = Path(db.create_weekly_delta_package(issue, output, source))
                item = dict(issue=issue, games_count=count, sha256=calculate_sha256(path),
                            download_url=f"{release_url}/{path.name}")
            entries.append(item)
        if not entries:
            raise ValueError("No packages")
        with conn:
            conn.executemany("INSERT OR REPLACE INTO metadata(key,value) VALUES (?,?)",
                             [(f"sync:{source.key}:{d['issue']}", d["sha256"]) for d in entries])
    db.checkpoint()
    return added, dict(version="2.0", source=source.key, origin=source.origin, license=source.license,
                       baseline=baseline, deltas=entries, weekly_delta=entries[-1])
