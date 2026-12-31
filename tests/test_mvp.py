import json
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from support_tracker.catalog import CORE_PRODUCTS, PRODUCTS
from support_tracker.lifecycle import assess
from support_tracker.storage import initialize, read_snapshots, record_refresh
from support_tracker.updater import refresh_product
from support_tracker.web import create_app

FIXTURES = Path(__file__).parent / "fixtures" / "lifecycle"


def fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


VENDORS = fixture("vendor-releases.json")["releases"]
STATUS_CASES = fixture("status-cases.json")["cases"]
REFRESH_CASES = fixture("refresh-cases.json")["cases"]


def payload(slug, releases):
    return {"schema_version": "1.2.1", "result": {"name": slug, "releases": releases}}


def refresh(path, slug, clock, rows, mode="success"):
    def upstream(request):
        assert request.url == f"https://endoflife.date/api/v1/products/{slug}/"
        if mode == "timeout":
            raise httpx.ReadTimeout("API timeout", request=request)
        if mode == "http_error":
            return httpx.Response(503)
        return httpx.Response(200, json=payload(slug, rows))

    with httpx.Client(transport=httpx.MockTransport(upstream)) as client:
        return refresh_product(path, client, slug, clock)


def seed_all(path, stamp):
    initialize(path)
    for vendor in VENDORS.values():
        assert refresh(path, vendor["product"], lambda: stamp, [vendor["feed_release"]])


def test_content_type_sniffing_is_disabled_for_app_responses(tmp_path):
    with TestClient(create_app(tmp_path / "headers.sqlite")) as client:
        for route, status in (("/", 200), ("/health", 200), ("/static/site.css", 200),
                              ("/compare?python=invalid", 400), ("/unknown", 404)):
            response = client.get(route)
            assert response.status_code == status
            assert response.headers["X-Content-Type-Options"] == "nosniff"


def test_comparison_with_three_products_and_no_account(tmp_path):
    db = tmp_path / "mvp.sqlite"
    now = datetime.fromisoformat("2027-06-01T02:00:00Z")
    seed_all(db, now)
    with TestClient(create_app(db, clock=lambda: now)) as client:
        picker = client.get("/catalog")
        assert picker.status_code == 200
        assert 'lang="th"' in picker.text
        assert 'name="ubuntu"' in picker.text
        assert client.get("/static/site.css").status_code == 200
        result = client.get("/compare?ubuntu=22.04&python=3.11&postgresql=15")
        assert result.status_code == 200 and "set-cookie" not in result.headers
        assert result.text.count('class="release"') == 3
        assert result.text.index('data-product="ubuntu"') < result.text.index('data-product="python"')
        assert 'data-support-status="expired"' in result.text
        assert 'data-support="extended"' in result.text
        for vendor in VENDORS.values():
            standard = vendor["official"]["standard"]
            assert f'datetime="{standard["ends_on"]}"' in result.text
            assert standard["source_url"] in result.text
        assert result.text.count('datetime="2027-06-01T02:00:00+00:00"') == 3
        assert client.get("/health").json() == {
            "status": "ok",
            "database": "readable",
            "snapshots": {slug: "fresh" for slug in CORE_PRODUCTS},
            "catalog_snapshots": {slug: "fresh" if slug in CORE_PRODUCTS else "unavailable" for slug in PRODUCTS},
            "updater_on_schedule": False,
        }


def test_new_products_with_reviewed_dates_leave_existing_monitoring_intact(tmp_path):
    now = datetime.fromisoformat("2026-12-29T08:00:00Z")
    db = tmp_path / "expanded.sqlite"
    seed_all(db, now)
    products = fixture("expanded-releases.json")["products"]
    with TestClient(create_app(db, clock=lambda: now)) as client:
        home = client.get("/catalog")
        tracked = ("ubuntu", "python", "postgresql")
        for slug, metadata in products.items():
            assert f'<option value="{slug}">' in home.text
            assert f'<select id="{slug}" name="{slug}">' not in home.text
            assert refresh(db, slug, lambda: now, metadata["feed"])
            for cycle, ends_on in metadata["official_security_end"].items():
                response = client.get("/upgrade-plan", params={slug: cycle, "lang": "en"})
                assert response.status_code == 200
                if ends_on:
                    assert f'datetime="{ends_on}"' in response.text
                else:
                    assert 'data-action="review"' in response.text
                    assert "no confirmed support end date" in response.text
                assert f'id="plan-{slug}"' in response.text
        for route in ("/compare", "/upgrade-plan"):
            debian = client.get(route, params={"debian": "12", "lang": "en"})
            assert 'datetime="2026-07-11"' in debian.text
            assert 'datetime="2028-06-30"' in debian.text
            assert "Debian LTS" in debian.text and "Ubuntu Pro" not in debian.text
        ruby = client.get("/compare", params={"ruby": "1.9.3", "lang": "en"})
        assert ruby.status_code == 200 and 'data-support-status="unknown"' in ruby.text
        assert client.get("/health").json()["snapshots"] == dict.fromkeys(tracked, "fresh")


