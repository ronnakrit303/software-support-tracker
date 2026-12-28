from importlib import import_module
from pathlib import Path
from urllib.error import HTTPError

import pytest


def test_jenkins_report_finds_the_same_build_after_queue_item_expires(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "ci"))
    Jenkins = import_module("report").Jenkins
    client = Jenkins.__new__(Jenkins)
    client.url = "http://127.0.0.1:8095"

    def request(path, form=None):
        if path == "/job/pull-request-ci/buildWithParameters":
            assert form["HEAD_SHA"] == "a" * 40
            return f"{client.url}/queue/item/13/"
        if path == "/queue/item/13/api/json":
            raise HTTPError(path, 404, "Queue item left Jenkins", {}, None)
        if path == "/job/pull-request-ci/api/json?tree=builds[number,queueId]":
            return {"builds": [{"number": 8, "queueId": 14}, {"number": 7, "queueId": 13}]}
        if path == "/job/pull-request-ci/7/api/json":
            return {"building": False}
        if path == "/job/pull-request-ci/7/wfapi/describe":
            return {"status": "SUCCESS"}
        raise AssertionError(path)

    monkeypatch.setattr(client, "request", request)
    assert client.run(14, "a" * 40, "none") == (
        f"{client.url}/job/pull-request-ci/7/",
        {"status": "SUCCESS"},
    )


@pytest.mark.parametrize(("bandit_stage", "artifact_available"), [
    ("SUCCESS", True), ("SUCCESS", False), ("FAILED", False),
])
def test_bandit_reports_findings_or_scanner_errors_without_failing_ci(
    monkeypatch, bandit_stage, artifact_available,
):
    module = import_module("ci.report")
    client = module.Jenkins.__new__(module.Jenkins)
    client.url = "http://127.0.0.1:8095"
    target = f"{client.url}/job/pull-request-ci/7/"
    pr = {
        "number": 36,
        "state": "open",
        "base": {"ref": "main"},
        "head": {"sha": "a" * 40, "ref": "feature", "repo": {"full_name": module.REPOSITORY}},
    }
    stages = {name: "SUCCESS" for name in module.CONTEXTS} | {"bandit": bandit_stage}
    monkeypatch.setattr(client, "run", lambda *_: (
        target, {"stages": [{"name": name, "status": status} for name, status in stages.items()]},
    ))

    def request(path):
        assert path == "/job/pull-request-ci/7/artifact/bandit-report.json"
        assert bandit_stage == "SUCCESS"
        if not artifact_available:
            raise HTTPError(path, 404, "Artifact missing", {}, None)
        return {"mode": "report-only", "fixture_rules": ["B101"], "findings": [{"rule": "B101"}]}

    monkeypatch.setattr(client, "request", request)
    published = {}

    def publish(sha, name, state, url, description):
        assert sha == pr["head"]["sha"]
        published[name] = (state, url, description)

    monkeypatch.setattr(module, "publish", publish)
    assert module.report(pr, client, "none")
    assert published["pip-audit"][0] == published["gitleaks"][0] == "success"
    if artifact_available:
        assert published["bandit"] == (
            "success", target + "artifact/bandit-report.json", "Report only: 1 finding(s), fixture verified",
        )
    else:
        assert published["bandit"][0:2] == ("error", target)
