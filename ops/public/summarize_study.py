"""Summarize an anonymous, paired human timing study."""

import argparse
import csv
import json
from datetime import date
from math import isfinite
from pathlib import Path
from statistics import median
from typing import TextIO

FIELDS = ("observed_on", "order", "docs_seconds", "tracker_seconds", "docs_correct", "tracker_correct")
ORDERS = ("docs-first", "tracker-first")


def measure(row: dict[str, str], method: str) -> tuple[bool, float | None]:
    flag = row[f"{method}_correct"].strip().lower()
    if flag not in {"true", "false"}:
        raise ValueError("Correctness must be true or false")
    raw_seconds = row[f"{method}_seconds"].strip()
    if not raw_seconds and flag == "false":
        return False, None
    seconds = float(raw_seconds)
    if not isfinite(seconds) or seconds <= 0:
        raise ValueError("Elapsed seconds must be finite and positive")
    return flag == "true", seconds


def summarize(source: TextIO) -> dict:
    rows = csv.DictReader(source)
    if rows.fieldnames != list(FIELDS):
        raise ValueError("Use the columns in ops/public/study.csv")

    dates: list[date] = []
    pairs: list[tuple[float, float]] = []
    order_counts = dict.fromkeys(ORDERS, 0)
    docs_incorrect = tracker_incorrect = 0
    for line, row in enumerate(rows, start=2):
        try:
            if set(row) != set(FIELDS) or None in row.values():
                raise ValueError("Expected all timing study columns")
            order = row["order"].strip()
            if order not in ORDERS:
                raise ValueError("Order must be docs-first or tracker-first")
            observed = date.fromisoformat(row["observed_on"].strip())
            docs_ok, docs_seconds = measure(row, "docs")
            tracker_ok, tracker_seconds = measure(row, "tracker")
        except ValueError as error:
            raise ValueError(f"CSV row {line}: {error}") from error
        dates.append(observed)
        order_counts[order] += 1
        docs_incorrect += not docs_ok
        tracker_incorrect += not tracker_ok
        if docs_ok and tracker_ok and docs_seconds is not None and tracker_seconds is not None:
            pairs.append((docs_seconds, tracker_seconds))

    attempts = len(dates)
    return {
        "first_day": min(dates).isoformat() if dates else None,
        "last_day": max(dates).isoformat() if dates else None,
        "attempted_pairs": attempts,
        "correct_pairs": len(pairs),
        "order_counts": order_counts,
        "docs_incorrect_or_incomplete": docs_incorrect,
        "tracker_incorrect_or_incomplete": tracker_incorrect,
        "docs_accuracy_percent": round(100 * (attempts - docs_incorrect) / attempts, 1) if attempts else None,
        "tracker_accuracy_percent": round(100 * (attempts - tracker_incorrect) / attempts, 1) if attempts else None,
        "accuracy_difference_pp": round(100 * (docs_incorrect - tracker_incorrect) / attempts, 1) if attempts else None,
        "docs_median_seconds": round(median(doc for doc, _ in pairs), 3) if pairs else None,
        "tracker_median_seconds": round(median(web for _, web in pairs), 3) if pairs else None,
        "median_paired_reduction_percent": (
            round(median((doc - web) / doc * 100 for doc, web in pairs), 1) if pairs else None
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    try:
        with args.csv.open(encoding="utf-8-sig", newline="") as source:
            report = summarize(source)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