def test_catalog_and_results_see_new_cycles_without_web_restart(tmp_path):
    db = tmp_path / "live-catalog.sqlite"
    now = datetime.fromisoformat("2026-12-31T05:00:00Z")
    seed_all(db, now)
    compare_url = "/compare?python=98.1"
    planner_url = "/upgrade-plan?python=98.1"
    with TestClient(create_app(db, clock=lambda: now)) as client:
        assert '<option value="98.1"' not in client.get("/catalog").text
        assert client.get(compare_url).status_code == client.get(planner_url).status_code == 400

        record_refresh(db, "python", now, now, {"98.1": {}, "3.13": {}})

        assert '<option value="98.1"' in client.get("/catalog").text
        assert client.get(compare_url).status_code == client.get(planner_url).status_code == 200


def test_language_switch_carries_versions_through_comparison_and_planner(tmp_path):
    now = datetime.fromisoformat("2027-06-01T02:00:00Z")
    db = tmp_path / "languages.sqlite"
    seed_all(db, now)
    with TestClient(create_app(db, clock=lambda: now)) as client:
        english = client.get("/compare", params={"ubuntu": "22.04", "lang": "en"})
        assert english.status_code == 200
        assert 'lang="en"' in english.text
        assert "Comparison results" in english.text
        assert "1 June 2027" in english.text
        assert '/upgrade-plan?ubuntu=22.04&amp;lang=en' in english.text
        assert '/compare?ubuntu=22.04" lang="th"' in english.text
        assert "Stack upgrade planner" in client.get("/upgrade-plan?ubuntu=22.04&lang=en").text
        assert "ผลการเปรียบเทียบ" in client.get("/compare?ubuntu=22.04").text
        assert "Choose a PHP version" in client.get("/compare?php=unknown&lang=en").text
        assert 'value="8.5" selected' in client.get("/?lang=en&php=8.5").text


def test_home_catalog_comparison_and_planner_have_separate_views(tmp_path):
    db = tmp_path / "separate-views.sqlite3"
    now = datetime.fromisoformat("2027-06-01T02:00:00Z")
    seed_all(db, now)
    with TestClient(create_app(db, clock=lambda: now)) as client:
        home = client.get("/?lang=en")
        assert 'class="support-preview deadline-panel"' in home.text
        assert home.text.count('class="deadline-today"') == len(CORE_PRODUCTS)
        assert home.text.count('class="deadline-range"') == 2
        assert home.text.count('class="deadline-solid"') == 3
        assert 'datetime="2027-06-01"' in home.text
        for vendor in VENDORS.values():
            ends_on = vendor["official"]["standard"]["ends_on"]
            assert f'datetime="{ends_on}"' in home.text
        assert 'class="preview-bar extended"' not in home.text
        assert '<form id="stack"' not in home.text and '/catalog?lang=en' in home.text
        legacy = client.get("/?php=8.5&lang=en", follow_redirects=False)
        assert legacy.status_code == 307
        assert legacy.headers["location"].endswith("/catalog?php=8.5&lang=en")
        assert '<form id="stack"' in client.get(legacy.headers["location"]).text
        for path in ("/compare", "/upgrade-plan"):
            view = client.get(path, params={"php": "8.5", "lang": "en"})
            assert view.status_code == 200
            assert '/catalog?selection=custom&amp;php=8.5&amp;lang=en' in view.text
            assert '<form id="stack"' not in view.text and 'class="support-preview deadline-panel"' not in view.text


