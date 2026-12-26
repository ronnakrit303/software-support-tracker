import json
import os
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from support_tracker.lifecycle import STALE_AFTER


@dataclass(frozen=True)
class Snapshot:
    releases: dict[str, dict[str, str | None]]
    last_success_at: datetime | None
    refresh_failed: bool

    def freshness(self, now: datetime) -> str:
        if self.last_success_at is None:
            return "unavailable"
        return "stale" if now - self.last_success_at >= STALE_AFTER else "fresh"


def database_path() -> Path:
    return Path(os.environ.get("SUPPORT_TRACKER_DB", "data/lifecycle.sqlite3"))


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def initialize(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS product_snapshots (
                product TEXT PRIMARY KEY,
                releases_json TEXT,
                last_success_at TEXT,
                last_attempt_started_at TEXT NOT NULL,
                refresh_failed INTEGER NOT NULL,
                CHECK ((releases_json IS NULL) = (last_success_at IS NULL))
            )
        """)


def read_snapshots(path: Path) -> dict[str, Snapshot]:
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as connection:
        rows = connection.execute("""
            SELECT product, releases_json, last_success_at, refresh_failed
            FROM product_snapshots
        """).fetchall()
    return {
        product: Snapshot(
            json.loads(releases) if releases is not None else {},
            datetime.fromisoformat(last_success_at) if last_success_at else None,
            bool(refresh_failed),
        )
        for product, releases, last_success_at, refresh_failed in rows
    }


def record_refresh(
    path: Path,
    product: str,
    started_at: datetime,
    finished_at: datetime,
    releases: dict[str, dict[str, str | None]] | None,
) -> None:
    attempt = started_at.astimezone(timezone.utc).isoformat(timespec="microseconds")
    saved_at = finished_at.astimezone(timezone.utc).isoformat() if releases is not None else None
    payload = json.dumps(releases) if releases is not None else None

    # A failed refresh never clears the last good snapshot. An overlapping older
    # attempt cannot overwrite the outcome of a more recently started attempt.
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("""
            INSERT INTO product_snapshots VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(product) DO UPDATE SET
                releases_json = COALESCE(excluded.releases_json, product_snapshots.releases_json),
                last_success_at = COALESCE(excluded.last_success_at, product_snapshots.last_success_at),
                last_attempt_started_at = excluded.last_attempt_started_at,
                refresh_failed = excluded.refresh_failed
            WHERE excluded.last_attempt_started_at >= product_snapshots.last_attempt_started_at
        """, (product, payload, saved_at, attempt, releases is None))
