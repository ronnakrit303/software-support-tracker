"""Run a passive baseline against a disposable Software Support Tracker image."""

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ZAP_IMAGE = "ghcr.io/zaproxy/zaproxy@sha256:d0fa70b1d435b883ed66ab97f8b50a5406dc75e9fbaeef80a8884293c8f9437c"
TARGET = "http://127.0.0.1:8000"
VERSIONS = "ubuntu=22.04&python=3.11&postgresql=15"
ROUTES = ("/", "/health", f"/compare?{VERSIONS}", f"/upgrade-plan?{VERSIONS}",
          "/static/site.css", "/static/catalog.js", "/static/planner.css")

# Run inside the app container, using only its disposable SQLite file.
PREFLIGHT = """
import json
import sys
import time
from http.client import HTTPConnection, RemoteDisconnected
from support_tracker.storage import database_path, initialize, record_refresh, utc_now

def get(route):
    connection = HTTPConnection('127.0.0.1', 8000, timeout=3)
    try:
        connection.request('GET', route)
        response = connection.getresponse()
        if response.status != 200 or response.getheader('Location'):
            raise SystemExit(f'Expected HTTP 200 without redirect for {route}, got {response.status}')
        return response.getheader('X-Content-Type-Options'), response.read()
    finally:
        connection.close()

for attempt in range(30):
    try:
        get('/health')
        break
    except (ConnectionRefusedError, RemoteDisconnected):
        time.sleep(1)
else:
    raise SystemExit('Candidate did not become ready')

settings = json.load(sys.stdin)
db = database_path()
initialize(db)
now = utc_now()
for vendor in settings['fixtures'].values():
    row = vendor['feed_release']
    record_refresh(db, vendor['product'], now, now, {row['name']: row})
health = json.loads(get('/health')[1])
if health['database'] != 'readable' or set(health['snapshots'].values()) != {'fresh'}:
    raise SystemExit('Expected a fresh fixture snapshot for each product')
print(json.dumps({route: get(route)[0] for route in settings['routes']}))
"""


def docker(*args, **options):
    return subprocess.run(
        ["docker", *args], cwd=ROOT, text=True, encoding="utf-8",
        capture_output=True, check=True, timeout=40, **options,
    ).stdout.strip()


def passive_plan():
    return {
        "env": {
            "contexts": [{"name": "Docker candidate", "urls": [TARGET],
                          "includePaths": [f"{re.escape(TARGET)}/.*"]}],
            "parameters": {"failOnError": True, "failOnWarning": True, "progressToStdout": True},
        },
        "jobs": [
            {"type": "passiveScan-config", "parameters": {"scanOnlyInScope": True}},
            {"type": "requestor", "requests": [
                {"url": TARGET + route, "method": "GET", "responseCode": 200} for route in ROUTES
            ]},
            {"type": "passiveScan-wait"},
            {"type": "report", "parameters": {"template": "traditional-json", "reportDir": "/tmp",
                                              "reportFile": "zap-report"}, "sites": [TARGET]},
        ],
    }


def run_baseline(image):
    app_info, = json.loads(docker("image", "inspect", image))
    zap_id = docker("image", "inspect", "--format", "{{.Id}}", ZAP_IMAGE)
    output_root = ROOT / "data" / "zap-baseline"
    output_root.mkdir(parents=True, exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="scan-", dir=output_root))
    app = f"sst-zap-app-{output.name}"
    scanner = f"sst-zap-scanner-{output.name}"
    plan = output / "zap-plan.yaml"
    plan.write_text(json.dumps(passive_plan(), indent=2) + "\n", encoding="utf-8")
    fixture = ROOT / "tests" / "fixtures" / "lifecycle" / "vendor-releases.json"
    fixtures = json.loads(fixture.read_text(encoding="utf-8"))["releases"]

    print(f"Passive GET baseline at {TARGET} in Docker network none. Output: {output}", flush=True)
    try:
        container = docker("run", "--detach", "--pull=never", "--name", app, "--network", "none",
                           "--env", "SUPPORT_TRACKER_USAGE_HOST=", image)
        actual_image = docker("inspect", "--format", "{{.Image}}", container)
        if actual_image != image:
            raise ValueError("Running container Image ID differs from the requested Image ID")
        if docker("inspect", "--format", "{{.HostConfig.NetworkMode}}", container) != "none":
            raise ValueError("Candidate does not use Docker network none")
        snapshot = docker("exec", "-i", container, "python", "-c", PREFLIGHT,
                          input=json.dumps({"routes": ROUTES, "fixtures": fixtures}))
        docker("create", "--pull=never", "--name", scanner, "--network", f"container:{container}",
               zap_id, "zap.sh", "-cmd", "-config", "autoupdate.checkOnStart=false",
               "-autorun", "/tmp/sst-zap-plan.yaml")
        docker("cp", str(plan), f"{scanner}:/tmp/sst-zap-plan.yaml")
        completed = subprocess.run(
            ["docker", "start", "-a", scanner], cwd=ROOT, timeout=180,
            capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
        )
        (output / "zap.log").write_text(completed.stdout + completed.stderr, encoding="utf-8")
        if completed.returncode or docker("inspect", "--format", "{{.State.ExitCode}}", scanner) != "0":
            raise ValueError(f"ZAP baseline did not complete. See {output / 'zap.log'}")
        request_log_prefix = "Job requestor requesting URL "
        requested = [line.removeprefix(request_log_prefix) for line in completed.stdout.splitlines()
                     if line.startswith(request_log_prefix)]
        if requested != [TARGET + route for route in ROUTES]:
            raise ValueError("ZAP requests differ from the configured route list")
        report = output / "zap-report.json"
        docker("cp", f"{scanner}:/tmp/zap-report.json", str(report))
        results = json.loads(report.read_bytes())
        sites = results["site"]
        if any(site["@name"] != TARGET for site in sites):
            raise ValueError("ZAP reported a site outside the Docker target")
        evidence = {
            "image_id": actual_image,
            "image_revision_label": (app_info["Config"].get("Labels") or {}).get("org.opencontainers.image.revision"),
            "zap_image": ZAP_IMAGE,
            "zap_image_id": zap_id,
            "zap_version": results["@version"],
            "target": TARGET,
            "container_network": "none",
            "routes": ROUTES,
            "x_content_type_options": json.loads(snapshot),
            "plan_sha256": hashlib.sha256(plan.read_bytes()).hexdigest(),
            "report_sha256": hashlib.sha256(report.read_bytes()).hexdigest(),
            "completed_at_utc": datetime.now(UTC).isoformat(),
        }
        (output / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
        print(f"Image ID {actual_image}. Report and evidence: {output}")
    finally:
        subprocess.run(["docker", "rm", "--force", "--volumes", scanner, app], cwd=ROOT, check=False,
                       capture_output=True, timeout=30)


def main():
    parser = argparse.ArgumentParser(description="Run a Docker-only OWASP ZAP passive baseline.", allow_abbrev=False)
    parser.add_argument("--image", required=True, help="ID of a locally built candidate image")
    args = parser.parse_args()
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", args.image):
        parser.error("--image must be a local sha256 Image ID. The target URL is fixed inside Docker.")
    try:
        run_baseline(args.image)
    except subprocess.CalledProcessError as error:
        parser.exit(1, f"Docker command failed: {error.stderr}\n")
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"Passive baseline stopped: {error}\n")


if __name__ == "__main__":
    main()
