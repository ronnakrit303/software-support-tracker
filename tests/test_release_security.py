import hashlib
import io
import json
import tarfile

import pytest

from ci.staging.release_security import archive_config_id, release_blockers


def test_binds_oci_manifest_to_the_config_scanned_by_trivy(tmp_path):
    config = b'{"architecture":"amd64"}'
    config_id = "sha256:" + hashlib.sha256(config).hexdigest()
    manifest = json.dumps({"config": {"digest": config_id}}).encode()
    image_id = "sha256:" + hashlib.sha256(manifest).hexdigest()
    config_path = "blobs/" + config_id.replace(":", "/")
    files = {
        config_path: config,
        "blobs/" + image_id.replace(":", "/"): manifest,
        "manifest.json": json.dumps([{"Config": config_path}]).encode(),
        "index.json": json.dumps({"manifests": [{"digest": image_id}]}).encode(),
    }
    archive_path = tmp_path / "image.tar.gz"
    with tarfile.open(archive_path, "w:gz") as archive:
        for name, content in files.items():
            member = tarfile.TarInfo(name)
            member.size = len(content)
            archive.addfile(member, io.BytesIO(content))

    assert archive_config_id(archive_path, config_id) == config_id
    assert archive_config_id(archive_path, image_id) == config_id
    with pytest.raises(ValueError, match="OCI descriptor"):
        archive_config_id(archive_path, "sha256:" + "0" * 64)


def report_for(result, image_id="sha256:current"):
    return {"Metadata": {"ImageID": image_id}, "Results": result}


def test_blocks_only_critical_findings_with_a_fix():
    finding = {"VulnerabilityID": "test-advisory", "PkgName": "demo-package", "InstalledVersion": "1"}
    report = report_for([{"Vulnerabilities": [
        {**finding, "Severity": "CRITICAL", "FixedVersion": "2"},
        {**finding, "Severity": "CRITICAL", "FixedVersion": " "},
        {**finding, "Severity": "HIGH", "FixedVersion": "2"},
    ]}, {"Target": "clean target"}])
    assert release_blockers(report, "sha256:current") == [{**finding, "FixedVersion": "2"}]


def test_checks_report_image_identity():
    with pytest.raises(ValueError, match="different image"):
        release_blockers(report_for([], "sha256:other"), "sha256:current")


def test_requires_at_least_one_scanned_target():
    with pytest.raises(ValueError, match="scanned targets"):
        release_blockers(report_for([]), "sha256:current")
