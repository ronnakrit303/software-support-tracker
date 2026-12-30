import json
from datetime import UTC, datetime, timedelta
from unittest.mock import Mock

import pytest

from ops.monitoring.public_probe import NAMESPACE, run_probe, scheduled_slot

SLOT = datetime(2026, 12, 28, 16, 0, tzinfo=UTC)
EVENT = {"scheduled_at": SLOT.isoformat()}


def test_probe_publishes_stale_snapshot_and_heartbeat_in_one_batch():
    snapshots = {"ubuntu": "fresh", "python": "stale", "postgresql": "fresh"}
    get = Mock(side_effect=[b"<h1>Home</h1>", b'<form id="stack">', json.dumps({
        "status": "ok", "database": "readable", "snapshots": snapshots,
    }).encode()])
    cloudwatch = Mock()
    result = run_probe(EVENT, SLOT + timedelta(seconds=60), get, cloudwatch)

    assert [call.args[0] for call in get.call_args_list] == ["/", "/catalog", "/health"]
    assert result["snapshots"] == snapshots
    assert result["metrics"] == {"WebAvailable": 1, "SnapshotsFresh": 0, "ProbeCompleted": 1}
    cloudwatch.put_metric_data.assert_called_once()
    batch = cloudwatch.put_metric_data.call_args.kwargs
    assert batch["Namespace"] == NAMESPACE
    assert {point["MetricName"]: point["Value"] for point in batch["MetricData"]} == result["metrics"]
    for point in batch["MetricData"]:
        assert point["Timestamp"] == SLOT
        assert point["Dimensions"] == [{"Name": "Environment", "Value": "public"}]


def test_probe_sends_heartbeat_without_snapshot_result_when_https_fails():
    get = Mock(side_effect=TimeoutError("private error detail"))
    cloudwatch = Mock()
    result = run_probe(EVENT, SLOT, get, cloudwatch)
    assert result["metrics"] == {"WebAvailable": 0, "ProbeCompleted": 1}
    assert result["path"] == "/"
    assert result["reason"] == "TimeoutError"
    assert "detail" not in result


def test_publish_failure_propagates():
    cloudwatch = Mock()
    cloudwatch.put_metric_data.side_effect = OSError
    with pytest.raises(OSError):
        run_probe(EVENT, SLOT, Mock(return_value=b""), cloudwatch)
    cloudwatch.put_metric_data.assert_called_once()


@pytest.mark.parametrize(
    ("event", "now"),
    [({}, SLOT), ({"scheduled_at": "2026-12-28T16:00:00"}, SLOT),
     (EVENT, SLOT + timedelta(seconds=76)), (EVENT, SLOT - timedelta(seconds=1)),
     ({"scheduled_at": "2026-12-28T15:59:00Z"}, SLOT)],
)
def test_invalid_or_delayed_schedule_does_not_call_site_or_cloudwatch(event, now):
    get = Mock()
    cloudwatch = Mock()
    with pytest.raises((TypeError, ValueError)):
        run_probe(event, now, get, cloudwatch)
    get.assert_not_called()
    cloudwatch.put_metric_data.assert_not_called()


def test_scheduler_utc_timestamp():
    assert scheduled_slot({"scheduled_at": "2026-12-28T16:00:00Z"}, SLOT) == SLOT