def test_picker_renders_only_selected_rows_with_200_products(tmp_path, monkeypatch):
    original = PRODUCTS["php"]
    sample_count = 200 - len(PRODUCTS)
    for i in range(sample_count):
        monkeypatch.setitem(PRODUCTS, f"sample-{i}", replace(original, name=f"Sample {i}"))

    last = f"sample-{sample_count - 1}"
    with TestClient(create_app(tmp_path / "large-catalog.sqlite")) as client:
        home = client.get("/catalog")
        assert home.text.count('class="picker-row" data-product=') == 3
        assert f'<option value="{last}">Sample {sample_count - 1}</option>' in home.text
        native = client.get("/catalog", params={"selection": "custom", "add": last, "lang": "en"})
        assert native.text.count('class="picker-row" data-product=') == 1
        assert f'<select id="{last}" name="{last}">' in native.text
        assert 'value="8.4" selected' in native.text
        removed = client.get("/catalog", params={"selection": "custom", "remove": last, last: "8.4"})
        assert 'class="picker-row" data-product=' not in removed.text


@pytest.mark.parametrize("case", STATUS_CASES, ids=lambda case: case["id"])
def test_lifecycle_fixtures_through_updater_and_comparison(case, tmp_path, monkeypatch):
    vendor = VENDORS[case["release"]]
    slug = vendor["product"]
    feed = vendor["feed_release"].copy()
    cycle = feed["name"]
    product = PRODUCTS[slug]
    official = product.releases[cycle]
    override = case.get("override", {})
    if "feed_eol_from" in override:
        feed["eolFrom"] = override["feed_eol_from"]
    if "official_standard" in override:
        official = replace(official, standard=override["official_standard"])
        monkeypatch.setitem(PRODUCTS, slug, replace(product, releases={cycle: official}))

    db = tmp_path / "mvp.sqlite"
    as_of = date.fromisoformat(case["as_of"])
    now = datetime.fromisoformat(f"{as_of}T08:00:00+07:00")
    expected = case["expected"]
    assessment = assess(official.standard, as_of)
    assert (assessment.status, assessment.ends_on, assessment.days_to_cutoff) == (
        expected["status"], expected["ends_on"], expected["days_to_cutoff"],
    )
    with TestClient(create_app(db, clock=lambda: now)) as client:
        assert refresh(db, slug, lambda: now, [feed])
        saved = read_snapshots(db)[slug].releases[cycle]
        assert saved["eolFrom"] == feed.get("eolFrom")
        result = client.get("/compare", params={slug: cycle})
        assert result.status_code == 200
        assert f'data-support-status="{expected["status"]}"' in result.text
        if expected["ends_on"]:
            assert f'datetime="{expected["ends_on"]}"' in result.text
        else:
            assert "ยังไม่มีวันที่ที่ยืนยันได้" in result.text
        if expected["days_to_cutoff"] == 0:
            assert "วันสุดท้าย" in result.text
        if "extended" in expected:
            assert f'datetime="{expected["extended"]["ends_on"]}"' in result.text
            assert "การเปิดใช้ Ubuntu Pro" in result.text


@pytest.mark.parametrize("case", REFRESH_CASES, ids=lambda case: case["id"])
def test_refresh_fixtures_through_updater_and_comparison(case, tmp_path):
    vendor = VENDORS[case["release"]]
    slug = vendor["product"]
    feed = vendor["feed_release"]
    db = tmp_path / "mvp.sqlite"
    now = datetime.fromisoformat(case["now"])
    expected = case["expected"]
    success = case["refresh"] == "success"

    with TestClient(create_app(db, clock=lambda: now)) as client:
        if case["previous_last_success_at"]:
            stamp = datetime.fromisoformat(case["previous_last_success_at"])
            assert refresh(db, slug, lambda: stamp, [feed])
        old = read_snapshots(db).get(slug)
        after = feed | case.get("feed_override", {})
        if success:
            after["eolFrom"] = None  # Detect replacement independently of the curated cutoff.
        assert refresh(db, slug, lambda: now, [after], mode=case["refresh"]) is success
        snapshot = read_snapshots(db)[slug]
        if expected["snapshot"] == "previous":
            assert snapshot.releases == old.releases
        elif expected["snapshot"] == "new":
            assert snapshot.releases != old.releases
            assert snapshot.releases[feed["name"]]["eolFrom"] is None
        else:
            assert not snapshot.releases
        timestamp = expected["last_success_at"]
        assert snapshot.last_success_at == (datetime.fromisoformat(timestamp) if timestamp else None)

        result = client.get("/compare", params={slug: feed["name"]})
        assert result.status_code == 200
        assert f'data-support-status="{expected["support_status"]}"' in result.text
        assert f'data-freshness="{expected["freshness"]}"' in result.text
        for flag, content in {
            "show_snapshot": 'datetime="' + vendor["official"]["standard"]["ends_on"] + '"',
            "show_last_success": "อัปเดตสำเร็จล่าสุด",
            "show_waiting_for_data": 'data-notice="waiting"',
            "show_refresh_failed": 'data-notice="refresh-failed"',
            "show_stale": 'data-notice="stale"',
        }.items():
            assert (content in result.text) == (flag in expected["display"])
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json()["snapshots"][slug] == expected["freshness"]


