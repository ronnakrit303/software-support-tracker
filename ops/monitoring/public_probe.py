"""Check the public site over trusted HTTPS and publish the scheduled probe result."""

import json
import ssl
from datetime import UTC, datetime
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from ops.monitoring.probe import evaluate, fetch

HOSTNAME = "software-support-tracker.duckdns.org"
NAMESPACE = "SoftwareSupportTracker/PublicMonitoring"


def scheduled_slot(event, now):
    value = event.get("scheduled_at")
    if not isinstance(value, str):
        raise TypeError("Scheduled time must be a string")
    scheduled = datetime.fromisoformat(value)
    if scheduled.utcoffset() is None:
        raise ValueError("Scheduled time must have an offset")
    scheduled = scheduled.astimezone(UTC)
    if scheduled.minute % 5 or scheduled.second or scheduled.microsecond:
        raise ValueError("Scheduled time must align with a five-minute slot")
    if not 0 <= (now - scheduled).total_seconds() <= 75:
        raise ValueError("Scheduled time is outside the accepted window")
    return scheduled


def run_probe(event, now, get, cloudwatch):
    slot = scheduled_slot(event, now)
    signals, detail = evaluate(get, track_updater=True)
    cloudwatch.put_metric_data(
        Namespace=NAMESPACE,
        MetricData=[
            {"MetricName": name, "Value": value, "Unit": "Count", "Timestamp": slot,
             "Dimensions": [{"Name": "Environment", "Value": "public"}]}
            for name, value in signals.items()
        ],
    )
    # Logs omit response bodies and raw network errors.
    result = {key: detail[key] for key in ("snapshots", "path", "reason") if key in detail}
    return {"scheduled_at": slot.isoformat(), "metrics": signals, **result}


def handler(event, _context):
    import boto3
    from botocore.config import Config

    context = ssl.create_default_context()
    cloudwatch = boto3.client(
        "cloudwatch", config=Config(connect_timeout=1, read_timeout=2, retries={"total_max_attempts": 1})
    )
    result = run_probe(event, datetime.now(UTC), lambda path: fetch(HOSTNAME, HOSTNAME, context, path), cloudwatch)
    print(json.dumps(result), flush=True)
    return result


if __name__ == "__main__":
    # Keep the archive reproducible and outside Git.
    root = Path(__file__).resolve().parents[2]
    archive = root / "data/public-monitoring/probe.zip"
    archive.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as package:
        for name in ("ops/monitoring/probe.py", "ops/monitoring/public_probe.py"):
            package.writestr(ZipInfo(name), (root / name).read_bytes(), compress_type=ZIP_DEFLATED)
    print(archive)
