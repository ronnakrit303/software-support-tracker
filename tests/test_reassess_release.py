from copy import deepcopy

import pytest

from ci.staging.reassess_release import compare


def report(*items):
    return {"Results": [{"Type": "debian", "Target": "container", "Vulnerabilities": items}]}


def test_advisory_delta_and_stable_tracking_key():
    item = {"VulnerabilityID": "TEST-1", "PkgName": "libexample", "InstalledVersion": "1.0", "Severity": "HIGH"}
    fixed = {**item, "FixedVersion": "1.1"}
    removed = {**item, "VulnerabilityID": "TEST-2"}
    added = {**item, "VulnerabilityID": "TEST-3"}
    result = compare(report(item, removed), report(fixed, added), "staging")

    assert result["before"] == result["after"] == {"HIGH": 2}
    assert [row["advisory"] for row in result["added"]] == ["TEST-3"]
    assert [row["advisory"] for row in result["removed"]] == ["TEST-2"]
    change, = result["changed"]
    assert change["before"]["tracking_key"] == change["after"]["tracking_key"] == "staging/debian/libexample/TEST-1"
    assert result["high_with_fix"] == [change["after"]]
    next_version = compare(report(item), report({**fixed, "InstalledVersion": "1.0.1"}), "staging")
    assert next_version["added"][0]["tracking_key"] == next_version["removed"][0]["tracking_key"]


def test_conflicting_duplicate_findings_are_rejected():
    item = {"VulnerabilityID": "TEST-1", "PkgName": "libexample", "InstalledVersion": "1.0", "Severity": "HIGH"}
    previous = report(item)
    duplicate = deepcopy(previous)
    duplicate["Results"][0]["Vulnerabilities"] = [item, {**item, "Severity": "CRITICAL"}]
    with pytest.raises(ValueError, match="Conflicting Trivy findings"):
        compare(previous, duplicate, "staging")
