"""Run the approved Staging rehearsal from the trusted Windows host."""

import argparse
import base64
import hashlib
import json
import os
import re
import shlex
import shutil
import socket
import ssl
import subprocess
import tempfile
import time
from collections.abc import Callable
from http.client import HTTPResponse
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from urllib.request import Request

from ci.report import Jenkins

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "data" / "staging-rehearsal"
RECEIPT = ROOT / "data" / "staging-plan" / "aws-staging-applied.json"
PROFILE = "software-support-tracker-staging"
JOB = "/job/staging-release"
HOST = "staging.sst.test"
COMPARE = "/compare?ubuntu=22.04&python=3.11&postgresql=15"
CA = "/var/lib/caddy/.local/share/caddy/pki/authorities/local/root.crt"
HEX_SHA = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"[0-9a-f]{64}")
VERSION = re.compile(r"[A-Za-z0-9._/+=-]{1,1024}")


def run(*args: str, env: dict[str, str] | None = None, timeout: int = 60) -> str:
    result = subprocess.run(
        args, cwd=ROOT, env=env, timeout=timeout, capture_output=True, text=True,
        encoding="utf-8", errors="replace", check=False,
    )
    if result.returncode:
        reason = re.sub(r"\b[0-9]{12}\b", "[account]", result.stderr.strip())
        raise RuntimeError(reason or f"{args[0]} exited with {result.returncode}")
    return result.stdout


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def deadline_poll(check: Callable[[], object], timeout: int, label: str):
    expires = time.monotonic() + timeout
    while time.monotonic() < expires:
        if value := check():
            return value
        time.sleep(5)
    raise TimeoutError(f"Timed out waiting for {label}")


