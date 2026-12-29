"""Check a fresh, disposable kind cluster using the repository's lifecycle fixtures."""

import argparse
import json
import subprocess
import time
from pathlib import Path

LAB = Path(__file__).resolve().parent
NAMESPACE = "sst-kind-lab"
SERVICE = f"/api/v1/namespaces/{NAMESPACE}/services/http:tracker:8000/proxy"
COMPARE = "/compare?ubuntu=22.04&python=3.11&postgresql=15"
PRODUCTS = ("ubuntu", "python", "postgresql")
DB_HASH = """
import hashlib
from support_tracker.storage import database_path
print(hashlib.sha256(database_path().read_bytes()).hexdigest())
"""
WRITE_FIXTURE = """
from support_tracker.storage import database_path, record_refresh, utc_now
from support_tracker.updater import parse_releases

stamp = utc_now()
for vendor in vendors.values():
    slug = vendor["product"]
    payload = {"schema_version": "1.0", "result": {"name": slug, "releases": [vendor["feed_release"]]}}
    record_refresh(database_path(), slug, stamp, stamp, parse_releases(payload, slug))
"""


def rehearse(kubeconfig: Path, kubectl: str) -> dict:
    command = [kubectl, "--kubeconfig", str(kubeconfig), "--context", "kind-sst-lab", "-n", NAMESPACE]

    def kube(*args: str, script: str | None = None) -> str:
        return subprocess.run(
            [*command, *args], input=script, capture_output=True, encoding="utf-8",
            timeout=130, check=True,
        ).stdout.strip()

    def pod_ready(image: str, previous_uid: str = "") -> dict:
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            items = json.loads(kube("get", "pods", "-l", "app=tracker", "-o", "json"))["items"]
            for pod in items:
                meta = pod["metadata"]
                status = pod["status"].get("containerStatuses", [])
                if (
                    meta["uid"] != previous_uid and not meta.get("deletionTimestamp")
                    and status and status[0]["ready"] and pod["spec"]["containers"][0]["image"] == image
                ):
                    return {"pod": meta["name"], "uid": meta["uid"], "image_id": status[0]["imageID"]}
            time.sleep(1)
        raise TimeoutError(f"Timed out waiting for a replacement Pod running {image}")

    def inspect(pod: dict, freshness: str = "fresh") -> dict:
        health = json.loads(kube("get", "--raw", SERVICE + "/health"))
        expected = dict.fromkeys(PRODUCTS, freshness)
        if health.get("status") != "ok" or health.get("database") != "readable" or health.get("snapshots") != expected:
            raise RuntimeError(f"Unexpected /health response: {health}")
        if freshness == "fresh":
            html = kube("get", "--raw", SERVICE + COMPARE)
            if any(f'class="release" data-product="{slug}"' not in html for slug in PRODUCTS):
                raise RuntimeError("The comparison did not show all three fixture releases")
        claim = kube("get", "pvc", "tracker-data", "-o", "jsonpath={.metadata.uid}")
        checksum = kube("exec", "-i", pod["pod"], "--", "python", "-", script=DB_HASH)
        return {**pod, "health": health, "pvc_uid": claim, "sqlite_sha256": checksum}

    # Creating the namespace must succeed before applying or replacing any Pods.
    kube("create", "namespace", NAMESPACE)
    initial = time.monotonic()
    kube("apply", "-f", str(LAB / "tracker.yaml"))
    kube("rollout", "status", "deployment/tracker", "--timeout=120s")
    pod_a = pod_ready("support-tracker-kind:a")
    empty = inspect(pod_a, "unavailable")
    path = LAB.parents[1] / "tests" / "fixtures" / "lifecycle" / "vendor-releases.json"
    vendors = json.loads(path.read_text(encoding="utf-8"))["releases"]
    kube("exec", "-i", pod_a["pod"], "--", "python", "-", script=f"vendors = {vendors!r}\n{WRITE_FIXTURE}")
    original = inspect(pod_a)
    if original["sqlite_sha256"] == empty["sqlite_sha256"]:
        raise RuntimeError("Seeding did not change the SQLite database")
    original["seconds"] = round(time.monotonic() - initial, 2)

    results = {"initial": original}
    previous = original
    transitions = [
        ("rollout", "b", ("set", "image", "deployment/tracker", "web=support-tracker-kind:b")),
        ("rollback", "a", ("rollout", "undo", "deployment/tracker")),
        ("replacement", "a", None),
    ]
    for phase, tag, change in transitions:
        started = time.monotonic()
        kube(*(change or ("delete", "pod", previous["pod"], "--timeout=120s")))
        kube("rollout", "status", "deployment/tracker", "--timeout=120s")
        current = inspect(pod_ready(f"support-tracker-kind:{tag}", previous["uid"]))
        for key in ("pvc_uid", "sqlite_sha256"):
            if current[key] != original[key]:
                raise RuntimeError(f"{phase} changed {key}: {current[key]}")
        current["seconds"] = round(time.monotonic() - started, 2)
        results[phase] = current
        previous = current
    if results["rollout"]["image_id"] == original["image_id"]:
        raise RuntimeError("Rollout did not change the runtime Image ID")
    if any(results[phase]["image_id"] != original["image_id"] for phase in ("rollback", "replacement")):
        raise RuntimeError("Runtime Image ID did not return to the original")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kubeconfig", type=Path, required=True)
    parser.add_argument("--kubectl", default="kubectl")
    args = parser.parse_args()
    try:
        print(json.dumps(rehearse(args.kubeconfig, args.kubectl), indent=2))
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.stderr or str(error)) from error
