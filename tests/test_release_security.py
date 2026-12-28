import pytest

from ci.staging.release_security import release_blockers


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
