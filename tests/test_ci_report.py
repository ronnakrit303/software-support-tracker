from importlib import import_module
from pathlib import Path
from urllib.error import HTTPError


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
