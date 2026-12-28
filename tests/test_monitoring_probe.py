import json
import ssl

import pytest

from ops.monitoring.probe import evaluate


@pytest.mark.parametrize("python_state", ["fresh", "stale", "unavailable"])
def test_snapshot_health_does_not_change_web_availability(python_state):
    def get(path):
        if path == "/":
            return b'<form id="stack">'
        return json.dumps({
            "status": "ok", "database": "readable",
            "snapshots": {"ubuntu": "fresh", "python": python_state, "postgresql": "fresh"},
        }).encode()

    signals, detail = evaluate(get)
    assert signals == {"WebAvailable": 1, "SnapshotsFresh": int(python_state == "fresh"), "ProbeCompleted": 1}
    assert detail["snapshots"]["python"] == python_state


@pytest.mark.parametrize("error", [TimeoutError(), ssl.SSLCertVerificationError(), ValueError("/health returned HTTP 503")])
def test_failed_http_or_tls_does_not_emit_snapshot_metric(error):
    def get(path):
        if path == "/":
            return b'<form id="stack">'
        raise error

    signals, detail = evaluate(get)
    assert signals == {"WebAvailable": 0, "ProbeCompleted": 1}
    assert detail["reason"] == type(error).__name__


def test_malformed_health_payload_does_not_emit_snapshot_metric():
    signals, _ = evaluate(lambda path: b'<form id="stack">' if path == "/" else b'{"snapshots": []}')
    assert signals == {"WebAvailable": 0, "ProbeCompleted": 1}
