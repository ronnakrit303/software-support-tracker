import json
import sqlite3
from contextlib import closing
from datetime import UTC, datetime, timedelta

import httpx
import pytest
from fastapi.testclient import TestClient

from ops.monitoring.probe import evaluate
from support_tracker import updater
from support_tracker.catalog import PRODUCTS
from support_tracker.storage import (
    initialize,
    read_snapshots,
    record_refresh,
    start_updater_run,
)
from support_tracker.web import create_app

NOW = datetime(2026, 12, 31, tzinfo=UTC)


def test_updater_history_and_independent_public_signals(tmp_path, monkeypatch, capsys):
    db = tmp_path / "lifecycle.sqlite"
    monkeypatch.setenv("SUPPORT_TRACKER_DB", str(db))
    now = NOW
    unavailable = set()
    client_class = httpx.Client

    def upstream(request):
        slug = request.url.path.rstrip("/").split("/")[-1]
        if slug in unavailable:
            raise httpx.ReadTimeout("upstream timed out", request=request)
        return httpx.Response(200, json={
            "schema_version": "1.0",
            "result": {"name": slug, "releases": [{"name": PRODUCTS[slug].default_cycle}]},
        })

    def fake_client(**kwargs):
        return client_class(transport=httpx.MockTransport(upstream), **kwargs)

    monkeypatch.setattr(httpx, "Client", fake_client)
    monkeypatch.setattr(updater, "utc_now", lambda: now)

    with TestClient(create_app(db, clock=lambda: now)) as web:
        def signals():
            return evaluate(lambda path: web.get(path).content, track_updater=True)[0]

        assert signals() == {
            "WebAvailable": 1, "ProbeCompleted": 1, "SnapshotsFresh": 0, "UpdaterOnSchedule": 0,
        }
        assert updater.main([]) == 0
        assert signals()["SnapshotsFresh"] == 1
        assert signals()["UpdaterOnSchedule"] == 1
        previous = read_snapshots(db)["nodejs"]

        # The process finishes even if one fetch fails. Only the stale data alarm should fire.
        now += timedelta(hours=48)
        unavailable.add("nodejs")
        assert updater.main([]) == 1
        assert signals()["SnapshotsFresh"] == 0
        assert signals()["UpdaterOnSchedule"] == 1
        assert web.get("/health").json()["catalog_snapshots"]["nodejs"] == "stale"
        retained = read_snapshots(db)["nodejs"]
        assert retained.last_success_at == previous.last_success_at and retained.releases == previous.releases

        now += timedelta(hours=26)
        start_updater_run(db, now)
        assert signals()["UpdaterOnSchedule"] == 0
        assert signals()["WebAvailable"] == 1

        unavailable.clear()
        assert updater.main([]) == 0
        assert signals()["UpdaterOnSchedule"] == 1
        assert signals()["SnapshotsFresh"] == 1

    assert updater.main(["--history"]) == 0
    recovered, interrupted, failed, initial = json.loads(capsys.readouterr().out)
    assert recovered["products"] == initial["products"] == dict.fromkeys(PRODUCTS, True)
    assert interrupted["finished_at"] is None and interrupted["products"] is None
    assert failed["finished_at"] is not None and failed["products"] == {p: p != "nodejs" for p in PRODUCTS}


def test_history_migrates_without_rewriting_existing_snapshots(tmp_path, monkeypatch, capsys):
    db = tmp_path / "legacy.sqlite"
    monkeypatch.setenv("SUPPORT_TRACKER_DB", str(db))
    initialize(db)
    record_refresh(db, "python", NOW, NOW, {"3.13": {}})
    with closing(sqlite3.connect(db)) as connection, connection:
        connection.execute("DROP TABLE updater_runs")
    before = db.read_bytes()

    assert updater.main(["--history"]) == 0
    assert json.loads(capsys.readouterr().out) == []
    assert db.read_bytes() == before

    with TestClient(create_app(db, clock=lambda: NOW)) as client:
        health = client.get("/health").json()
        assert health["updater_on_schedule"] is False
        assert health["snapshots"]["python"] == "fresh"
    assert read_snapshots(db)["python"].last_success_at == NOW


@pytest.mark.parametrize("include_catalog", [False, True])
def test_public_probe_accepts_old_releases_and_reports_catalog_schema_errors(include_catalog):
    health = {
        "status": "ok", "database": "readable",
        "snapshots": dict.fromkeys(("ubuntu", "python", "postgresql"), "fresh"),
    }
    if include_catalog:
        health["catalog_snapshots"] = {**health["snapshots"], "nodejs": "invalid"}

    def get(path):
        return json.dumps(health).encode() if path == "/health" else b'<form id="stack">'

    signals, detail = evaluate(get, track_updater=True)
    assert signals["WebAvailable"] == signals["ProbeCompleted"] == 1
    assert "UpdaterOnSchedule" not in signals
    if include_catalog:
        assert "SnapshotsFresh" not in signals and detail["reason"] == "catalog-snapshot-schema"
    else:
        assert signals["SnapshotsFresh"] == 1
