import hashlib
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path


def fingerprint(connection: sqlite3.Connection) -> str:
    rows = connection.execute(
        "SELECT product, releases_json, last_success_at FROM product_snapshots "
        "WHERE releases_json IS NOT NULL ORDER BY product"
    ).fetchall()
    if not {"ubuntu", "python", "postgresql"} <= {row[0] for row in rows}:
        raise SystemExit("Expected usable snapshots of all three products")
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


mode, source, *targets = sys.argv[1:]
uri = Path(source).resolve().as_uri() + "?mode=ro"
with closing(sqlite3.connect(uri, uri=True)) as database:
    if mode == "backup":
        with closing(sqlite3.connect(targets[0])) as copy:
            database.backup(copy)
            print(fingerprint(copy), flush=True)
    elif mode == "failures":
        count = database.execute(
            "SELECT count(*) FROM product_snapshots WHERE refresh_failed = 1 "
            "AND product IN ('ubuntu', 'python', 'postgresql')"
        ).fetchone()[0]
        print(count)
    elif mode == "fingerprint":
        if database.execute("PRAGMA quick_check").fetchone() != ("ok",):
            raise SystemExit("SQLite quick_check failed")
        print(fingerprint(database))
    else:
        raise SystemExit("Invalid SQLite rehearsal action")
