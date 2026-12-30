import re
import sqlite3
from datetime import date, datetime, timedelta
from html import unescape

import pytest
from fastapi.testclient import TestClient

from support_tracker import web
from support_tracker.catalog import PRODUCTS, OfficialRelease, SupportWindow
from support_tracker.lifecycle import assess
from support_tracker.storage import initialize, record_refresh
from support_tracker.upgrade_plan import (
    Timeline,
    build_deadline_axis,
    next_action,
    timeline_segments,
)
from support_tracker.usage import counter_path, summarize

STACK = {"ubuntu": "22.04", "python": "3.11", "postgresql": "15"}
PUBLIC_HOST = "tracker.example.test"


def seed_snapshots(db, stamp, *, stale=None):
    initialize(db)
    for slug, release in STACK.items():
        saved_at = stamp - timedelta(hours=48) if slug == stale else stamp
        record_refresh(db, slug, saved_at, saved_at, {release: {}})


@pytest.mark.parametrize(
    ("days_left", "action"),
    [(-1, "expired"), (0, "near_eol"), (90, "near_eol"), (91, "supported")],
)
def test_action_uses_the_security_deadline(days_left, action):
    cutoff = PRODUCTS["postgresql"].releases["15"].standard
    as_of = date.fromisoformat(cutoff.ends_on) - timedelta(days=days_left)
    assert next_action(assess(cutoff, as_of), "fresh")[0] == action


def test_month_cutoff_and_conditional_extension_are_separate_segments():
    timeline = Timeline(date(2022, 1, 1), date(2033, 1, 1))
    ubuntu = PRODUCTS["ubuntu"].releases["22.04"]
    ubuntu_segments = timeline_segments(ubuntu, timeline)
    assert [segment["kind"] for segment in ubuntu_segments] == ["standard", "month", "extended", "month"]
    assert ubuntu_segments[1]["left"] == timeline.position(date(2027, 5, 1))
    assert ubuntu_segments[2]["left"] == timeline.position(date(2027, 6, 1))
    assert next_action(assess(ubuntu.standard, date(2027, 5, 10)), "fresh")[0] == "review"

    python = PRODUCTS["python"].releases["3.11"]
    assert [segment["kind"] for segment in timeline_segments(python, timeline)] == [
        "active", "security", "month",
    ]
    assert next_action(assess(python.standard, date(2026, 12, 27)), "fresh")[0] == "supported"

    postgres = PRODUCTS["postgresql"].releases["15"]
    assert timeline_segments(postgres, timeline)[-1] == {
        "kind": "cutoff", "left": timeline.position(date(2027, 11, 11)), "width": 0,
    }


def test_signed_day_axis_is_linear_and_preserves_month_uncertainty():
    items = [
        {"slug": slug, "official": OfficialRelease(SupportWindow(ends_on, precision, ""))}
        for slug, ends_on, precision in (
            ("overdue", "2027-05-05", "day"),
            ("month", "2027-05", "month"),
            ("future", "2027-06-04", "day"),
        )
    ]
    axis = build_deadline_axis(items, date(2027, 5, 15))
    assert axis["today"] == 50
    assert [(tick["days"], tick["left"]) for tick in axis["ticks"]] == [
        (-20, 0), (-10, 25), (0, 50), (10, 75), (20, 100),
    ]
    overdue, month, future = [item["deadline_days"] for item in items]
    assert overdue["solid"] == {"left": 25, "width": 25}
    assert future["solid"] == {"left": 50, "width": 50}
    assert (month["first"], month["last"]) == (-14, 16)
    assert month["solid"]["width"] == 0
    assert month["range"] == {"left": 15, "width": 75}


