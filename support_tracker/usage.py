"""Daily aggregate counts for successful comparisons on the public hostname."""

import argparse
import json
import re
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from support_tracker.storage import database_path

HOST_LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"


def public_hostname(raw: str) -> str:
    host = raw.strip().lower()
    if host and (len(host) > 253 or not re.fullmatch(rf"(?:{HOST_LABEL}\.)+[a-z]{{2,63}}", host)):
        raise ValueError("SUPPORT_TRACKER_USAGE_HOST must be a hostname without a scheme or port")
    return host


def counter_path(lifecycle: Path) -> Path:
    return lifecycle.with_suffix(".comparisons.sqlite3")


def initialize_counter(path: Path) -> None:
    with closing(sqlite3.connect(path, timeout=0.2)) as connection, connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS daily_comparisons (
                day TEXT PRIMARY KEY,
                successful INTEGER NOT NULL CHECK (successful >= 0)
            )
        """)


def record_comparison(path: Path, day: date) -> None:
    with closing(sqlite3.connect(path, timeout=0.2)) as connection, connection:
        connection.execute("""
            INSERT INTO daily_comparisons (day, successful) VALUES (?, 1)
            ON CONFLICT(day) DO UPDATE SET successful = successful + 1
        """, (day.isoformat(),))


def summarize(path: Path, first: date, last: date) -> dict:
    if last < first:
        raise ValueError("The last day must be on or after the first day")
    uri = path.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        rows = connection.execute("""
            SELECT day, successful FROM daily_comparisons
            WHERE day BETWEEN ? AND ? ORDER BY day
        """, (first.isoformat(), last.isoformat())).fetchall()
    return {
        "timezone": "Asia/Bangkok",
        "from": first.isoformat(),
        "through": last.isoformat(),
        "successful_comparisons": sum(count for _, count in rows),
        "daily": [{"day": day, "successful": count} for day, count in rows],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from", dest="first", type=date.fromisoformat, required=True)
    parser.add_argument("--through", type=date.fromisoformat, required=True)
    args = parser.parse_args()
    try:
        result = summarize(counter_path(database_path()), args.first, args.through)
    except (sqlite3.Error, ValueError) as error:
        parser.error(f"Cannot read comparison counts: {error}")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
