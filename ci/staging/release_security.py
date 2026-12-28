"""Scan the archived Docker images before Jenkins publishes them for deployment."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import tarfile
from pathlib import Path

TRIVY = "docker.io/aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36"


def file_sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def archive_config_id(path, expected_image):
    # Containerd can report the OCI manifest digest as the Docker image ID.
    # Trivy reports the config digest. Verify their link inside the same archive.
    with tarfile.open(path) as archive:
        with archive.extractfile("manifest.json") as content:
            entry, = json.load(content)
        with archive.extractfile(entry["Config"]) as content:
            config_id = "sha256:" + hashlib.file_digest(content, "sha256").hexdigest()
        if expected_image == config_id:
            return config_id
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", expected_image):
            raise ValueError("Invalid Docker image identity in the release manifest")
        with archive.extractfile("index.json") as content:
            descriptor, = json.load(content)["manifests"]
        if descriptor["digest"] != expected_image:
            raise ValueError("The archived OCI descriptor differs from the Docker image ID")
        with archive.extractfile("blobs/" + expected_image.replace(":", "/")) as content:
            manifest = content.read()
        if ("sha256:" + hashlib.sha256(manifest).hexdigest() != expected_image
                or json.loads(manifest)["config"]["digest"] != config_id):
            raise ValueError("The archived OCI manifest does not reference the scanned image config")
        return config_id


def release_blockers(report, expected_image):
    if report["Metadata"]["ImageID"] != expected_image:
        raise ValueError("Trivy inspected a different image from the release manifest")
    if not report["Results"]:
        raise ValueError("Trivy did not report any scanned targets")
    return [
        {key: item[key] for key in ("VulnerabilityID", "PkgName", "InstalledVersion", "FixedVersion")}
        for result in report["Results"]
        for item in result.get("Vulnerabilities", [])
        if item["Severity"] == "CRITICAL" and item.get("FixedVersion", "").strip()
    ]


def scan_release(release, evidence):
    cache = Path.home() / ".cache" / "sst-trivy"
    cache.mkdir(parents=True, exist_ok=True)
    evidence.mkdir(parents=True, exist_ok=True)
    mount_cache = f"{cache}:/cache"
    container = ["docker", "run", "--rm", "--user", f"{os.getuid()}:{os.getgid()}", "-v", mount_cache]
    trivy = [TRIVY, "--cache-dir", "/cache", "image", "--disable-telemetry", "--no-progress"]
    subprocess.run([*container, *trivy, "--download-db-only"], check=True)
    database = json.loads((cache / "db" / "metadata.json").read_text(encoding="utf-8"))
    offline = [*container, "--network", "none", "-v", f"{release}:/input:ro", "-v", f"{evidence}:/evidence",
               *trivy, "--skip-db-update", "--offline-scan", "--scanners", "vuln"]

    manifest_path = release / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    scanned = {}
    for flavor in ("good", "rollback"):
        image = manifest["images"][flavor]
        archive = release / f"{flavor}.tar.gz"
        if image["archive"] != archive.name or file_sha256(archive) != image["sha256"]:
            raise ValueError(f"Release archive differs from the manifest: {flavor}")
        config_id = archive_config_id(archive, image["image_id"])

        report_name, sbom_name = f"{flavor}.trivy.json", f"{flavor}.cdx.json"
        for output_format, name in (("json", report_name), ("cyclonedx", sbom_name)):
            subprocess.run([*offline, "--input", f"/input/{archive.name}", "--format", output_format,
                            "--output", f"/evidence/{name}"], check=True)

        report = json.loads((evidence / report_name).read_text(encoding="utf-8"))
        sbom = json.loads((evidence / sbom_name).read_text(encoding="utf-8"))
        if sbom.get("bomFormat") != "CycloneDX" or not sbom.get("components"):
            raise ValueError(f"Expected an inventory of components in the SBOM: {flavor}")
        blockers = release_blockers(report, config_id)
        scanned[flavor] = {
            "image_id": image["image_id"], "config_id": config_id, "archive_sha256": image["sha256"],
            "blockers": blockers,
            "artifacts": {name: file_sha256(evidence / name) for name in (report_name, sbom_name)},
        }

    blocked = any(image["blockers"] for image in scanned.values())
    summary = {
        "commit": manifest["commit"], "scanner": TRIVY, "database_updated_at": database["UpdatedAt"],
        "policy": "block CRITICAL vulnerabilities with a fixed version", "passed": not blocked,
        "images": scanned,
    }
    summary_path = evidence / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    if blocked:
        raise ValueError("Release blocked by fixable Critical image findings. See the archived Trivy results.")
    manifest["security"] = {"summary": "security-evidence/summary.json", "sha256": file_sha256(summary_path)}
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path)
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args()
    scan_release(args.release.resolve(), args.evidence.resolve())


if __name__ == "__main__":
    main()
