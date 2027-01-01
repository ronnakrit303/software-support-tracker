"""Probe the staging site outside its EC2 host and publish independent health signals."""

import json
import os
import re
import socket
import ssl
from http.client import HTTPException, HTTPResponse
from pathlib import Path

PRODUCTS = {"ubuntu", "python", "postgresql"}
SNAPSHOT_STATES = {"fresh", "stale", "unavailable"}
MAX_RESPONSE = 65536


def fetch(address, hostname, context, path):
    request = f"GET {path} HTTP/1.1\r\nHost: {hostname}\r\nConnection: close\r\n\r\n"
    with (
        socket.create_connection((address, 443), timeout=3) as connection,
        context.wrap_socket(connection, server_hostname=hostname) as tls,
    ):
        tls.sendall(request.encode("ascii"))
        with HTTPResponse(tls) as response:
            response.begin()
            if response.status != 200:
                raise ValueError(f"{path} returned HTTP {response.status}")
            body = response.read(MAX_RESPONSE + 1)
            if len(body) > MAX_RESPONSE:
                raise ValueError(f"{path} response exceeds size limit")
            return body


def evaluate(get, *, track_updater=False):
    path = "/"
    try:
        get(path)
        path = "/catalog"
        if b'id="stack"' not in get(path):
            raise ValueError("Catalog did not contain the comparison form")
        path = "/health"
        health = json.loads(get(path))
        if not isinstance(health, dict) or health.get("database") != "readable" or health.get("status") != "ok":
            raise ValueError("Health response did not confirm a readable database")
        snapshots = health.get("snapshots")
        if (not isinstance(snapshots, dict) or set(snapshots) != PRODUCTS
                or any(not isinstance(state, str) or state not in SNAPSHOT_STATES for state in snapshots.values())):
            raise ValueError("Health response had an unexpected snapshot schema")
    except (OSError, HTTPException, ValueError) as error:
        return {"WebAvailable": 0, "ProbeCompleted": 1}, {
            "path": path, "reason": type(error).__name__, "detail": str(error),
        }

    signals = {"WebAvailable": 1, "ProbeCompleted": 1}
    detail = {"snapshots": snapshots}
    if track_updater:
        # Older web releases report core snapshots only and have no updater signal.
        on_schedule = health.get("updater_on_schedule")
        if isinstance(on_schedule, bool):
            signals["UpdaterOnSchedule"] = int(on_schedule)
        if "catalog_snapshots" in health:
            catalog = health["catalog_snapshots"]
            if (not isinstance(catalog, dict)
                    or not all(catalog.get(slug) == state for slug, state in snapshots.items())
                    or not all(
                        re.fullmatch(r"[a-z0-9-]{1,32}", slug)
                        and isinstance(state, str) and state in SNAPSHOT_STATES
                        for slug, state in catalog.items()
                    )):
                return signals, {**detail, "path": "/health", "reason": "catalog-snapshot-schema"}
            snapshots = catalog
            detail = {"snapshots": snapshots}
    signals["SnapshotsFresh"] = int(all(state == "fresh" for state in snapshots.values()))
    return signals, detail


def handler(_event, _context):
    import boto3
    from botocore.config import Config

    context = ssl.create_default_context(cafile=str(Path(__file__).with_name("staging-ca.pem")))
    address = os.environ["TARGET_ADDRESS"]
    hostname = os.environ["TARGET_HOSTNAME"]
    signals, detail = evaluate(lambda path: fetch(address, hostname, context, path))
    metrics = boto3.client("cloudwatch", config=Config(connect_timeout=1, read_timeout=2, retries={"total_max_attempts": 1}))
    metrics.put_metric_data(
        Namespace=os.environ["METRIC_NAMESPACE"],
        MetricData=[
            {"MetricName": metric, "Value": value, "Unit": "Count",
             "Dimensions": [{"Name": "Environment", "Value": "staging"}]}
            for metric, value in signals.items()
        ],
    )
    result = {"metrics": signals, **detail}
    print(json.dumps(result), flush=True)
    return result