def test_empty_start_unreviewed_versions_and_invalid_input(tmp_path):
    db = tmp_path / "mvp.sqlite"
    now = datetime.fromisoformat("2027-06-01T01:00:00Z")
    with TestClient(create_app(db, clock=lambda: now)) as client:
        result = client.get("/compare?ubuntu=22.04&python=3.11&postgresql=15")
        assert result.status_code == 200
        assert result.text.count('data-notice="waiting"') == 3
        assert "อัปเดตสำเร็จล่าสุด" not in result.text
        assert client.get("/compare").status_code == 400
        assert client.get("/compare?python=99.99").status_code == 400
        assert refresh(db, "python", lambda: now, [
            VENDORS["python-3.11"]["feed_release"],
            {"name": "99.1", "eolFrom": "2028-10-31"},
        ])
        assert 'value="99.1"' in client.get("/catalog").text
        result = client.get("/compare?python=99.1")
        assert result.status_code == 200
        assert 'data-support-status="unknown"' in result.text
        assert "2028-10-31" not in result.text


@pytest.mark.parametrize("rows", [
    [],
    [{"name": "3.11"}, {"name": "3.11"}],
    [{"name": "3.12"}],
    [{"name": "3.11", "eoasFrom": True}],
    [{"name": "3.11", "eolFrom": "20271031"}],
])
def test_invalid_api_rows_dont_replace_snapshot(tmp_path, rows):
    db = tmp_path / "mvp.sqlite"
    original = datetime.fromisoformat("2026-12-26T08:00:00+07:00")
    seed_all(db, original)
    assert not refresh(db, "python", lambda: original + timedelta(days=1), rows)
    assert read_snapshots(db)["python"].last_success_at == original


def test_database_failure_returns_unavailable(tmp_path):
    db = tmp_path / "mvp.sqlite"
    with TestClient(create_app(db)) as client:
        db.unlink()
        assert client.get("/health").status_code == 503
        home = client.get("/?lang=en")
        assert home.status_code == 200 and "End date unconfirmed" in home.text
        assert 'class="deadline-solid"' not in home.text
        page = client.get("/catalog")
        assert page.status_code == 503
        assert "เปิดข้อมูลไม่ได้" in page.text


def test_older_refresh_cannot_overwrite_new_snapshot(tmp_path):
    db = tmp_path / "mvp.sqlite"
    initialize(db)
    newer = datetime(2026, 12, 26, tzinfo=UTC)
    releases = {"15": {"eolFrom": "2027-11-11"}}
    record_refresh(db, "postgresql", newer, newer, releases)
    record_refresh(db, "postgresql", newer - timedelta(seconds=5), newer, None)
    saved = read_snapshots(db)["postgresql"]
    assert not saved.refresh_failed
    assert saved.releases == releases


def test_comparison_uses_bangkok_date_at_midnight(tmp_path):
    db = tmp_path / "mvp.sqlite"
    now = datetime.fromisoformat("2027-11-11T17:00:00Z")
    seed_all(db, now)
    with TestClient(create_app(db, clock=lambda: now)) as client:
        result = client.get("/compare?postgresql=15")
        assert 'data-support-status="expired"' in result.text