class Staging:
    def __init__(self):
        receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.outputs = receipt["outputs"]
        self.instance = self.outputs["instance_id"]
        self.address = self.outputs["staging_ipv4"]
        self.releases = self.outputs["artifact_buckets"]["releases"]
        self.backups = self.outputs["artifact_buckets"]["backups"]
        self.region = receipt["region"]
        self.env = {k: v for k, v in os.environ.items() if not k.upper().startswith("AWS_")}
        self.env["AWS_PAGER"] = ""
        self.env["AWS_CLI_OUTPUT_ENCODING"] = "UTF-8"
        account = self.aws("sts", "get-caller-identity")["Account"]
        prefix = f"sst-staging-{account}-{self.region}-"
        if (
            self.region != "ap-southeast-7"
            or self.releases != prefix + "releases"
            or self.backups != prefix + "backups"
            or not re.fullmatch(r"i-[0-9a-f]+", self.instance)
        ):
            raise ValueError("The local staging receipt and AWS identity do not match")

    def aws(self, *args: str):
        output = run("aws", "--profile", PROFILE, "--region", self.region, "--no-cli-pager",
                     "--output", "json", *args, env=self.env)
        return json.loads(output) if output.strip() else {}

    def command(self, commands: list[str], timeout: int = 180) -> tuple[str, str]:
        payload = {
            "DocumentName": "AWS-RunShellScript",
            "InstanceIds": [self.instance],
            "Comment": "Software Support Tracker approved staging rehearsal",
            "TimeoutSeconds": 120,
            "Parameters": {"commands": commands, "executionTimeout": [str(timeout)]},
        }
        with tempfile.TemporaryDirectory(dir=WORK) as directory:
            path = Path(directory) / "command.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            command = self.aws("ssm", "send-command", "--cli-input-json", f"file://{path}")["Command"]["CommandId"]

        def completed():
            try:
                result = self.aws("ssm", "get-command-invocation", "--instance-id", self.instance,
                                  "--command-id", command)
            except RuntimeError as error:
                if "InvocationDoesNotExist" in str(error):
                    return None
                raise
            return result if result["Status"] not in {"Pending", "InProgress", "Delayed"} else None

        result = deadline_poll(completed, timeout + 150, "SSM command")
        out = result["StandardOutputContent"]
        err = result["StandardErrorContent"]
        if result["Status"] != "Success" or result["ResponseCode"] != 0:
            raise RuntimeError(re.sub(r"\b[0-9]{12}\b", "[account]", f"SSM {result['Status']}\n{out}\n{err}"))
        return out, err

    def bootstrap(self, sha: str) -> None:
        compose = run("git", "show", f"{sha}:compose.yaml")
        files = {
            name: (ROOT / "ops" / "staging" / name).read_text(encoding="utf-8")
            for name in ("bootstrap.sh", "staging.sh", "sqlite_tools.py", "probe_timeout.py")
        }
        files["compose.yaml"] = compose
        files["staging.env"] = (
            f"export AWS_DEFAULT_REGION={self.region}\nexport AWS_PAGER=''\n"
            f"RELEASE_BUCKET={self.releases}\nBACKUP_BUCKET={self.backups}\n"
        )
        target = "/opt/software-support-tracker"
        cmds = ["set -eu", f"install -d -m 0755 {target}"]
        for name, content in files.items():
            data = base64.b64encode(content.encode()).decode()
            mode = "0755" if name.endswith(".sh") else "0644"
            cmds.append(f"printf %s '{data}' | base64 -d > '{target}/{name}.new'")
            cmds.append(f"chmod {mode} '{target}/{name}.new'; mv -f '{target}/{name}.new' '{target}/{name}'")
        cmds.append(f"{target}/bootstrap.sh")
        output, _ = self.command(cmds, timeout=900)
        print("\n".join(output.splitlines()[-4:]), flush=True)

    def rehearsal(self, *args: str) -> tuple[dict[str, str], str]:
        out, err = self.command(["/opt/software-support-tracker/staging.sh " + shlex.join(args)], timeout=360)
        return dict(re.findall(r"^SST_([A-Z_]+)=([^\r\n]+)", out, re.MULTILINE)), err

    def upload(self, archive: Path, sha: str, expected: str) -> str:
        key = f"releases/{sha}/{expected}.tar.gz"
        checksum = base64.b64encode(bytes.fromhex(expected)).decode()
        try:
            result = self.aws("s3api", "put-object", "--bucket", self.releases, "--key", key,
                              "--body", str(archive), "--if-none-match", "*",
                              "--checksum-algorithm", "SHA256", "--checksum-sha256", checksum)
        except RuntimeError as error:
            if "PreconditionFailed" not in str(error):
                raise
            result = self.aws("s3api", "head-object", "--bucket", self.releases, "--key", key, "--checksum-mode", "ENABLED")
        version = result["VersionId"]
        if result.get("ChecksumSHA256") != checksum or not VERSION.fullmatch(version):
            raise ValueError("The versioned S3 release did not match the verified archive checksum")
        return version

    def https(self, certificate: Path, route: str) -> str:
        context = ssl.create_default_context(cafile=str(certificate))
        request = f"GET {route} HTTP/1.1\r\nHost: {HOST}\r\nConnection: close\r\n\r\n"
        with (
            socket.create_connection((self.address, 443), timeout=12) as connection,
            context.wrap_socket(connection, server_hostname=HOST) as tls,
        ):
            tls.sendall(request.encode("ascii"))
            with HTTPResponse(tls) as response:
                response.begin()
                if response.status != 200:
                    raise RuntimeError(f"Staging HTTPS returned HTTP {response.status}")
                return response.read().decode("utf-8")

    def external_smoke(self, certificate: Path) -> dict:
        health = json.loads(self.https(certificate, "/health"))
        compare = self.https(certificate, COMPARE)
        versions = (("Ubuntu", "22.04"), ("Python", "3.11"), ("PostgreSQL", "15"))
        if health.get("database") != "readable" or not all(
            any(f"<{tag}>{name} <span>{version}</span></{tag}>" in compare for tag in ("h2", "h3"))
            for name, version in versions
        ):
            raise RuntimeError("External HTTPS health or comparison check failed")
        return health


def jenkins_build(jenkins: Jenkins, sha: str) -> int:
    queued = jenkins.request(JOB + "/buildWithParameters", {"HEAD_SHA": sha})
    match = re.fullmatch(r"/queue/item/(\d+)/?", urlsplit(queued).path)
    if not match:
        raise RuntimeError("Unexpected Jenkins queue location")
    queue_id = int(match[1])

    def assigned():
        try:
            return jenkins.request(f"/queue/item/{queue_id}/api/json").get("executable")
        except HTTPError as error:
            if error.code != 404:
                raise
            jobs = jenkins.request(JOB + "/api/json?tree=builds[number,queueId]")["builds"]
            return next((job for job in jobs if job["queueId"] == queue_id), None)

    return int(deadline_poll(assigned, 420, "Jenkins Release Agent")["number"])


