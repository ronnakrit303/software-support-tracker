import sqlite3
from datetime import date, datetime
from io import StringIO

import pytest
from fastapi.testclient import TestClient

from ops.public.summarize_study import FIELDS
from ops.public.summarize_study import summarize as summarize_study
from support_tracker import web
from support_tracker.usage import counter_path, summarize

COMPARE = "/compare?ubuntu=22.04"
PUBLIC_HOST = "tracker.example.test"
HEADER = ",".join(FIELDS) + "\n"


def test_default_web_does_not_create_a_counter(tmp_path, monkeypatch):
    monkeypatch.delenv("SUPPORT_TRACKER_USAGE_HOST", raising=False)
    database = tmp_path / "lifecycle.sqlite3"
    with TestClient(web.create_app(database), base_url=f"https://{PUBLIC_HOST}") as client:
        assert client.get(COMPARE).status_code == 200
    assert not counter_path(database).exists()


def test_counts_only_successful_public_comparisons_by_bangkok_day(tmp_path, monkeypatch):
    monkeypatch.setenv("SUPPORT_TRACKER_USAGE_HOST", PUBLIC_HOST.upper())
    database = tmp_path / "lifecycle.sqlite3"
    now = datetime.fromisoformat("2026-12-27T16:59:59Z")
    with TestClient(web.create_app(database, clock=lambda: now), base_url=f"https://{PUBLIC_HOST}") as client:
        assert client.get("/health").status_code == 200
        assert client.get("/").status_code == 200
        assert client.get("/compare").status_code == 400
        assert client.get("/compare?ubuntu=not-a-version").status_code == 400
        assert client.get(COMPARE, headers={"host": "staging.sst.test", "x-forwarded-host": PUBLIC_HOST}).status_code == 200
        assert client.get(COMPARE).status_code == 200
        assert client.get(COMPARE, headers={"host": f"{PUBLIC_HOST}:443"}).status_code == 200
        now = datetime.fromisoformat("2026-12-27T17:00:00Z")
        assert client.get(COMPARE).status_code == 200

    report = summarize(counter_path(database), date(2026, 12, 27), date(2026, 12, 28))
    assert report["successful_comparisons"] == 3
    assert report["daily"] == [{"day": "2026-12-27", "successful": 2}, {"day": "2026-12-28", "successful": 1}]


def test_counter_write_failure_does_not_break_comparison(tmp_path, monkeypatch):
    monkeypatch.setenv("SUPPORT_TRACKER_USAGE_HOST", PUBLIC_HOST)

    def unavailable(*_args):
        raise sqlite3.OperationalError("database is locked")

    monkeypatch.setattr(web, "record_comparison", unavailable)
    database = tmp_path / "lifecycle.sqlite3"
    with TestClient(web.create_app(database), base_url=f"https://{PUBLIC_HOST}") as client:
        assert client.get(COMPARE).status_code == 200


def test_study_uses_only_correct_pairs_and_reports_attempts_by_order():
    report = summarize_study(StringIO(
        HEADER
        + "2026-12-27,docs-first,40,10,true,true\n"
        + "2026-12-28,tracker-first,60,30,true,true\n"
        + "2026-12-28,tracker-first,,9,false,true\n"
    ))
    assert report["attempted_pairs"] == 3
    assert report["correct_pairs"] == 2
    assert report["docs_incorrect_or_incomplete"] == 1
    assert report["docs_accuracy_percent"] == 66.7
    assert report["tracker_accuracy_percent"] == 100.0
    assert report["accuracy_difference_pp"] == 33.3
    assert report["order_counts"] == {"docs-first": 1, "tracker-first": 2}
    assert report["docs_median_seconds"] == 50
    assert report["tracker_median_seconds"] == 20
    assert report["median_paired_reduction_percent"] == 62.5


def test_unmeasured_study_does_not_report_a_time_or_percent():
    report = summarize_study(StringIO(HEADER))
    assert report["attempted_pairs"] == report["correct_pairs"] == 0
    assert report["docs_accuracy_percent"] is report["tracker_accuracy_percent"] is None
    assert report["accuracy_difference_pp"] is None
    assert report["docs_median_seconds"] is None
    assert report["median_paired_reduction_percent"] is None


def test_study_rejects_nonfinite_time():
    with pytest.raises(ValueError, match="row 2"):
        summarize_study(StringIO(HEADER + "2026-12-27,docs-first,nan,12,true,true\n"))
