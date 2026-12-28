import argparse
import base64
import json
import os
import re
import subprocess
import time
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

if __package__:
    from .start import LOCAL, ROOT
else:
    from start import LOCAL, ROOT

REPOSITORY = "ronnakrit303/software-support-tracker"
JOB = "/job/pull-request-ci"
CONTEXTS = {
    name: f"jenkins/pr/{name}" for name in ("ruff", "pip-audit", "gitleaks", "terraform", "pytest", "bandit")
}
REPORT_ONLY_CHECK = "bandit"
FIXTURE_BRANCH = "test/jenkins-gate-"


class RejectRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def github(path, payload=None):
    command = ["gh", "api", f"repos/{REPOSITORY}/{path}"]
    options = {}
    if payload is not None:
        command += ["--method", "POST", "--input", "-"]
        options["input"] = json.dumps(payload)
    result = subprocess.run(
        command, cwd=ROOT, check=True, text=True, encoding="utf-8", capture_output=True, **options
    )
    return json.loads(result.stdout)


class Jenkins:
    def __init__(self):
        port = int(os.environ.get("PR_CI_PORT", "8095"))
        self.url = f"http://127.0.0.1:{port}"
        token = (LOCAL / "api-token").read_text(encoding="utf-8").strip()
        credential = base64.b64encode(f"ci-admin:{token}".encode()).decode()
        self.headers = {"Authorization": f"Basic {credential}"}
        self.opener = build_opener(RejectRedirects())

    def request(self, path, form=None):
        body = urlencode(form).encode() if form is not None else None
        request = Request(self.url + path, data=body, headers=self.headers)
        with self.opener.open(request, timeout=15) as response:
            if form is not None:
                return response.headers["Location"]
            return json.load(response)

    def run(self, number, sha, fixture):
        queued = self.request(
            JOB + "/buildWithParameters",
            {"PR_NUMBER": number, "HEAD_SHA": sha, "GATE_FIXTURE": fixture},
        )
        match = re.fullmatch(r"/queue/item/(\d+)/?", urlsplit(queued).path)
        if not match:
            raise RuntimeError("Unexpected Jenkins queue location")
        queue_id = int(match[1])
        expires = time.monotonic() + 900
        while time.monotonic() < expires:
            try:
                item = self.request(f"/queue/item/{queue_id}/api/json")
            except HTTPError as error:
                if error.code != 404:
                    raise
                builds = self.request(JOB + "/api/json?tree=builds[number,queueId]")["builds"]
                executable = next((build for build in builds if build["queueId"] == queue_id), None)
            else:
                if item.get("cancelled"):
                    raise RuntimeError("Jenkins cancelled the queued build")
                executable = item.get("executable")
            if executable:
                number = int(executable["number"])
                break
            time.sleep(3)
        else:
            raise TimeoutError("Jenkins did not assign a build within 15 minutes")

        build = f"{JOB}/{number}/"
        print(f"Jenkins build {self.url}{build}", flush=True)
        while time.monotonic() < expires:
            info = self.request(build + "api/json")
            if not info["building"]:
                return self.url + build, self.request(build + "wfapi/describe")
            time.sleep(3)
        raise TimeoutError("Jenkins build did not finish within 15 minutes")


def publish(sha, name, state, url, description):
    github(f"statuses/{sha}", {
        "state": state,
        "context": CONTEXTS[name],
        "target_url": url,
        "description": description,
    })


def eligible(pr):
    head = pr["head"]
    repo = head.get("repo") or {}
    return (
        pr["state"] == "open"
        and pr["base"]["ref"] == "main"
        and repo.get("full_name") == REPOSITORY
        and re.fullmatch(r"[0-9a-f]{40}", head["sha"]) is not None
    )


def bandit_status(jenkins, target, stage):
    if stage != "SUCCESS":
        return "error", target, f"Bandit report unavailable: Jenkins stage {stage}"

    artifact = target + "artifact/bandit-report.json"
    try:
        report = jenkins.request(urlsplit(artifact).path)
        if (report["mode"] != "report-only" or report["fixture_rules"] != ["B101"]
                or not isinstance(report["findings"], list)):
            raise ValueError("Unexpected Bandit report format")
    except (OSError, ValueError, KeyError, TypeError):
        return "error", target, "Bandit report unavailable or invalid"

    return "success", artifact, f"Report only: {len(report['findings'])} finding(s), fixture verified"


def report(pr, jenkins, fixture):
    if not eligible(pr):
        raise ValueError("Expected an open same-repository PR targeting main")
    number, head = pr["number"], pr["head"]
    sha = head["sha"]
    if fixture != "none" and not head["ref"].startswith(FIXTURE_BRANCH):
        raise ValueError("Negative fixtures only run on acceptance-test branches")
    print(f"Reporting Jenkins checks for PR #{number} at {sha}", flush=True)

    for name in CONTEXTS:
        publish(sha, name, "pending", jenkins.url + JOB + "/", "Queued on Jenkins PR agent")
    try:
        target, result = jenkins.run(number, sha, fixture)
    except Exception as error:
        for name in CONTEXTS:
            publish(sha, name, "error", jenkins.url + JOB + "/", f"Jenkins unavailable ({type(error).__name__})")
        raise
    stages = {stage["name"]: stage["status"] for stage in result["stages"]}
    states = {}
    for name, context in CONTEXTS.items():
        stage = stages.get(name, "NOT_EXECUTED")
        if name == REPORT_ONLY_CHECK:
            state, url, description = bandit_status(jenkins, target, stage)
        else:
            state = {"SUCCESS": "success", "FAILED": "failure"}.get(stage, "error")
            url, description = target, f"Jenkins stage {name}: {stage}"
        publish(sha, name, state, url, description)
        states[name] = state
        print(f"{context} {state}", flush=True)
    return all(state == "success" for name, state in states.items() if name != REPORT_ONLY_CHECK)


def watch(jenkins):
    checked = set()
    while True:
        try:
            prs = github("pulls?state=open&base=main&per_page=100")
            for pr in prs:
                if not eligible(pr) or pr["head"]["ref"].startswith(FIXTURE_BRANCH):
                    continue
                sha = pr["head"]["sha"]
                if sha in checked:
                    continue
                existing = github(f"commits/{sha}/status")
                names = {
                    entry["context"]
                    for entry in existing["statuses"]
                    if entry["state"] in {"success", "failure"}
                }
                if not set(CONTEXTS.values()) <= names:
                    report(pr, jenkins, "none")
                checked.add(sha)
        except (OSError, RuntimeError, subprocess.CalledProcessError, ValueError) as error:
            print(f"PR poll failed ({type(error).__name__}); retrying", flush=True)
        time.sleep(60)


def main():
    parser = argparse.ArgumentParser(description="Report Jenkins PR results to GitHub from the trusted host")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--pr", type=int)
    target.add_argument("--watch", action="store_true")
    parser.add_argument("--fixture", choices=("none", "pip-audit", "gitleaks"), default="none")
    args = parser.parse_args()
    jenkins = Jenkins()
    if args.watch:
        if args.fixture != "none":
            parser.error("--fixture requires --pr")
        watch(jenkins)
        return 0
    return 0 if report(github(f"pulls/{args.pr}"), jenkins, args.fixture) else 1


if __name__ == "__main__":
    raise SystemExit(main())