def artifact_manifest(jenkins: Jenkins, number: int, sha: str) -> dict:
    def ready():
        result = jenkins.request(f"{JOB}/{number}/api/json?tree=result,building,artifacts[relativePath]")
        if not result["building"]:
            raise RuntimeError(f"Jenkins Release Build stopped with {result['result']}")
        if {item["relativePath"] for item in result.get("artifacts", [])} >= {
            "release/manifest.json", "release/good.tar.gz", "release/rollback.tar.gz",
        }:
            return jenkins.request(f"{JOB}/{number}/artifact/release/manifest.json")
        return None

    manifest = deadline_poll(ready, 1500, "Jenkins release artifacts")
    if manifest.get("commit") != sha or set(manifest.get("images", {})) != {"good", "rollback"}:
        raise ValueError("Jenkins artifact manifest does not match the approved release")
    return manifest


def jenkins_download(jenkins: Jenkins, number: int, flavor: str, output: Path) -> None:
    request = Request(jenkins.url + f"{JOB}/{number}/artifact/release/{flavor}.tar.gz", headers=jenkins.headers)
    with jenkins.opener.open(request, timeout=120) as response, output.open("wb") as file:
        shutil.copyfileobj(response, file)


def finish_jenkins(jenkins: Jenkins, number: int) -> None:
    input_steps = jenkins.request(f"{JOB}/{number}/wfapi/pendingInputActions")
    matching = [
        step["id"] for step in input_steps
        if step["id"].lower() == "staging-result" and not step["inputs"]
    ]
    if len(matching) != 1:
        raise RuntimeError("Jenkins did not expose the expected staging verification step")
    path = f"{JOB}/{number}/input/{quote(matching[0], safe='')}/proceedEmpty"
    request = Request(jenkins.url + path, data=b"", headers=jenkins.headers)
    try:
        with jenkins.opener.open(request, timeout=20):
            pass
    except HTTPError as error:
        location = urlsplit(error.headers.get("Location", ""))
        if error.code not in {302, 303} or location.netloc not in {"", urlsplit(jenkins.url).netloc}:
            raise

    def result():
        state = jenkins.request(f"{JOB}/{number}/api/json?tree=building,result")
        return state.get("result") if not state["building"] else None

    if deadline_poll(result, 60, "Jenkins release result") != "SUCCESS":
        raise RuntimeError("Jenkins Release job did not finish successfully")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sha", required=True)
    parser.add_argument("--build", type=int)
    parser.add_argument("--bootstrap", action="store_true")
    parser.add_argument("--build-only", action="store_true")
    args = parser.parse_args()
    if not HEX_SHA.fullmatch(args.sha):
        parser.error("Pass the full approved commit SHA")
    WORK.mkdir(parents=True, exist_ok=True)
    jenkins = Jenkins()
    if args.build_only:
        print(f"Jenkins Release build #{jenkins_build(jenkins, args.sha)}", flush=True)
        return
    staging = Staging()
    if args.bootstrap:
        staging.bootstrap(args.sha)
        return

    number = args.build or jenkins_build(jenkins, args.sha)
    print(f"Jenkins Release build #{number}", flush=True)
    manifest = artifact_manifest(jenkins, number, args.sha)
    with tempfile.TemporaryDirectory(dir=WORK) as directory:
        tmp = Path(directory)
        images = manifest["images"]
        for flavor in ("good", "rollback"):
            entry = images[flavor]
            if entry["archive"] != f"{flavor}.tar.gz" or not DIGEST.fullmatch(entry["sha256"]):
                raise ValueError("Invalid release artifact metadata")
            if not re.fullmatch(r"sha256:[a-f0-9]{64}", entry["image_id"]):
                raise ValueError("Invalid Docker image identity")
            archive = tmp / entry["archive"]
            jenkins_download(jenkins, number, flavor, archive)
            if digest(archive) != entry["sha256"]:
                raise ValueError("The Jenkins artifact checksum did not match its manifest")
            entry["version"] = staging.upload(archive, args.sha, entry["sha256"])
        if images["good"]["image_id"] == images["rollback"]["image_id"]:
            raise ValueError("Expected two distinct image identities for the rollback rehearsal")
        certificate_out, _ = staging.command([f"cat '{CA}'"])
        root_ca = re.search(r"-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----", certificate_out, re.DOTALL)
        if not root_ca:
            raise ValueError("Could not read the Caddy root certificate over SSM")
        certificate = tmp / "staging-ca.pem"
        certificate.write_text(root_ca[0] + "\n", encoding="ascii")

        def deploy(flavor: str):
            image = images[flavor]
            return staging.rehearsal("deploy", args.sha, flavor, image["sha256"], image["image_id"], image["version"])[0]

        deployed = deploy("good")
        if deployed["DEPLOYED_IMAGE"] != images["good"]["image_id"]:
            raise RuntimeError("SSM started another image than the one Jenkins verified")
        staging.rehearsal("refresh")
        baseline = staging.rehearsal("inspect")[0]
        health = staging.external_smoke(certificate)
        if set(health["snapshots"].values()) != {"fresh"}:
            raise RuntimeError("Expected fresh snapshots after initial production feed refresh")
        print(f"HTTPS /health and /compare passed. Release reached healthy in {deployed['DEPLOY_SECONDS']} seconds.", flush=True)

        copied = staging.rehearsal("backup")[0]
        timeout_result, timeout_log = staging.rehearsal("timeout")
        if timeout_result["TIMEOUT_SNAPSHOT"] != baseline["ACTIVE_SNAPSHOT"] or timeout_log.count("(ReadTimeout)") != 3:
            raise RuntimeError("The injected timeout did not preserve all three last-good snapshots")
        staging.external_smoke(certificate)
        print("Three actual read timeouts preserved the last-good snapshots and HTTPS comparison.", flush=True)

        rolled = deploy("rollback")
        if rolled["REJECTED_IMAGE"] != images["rollback"]["image_id"] or rolled["ROLLED_BACK_IMAGE"] != images["good"]["image_id"]:
            raise RuntimeError("Failed candidate did not roll back to the verified previous image")
        if staging.rehearsal("inspect")[0] != baseline:
            raise RuntimeError("Rollback changed the active image or reviewed snapshot")
        staging.external_smoke(certificate)
        print(f"Failed HTTPS candidate rolled back in {rolled['ROLLBACK_SECONDS']} seconds.", flush=True)

        backup_sha = copied["BACKUP_SHA"]
        backup_version = copied["BACKUP_VERSION"]
        if not DIGEST.fullmatch(backup_sha) or not VERSION.fullmatch(backup_version):
            raise ValueError("Unexpected backup object identity")
        source = f"{staging.backups}/backups/{backup_sha}.sqlite3?versionId={quote(backup_version, safe='')}"
        restore_version = staging.aws("s3api", "copy-object", "--bucket", staging.backups, "--copy-source", source,
                                      "--key", f"restore/{backup_sha}.sqlite3")["VersionId"]
        restored = staging.rehearsal("restore", backup_sha, restore_version, copied["BACKUP_SNAPSHOT"])[0]
        if restored["RESTORED_SNAPSHOT"] != baseline["ACTIVE_SNAPSHOT"]:
            raise RuntimeError("The HTTPS service did not recover the expected SQLite snapshot")
        staging.external_smoke(certificate)
        staging.command(["systemctl enable --now sst-updater.timer", "systemctl is-active sst-updater.timer"])
        evidence = {
            "jenkins_build": number, "release_commit": args.sha, "tls": "internal CA; CA and hostname verified",
            "image_id": deployed["DEPLOYED_IMAGE"], "archive_sha256": images["good"]["sha256"],
            "timeout_products": 3, "same_snapshot_after_timeout": True,
            "rollback_image_id": rolled["ROLLED_BACK_IMAGE"], "rejected_image_id": rolled["REJECTED_IMAGE"],
            "deploy_healthy_seconds": int(deployed["DEPLOY_SECONDS"]),
            "rollback_rehearsal_seconds": int(rolled["ROLLBACK_SECONDS"]),
            "restore_healthy_seconds": int(restored["RESTORE_SECONDS"]), "restored_snapshot_verified": True,
            "daily_updater_timer": "active", "jenkins_result": "pending",
        }
        evidence_path = WORK / "rehearsal-result.json"
        evidence_path.write_text(json.dumps(evidence, indent=2), encoding="utf-8")
        finish_jenkins(jenkins, number)
        evidence["jenkins_result"] = "SUCCESS"
        evidence_path.write_text(json.dumps(evidence, indent=2), encoding="utf-8")
        print(json.dumps(evidence, indent=2), flush=True)


if __name__ == "__main__":
    main()
