import argparse
import json
import logging
import re
from collections.abc import Callable
from datetime import date, datetime
from pathlib import Path

import httpx

from support_tracker.catalog import PRODUCTS
from support_tracker.storage import (
    database_path,
    finish_updater_run,
    initialize,
    read_updater_history,
    record_refresh,
    start_updater_run,
    utc_now,
)

FEED_BASE = "https://endoflife.date/api/v1/products"
DATE_FIELDS = ("eoasFrom", "eolFrom", "eoesFrom")
LOG = logging.getLogger(__name__)


def parse_releases(payload: object, slug: str) -> dict[str, dict[str, str | None]]:
    if not isinstance(payload, dict):
        raise ValueError("Expected an API object")  # noqa: TRY004
    schema = payload.get("schema_version")
    result = payload.get("result")
    if not isinstance(schema, str) or not schema.startswith("1."):
        raise ValueError("Unexpected API schema version")
    if not isinstance(result, dict) or result.get("name") != slug:
        raise ValueError("Unexpected API product")
    rows = result.get("releases")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list of releases")

    releases = {}
    for row in rows:
        cycle = row.get("name") if isinstance(row, dict) else None
        if not isinstance(cycle, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+){0,2}", cycle):
            raise ValueError("Invalid release cycle")
        if cycle in releases:
            raise ValueError("Duplicate release cycle")
        dates = {field: row.get(field) for field in DATE_FIELDS}
        for value in dates.values():
            if value is not None and (
                not isinstance(value, str) or date.fromisoformat(value).isoformat() != value
            ):
                raise ValueError("Invalid milestone date")
        releases[cycle] = dates

    if PRODUCTS[slug].default_cycle not in releases:
        raise ValueError("Missing the default release cycle")
    return releases


def refresh_product(
    path: Path,
    client: httpx.Client,
    slug: str,
    clock: Callable[[], datetime] = utc_now,
) -> bool:
    started_at = clock()
    try:
        response = client.get(f"{FEED_BASE}/{slug}/")
        response.raise_for_status()
        releases = parse_releases(response.json(), slug)
    except (httpx.HTTPError, ValueError) as error:
        record_refresh(path, slug, started_at, clock(), None)
        LOG.warning("%s refresh failed (%s)", slug, type(error).__name__)
        return False

    record_refresh(path, slug, started_at, clock(), releases)
    LOG.info("%s snapshot saved (%d cycles)", slug, len(releases))
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Refresh lifecycle snapshots")
    parser.add_argument("--history", action="store_true", help="Print the 30 most recent updater runs as JSON")
    args = parser.parse_args(argv)
    path = database_path()
    if args.history:
        print(json.dumps(read_updater_history(path), indent=2))
        return 0

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
    initialize(path)
    run_id = start_updater_run(path, utc_now())
    with httpx.Client(timeout=10.0) as client:
        outcomes = {slug: refresh_product(path, client, slug, utc_now) for slug in PRODUCTS}
    finish_updater_run(path, run_id, utc_now(), outcomes)
    return 0 if all(outcomes.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