def test_existing_study_url_links_to_the_plan_without_counting_the_plan(tmp_path, monkeypatch):
    monkeypatch.setenv("SUPPORT_TRACKER_USAGE_HOST", PUBLIC_HOST)
    database = tmp_path / "previous.sqlite3"
    now = datetime.fromisoformat("2027-06-01T02:00:00Z")
    seed_snapshots(database, now)
    with TestClient(web.create_app(database, clock=lambda: now), base_url=f"https://{PUBLIC_HOST}") as client:
        comparison = client.get("/compare?ubuntu=22.04&python=3.11&postgresql=15")
        assert comparison.status_code == 200
        assert comparison.text.count('class="release"') == 3
        link = re.search(r'href="([^"]+/upgrade-plan\?[^"]+)"', comparison.text)
        assert link
        plan = client.get(unescape(link[1]))
        assert plan.status_code == 200
        assert re.findall(r'data-product="([^"]+)" data-action="([^"]+)"', plan.text) == [
            ("ubuntu", "expired"), ("python", "supported"), ("postgresql", "supported"),
        ]
        assert re.findall(r'data-chart-product="([^"]+)" data-chart-action="([^"]+)"', plan.text) == [
            ("ubuntu", "expired"), ("python", "supported"), ("postgresql", "supported"),
        ]
        assert '<details class="support-details">' in plan.text
        assert plan.text.count('class="deadline-range"') == 2
        assert plan.text.count('class="deadline-solid"') == 3
        assert 'datetime="2027-05"' in plan.text and "การเปิดใช้ Ubuntu Pro" in plan.text
        assert 'datetime="2032-05"' in plan.text and 'class="timeline-bar extended"' in plan.text
        assert 'class="timeline-bar security"' in plan.text and 'datetime="2024-04-02"' in plan.text
        assert 'datetime="2027-11-11"' in plan.text
        assert client.get("/health").json()["snapshots"] == dict.fromkeys(STACK, "fresh")
    assert summarize(counter_path(database), date(2027, 6, 1), date(2027, 6, 1))["successful_comparisons"] == 1


def test_stale_data_and_unreviewed_cycles_are_flagged_without_inventing_a_date(tmp_path):
    database = tmp_path / "stale.sqlite3"
    now = datetime.fromisoformat("2027-06-01T02:00:00Z")
    seed_snapshots(database, now, stale="ubuntu")
    record_refresh(database, "python", now + timedelta(minutes=1), now + timedelta(minutes=1), {"99.1": {}})
    with TestClient(web.create_app(database, clock=lambda: now + timedelta(minutes=1))) as client:
        partial = client.get("/upgrade-plan", params={"ubuntu": "22.04", "python": "99.1", "postgresql": "15"})
        assert partial.status_code == 200
        assert re.findall(r'data-product="([^"]+)" data-action="([^"]+)"', partial.text) == [
            ("postgresql", "supported"), ("ubuntu", "review"), ("python", "review"),
        ]
        assert "รอช่วงซัพพอร์ตที่ยืนยันได้" in partial.text
        assert "ข้อมูลเก่า ควรยืนยันกับผู้ผลิต" in partial.text
        assert "ยังไม่มีวันสิ้นสุดที่ยืนยันได้" in partial.text
        assert 'datetime="2027-05"' in partial.text
        assert 'datetime="2027-10"' not in partial.text


def test_plan_handles_invalid_selection_and_database_error(tmp_path, monkeypatch):
    with TestClient(web.create_app(tmp_path / "new.sqlite3")) as client:
        assert client.get("/upgrade-plan").status_code == 400
        assert client.get("/upgrade-plan?ubuntu=99.99").status_code == 400
        missing = client.get("/upgrade-plan?ubuntu=22.04")
        assert missing.status_code == 200 and 'data-action="review"' in missing.text

        def unavailable(_path):
            raise sqlite3.OperationalError("database is locked")

        monkeypatch.setattr(web, "read_snapshots", unavailable)
        response = client.get("/upgrade-plan?ubuntu=22.04")
        assert response.status_code == 503 and "กลับไปเลือกเวอร์ชัน" in response.text
