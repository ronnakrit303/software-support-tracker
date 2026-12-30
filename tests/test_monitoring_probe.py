import json
import ssl

import pytest
from fastapi.testclient import TestClient

from ops.monitoring.probe import evaluate
from support_tracker.web import create_app


def test_probe_checks_the_redesigned_home_and_catalog(tmp_path, monkeypatch):
    monkeypatch.delenv("SUPPORT_TRACKER_USAGE_HOST", raising=False)
    requested = []
    with TestClient(create_app(tmp_path / "lifecycle.sqlite3")) as client:
        home = client.get("/")
        catalog = client.get("/catalog")
        assert b'id="stack"' not in home.content
        assert b'id="stack"' in catalog.content

        def get(path):
            requested.append(path)
            response = client.get(path)
            assert response.status_code == 200
            return response.content

        signals, _ = evaluate(get)

    assert signals == {"WebAvailable": 1, "SnapshotsFresh": 0, "ProbeCompleted": 1}
    assert requested == ["/", "/catalog", "/health"]


@pytest.mark.parametrize("python_state", ["fresh", "stale", "unavailable"])
def test_snapshot_health_does_not_change_web_availability(python_state):
    def get(path):
        if path == "/":
            return b'<h1 id="home-title">Software Support Tracker</h1>'
        if path == "/catalog":
            return b'<form id="stack">'
        return json.dumps({
            "status": "ok", "database": "readable",
            "snapshots": {"ubuntu": "fresh", "python": python_state, "postgresql": "fresh"},
        }).encode()

    signals, detail = evaluate(get)
    assert signals == {"WebAvailable": 1, "SnapshotsFresh": int(python_state == "fresh"), "ProbeCompleted": 1}
    assert detail["snapshots"]["python"] == python_state


@pytest.mark.parametrize(("failed_path", "error"), [
    ("/", TimeoutError()),
    ("/", ssl.SSLCertVerificationError()),
    ("/catalog", ValueError("/catalog returned HTTP 404")),
    ("/health", ValueError("/health returned HTTP 503")),
])
def test_failed_http_or_tls_does_not_emit_snapshot_metric(failed_path, error):
    def get(path):
        if path == failed_path:
            raise error
        return b'<form id="stack">' if path == "/catalog" else b"<h1>Home</h1>"

    signals, detail = evaluate(get)
    assert signals == {"WebAvailable": 0, "ProbeCompleted": 1}
    assert detail["path"] == failed_path
    assert detail["reason"] == type(error).__name__


def test_malformed_health_payload_does_not_emit_snapshot_metric():
    signals, detail = evaluate(lambda path: b'<form id="stack">' if path == "/catalog" else b'{"snapshots": []}')
    assert signals == {"WebAvailable": 0, "ProbeCompleted": 1}
    assert detail["path"] == "/health"


def test_catalog_without_form_is_a_web_failure():
    requested = []

    def get(path):
        requested.append(path)
        return b"<h1>Page without the comparison form</h1>"

    signals, detail = evaluate(get)
    assert signals == {"WebAvailable": 0, "ProbeCompleted": 1}
    assert detail["path"] == "/catalog"
    assert requested == ["/", "/catalog"]
