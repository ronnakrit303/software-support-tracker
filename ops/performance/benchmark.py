"""Measure the three FastAPI pages over loopback against a shared SQLite fixture."""

import argparse
import hashlib
import json
import math
import os
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from urllib.parse import urlencode

import psutil

from support_tracker.catalog import PRODUCTS
from support_tracker.storage import initialize, record_refresh

STAMP = "2026-12-31T05:00:00+00:00"
RATE = 200
REQUESTS = 1000
WORKERS = 8
DEFAULTS = {slug: product.default_cycle for slug, product in PRODUCTS.items()}
CORE = {slug: DEFAULTS[slug] for slug in ("ubuntu", "python", "postgresql")}
ROUTES = ("catalog", "compare", "upgrade-plan")
SERVER = """
import cProfile
import os
import sys
from datetime import datetime
from pathlib import Path

import uvicorn

from support_tracker.web import create_app

port, db, stamp, profile_output = sys.argv[1:]
app = create_app(Path(db), lambda: datetime.fromisoformat(stamp))
if profile_output:
    def profiled(call, path):
        def endpoint(request):
            profile = cProfile.Profile()
            result = profile.runcall(call, request)
            profile.dump_stats(Path(profile_output) / (path.strip("/") + ".prof"))
            return result
        return endpoint

    for route in app.routes:
        if route.path in {"/catalog", "/compare", "/upgrade-plan"}:
            route.dependant.call = profiled(route.dependant.call, route.path)

print(os.getpid(), flush=True)
uvicorn.run(app, host="127.0.0.1", port=int(port), access_log=False)
"""


def seed(database):
    if database.exists():
        return
    initialize(database)
    stamp = datetime.fromisoformat(STAMP).astimezone(UTC)
    for slug, product in PRODUCTS.items():
        cycles = dict.fromkeys(product.releases)
        cycles[product.default_cycle] = None
        for index in range(1, 27):
            if len(cycles) >= 26:
                break
            cycles[f"0.{index}"] = None
        releases = {cycle: {"eoasFrom": None, "eolFrom": "2027-12-31", "eoesFrom": None} for cycle in cycles}
        record_refresh(database, slug, stamp, stamp, releases)


def variants(route):
    if route == "catalog":
        return ["/catalog", "/catalog?" + urlencode({"selection": "custom", **DEFAULTS, "lang": "en"})]
    return [f"/{route}?" + urlencode(CORE), f"/{route}?" + urlencode({**DEFAULTS, "lang": "en"})]


def get(port, path):
    connection = HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


def request(port, path, starts_at):
    try:
        status, _ = get(port, path)
    except (OSError, HTTPException):
        status = None
    return (time.perf_counter() - starts_at) * 1000, status == 200


def cpu_seconds(process):
    times = process.cpu_times()
    return times.user + times.system


def measure(port, route, process):
    paths = variants(route)
    hashes = []
    for path in paths:
        status, body = get(port, path)
        if status != 200:
            raise RuntimeError(f"Warm-up at {path} returned {status}")
        hashes.append(hashlib.sha256(body).hexdigest())
    with ThreadPoolExecutor(max_workers=WORKERS) as workers:
        warm = [workers.submit(request, port, paths[i % 2], time.perf_counter()) for i in range(80)]
        if not all(sample.result()[1] for sample in warm):
            raise RuntimeError("Warm-up requests failed")
        futures = []
        peak_rss = process.memory_info().rss
        initial_cpu = cpu_seconds(process)
        started = time.perf_counter()
        for index in range(REQUESTS):
            slot = started + index / RATE
            delay = slot - time.perf_counter()
            if delay > 0:
                time.sleep(delay)
            futures.append(workers.submit(request, port, paths[index % 2], slot))
            if index % 12 == 0:
                peak_rss = max(peak_rss, process.memory_info().rss)
        results = [future.result() for future in futures]
        elapsed = time.perf_counter() - started
        cpu = cpu_seconds(process) - initial_cpu
        peak_rss = max(peak_rss, process.memory_info().rss)
    latencies = sorted(latency for latency, ok in results if ok)
    return {
        "p95_ms": latencies[math.ceil(0.95 * len(latencies)) - 1] if latencies else None,
        "errors": REQUESTS - len(latencies),
        "requests": REQUESTS,
        "cpu_pct_one_core": 100 * cpu / elapsed,
        "peak_rss_mib": peak_rss / 1024**2,
        "body_sha256": hashes,
    }


def run(checkout, database, route, profile):
    port = 18177
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", port))
    env = os.environ.copy()
    env.pop("SUPPORT_TRACKER_USAGE_HOST", None)
    args = [sys.executable, "-c", SERVER, str(port), str(database), STAMP, str(profile or "")]
    with subprocess.Popen(args, cwd=checkout, env=env, stdout=subprocess.PIPE, text=True) as server:
        process = None
        try:
            process = psutil.Process(int(server.stdout.readline()))
            for _ in range(100):
                try:
                    if get(port, "/health")[0] == 200:
                        break
                except OSError:
                    time.sleep(0.05)
            else:
                raise RuntimeError("HTTP server did not become ready")
            if profile:
                path = variants(route)[-1]
                if get(port, path)[0] != 200 or get(port, path)[0] != 200:
                    raise RuntimeError("Profiling request failed")
                return None
            return measure(port, route, process)
        finally:
            if process is not None and process.is_running():
                process.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, required=True)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--profile", action="store_true")
    args = parser.parse_args()
    database = args.db.resolve()
    seed(database)
    if args.profile:
        args.out.mkdir(parents=True, exist_ok=True)
    results = {}
    for route in ROUTES:
        result = run(args.checkout.resolve(), database, route, args.out.resolve() if args.profile else None)
        if result:
            results[route] = result
            print(route, json.dumps(result), flush=True)
    if not args.profile:
        args.out.write_text(json.dumps({
            "fixture_sha256": hashlib.sha256(database.read_bytes()).hexdigest(),
            "rate": RATE,
            "routes": results,
        }, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
