"""Compare a Staging image rescan with the Jenkins evidence for that image."""

import argparse
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

from ci.staging.release_security import archive_config_id, file_sha256, release_blockers


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def findings(report, environment):
    rows = {}
    for result in report["Results"]:
        ecosystem = result["Type"]
        for item in result.get("Vulnerabilities") or []:
            advisory = item["VulnerabilityID"]
            package = item["PkgName"]
            version = item["InstalledVersion"]
            target = result["Target"]
            identity = (ecosystem, target, advisory, package, version)
            row = {
                "tracking_key": f"{environment}/{ecosystem}/{package}/{advisory}",
                "target": target,
                "advisory": advisory,
                "package": package,
                "installed": version,
                "severity": item["Severity"],
                "fixed": item.get("FixedVersion", ""),
                "status": item.get("Status", ""),
            }
            if identity in rows and rows[identity] != row:
                raise ValueError(f"Conflicting Trivy findings for {row['tracking_key']}")
            rows[identity] = row
    return rows


def compare(before, after, environment):
    old, new = findings(before, environment), findings(after, environment)
    return {
        "before": dict(Counter(row["severity"] for row in old.values())),
        "after": dict(Counter(row["severity"] for row in new.values())),
        "added": [new[key] for key in sorted(new.keys() - old.keys())],
        "removed": [old[key] for key in sorted(old.keys() - new.keys())],
        "changed": [{"before": old[key], "after": new[key]} for key in sorted(old.keys() & new.keys())
                    if old[key] != new[key]],
        "critical": [row for row in new.values() if row["severity"] == "CRITICAL"],
        "high_with_fix": [row for row in new.values() if row["severity"] == "HIGH" and row["fixed"].strip()],
    }


def reassess(directory):
    live = read_json(directory / "live-staging.json")
    manifest = read_json(directory / "input/manifest.json")
    image = manifest["images"]["good"]
    archive = directory / "input/good.tar.gz"
    security = directory / "input/security-evidence"
    summary_path = security / "summary.json"
    if (live["environment"], live["commit"], live["image_id"]) != (
        "staging", manifest["commit"], image["image_id"],
    ):
        raise ValueError("Running Staging image differs from the Jenkins manifest")
    if image["archive"] != archive.name or file_sha256(archive) != image["sha256"]:
        raise ValueError("Release archive differs from the Jenkins manifest")
    if file_sha256(summary_path) != manifest["security"]["sha256"]:
        raise ValueError("Release security summary differs from the Jenkins manifest")

    summary = read_json(summary_path)
    original = summary["images"]["good"]
    config_id = archive_config_id(archive, live["image_id"])
    if (summary["commit"], original["image_id"], original["config_id"], original["archive_sha256"]) != (
        live["commit"], live["image_id"], config_id, image["sha256"],
    ):
        raise ValueError("Release security summary describes a different image")
    for name in ("good.cdx.json", "good.trivy.json"):
        if file_sha256(security / name) != original["artifacts"][name]:
            raise ValueError(f"Jenkins artifact checksum does not match: {name}")
    sbom = read_json(security / "good.cdx.json")
    if sbom.get("bomFormat") != "CycloneDX" or not sbom.get("components"):
        raise ValueError("Expected a CycloneDX SBOM with a component inventory")

    before = read_json(security / "good.trivy.json")
    after = read_json(directory / "rescan.trivy.json")
    release_blockers(before, config_id)
    blockers = release_blockers(after, config_id)
    before_db = summary["database_updated_at"]
    after_db = read_json(directory / "cache/db/metadata.json")["UpdatedAt"]
    if datetime.fromisoformat(after_db) < datetime.fromisoformat(before_db):
        raise ValueError("Rescan used an older advisory database than the Jenkins build")
    return {
        "inventory": {**live, "config_id": config_id, "archive_sha256": image["sha256"],
                      "sbom_sha256": original["artifacts"]["good.cdx.json"], "components": len(sbom["components"])},
        "database_updated_at": {"jenkins": before_db, "rescan": after_db},
        "rescan_sha256": file_sha256(directory / "rescan.trivy.json"),
        "fixable_critical": blockers,
        **compare(before, after, live["environment"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args()
    print(json.dumps(reassess(args.evidence), indent=2))


if __name__ == "__main__":
    main()
