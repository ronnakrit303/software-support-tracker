"""Install the trusted Release job and connect its own WSL2 agent."""

import argparse
import base64
import subprocess
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request

from ci.report import Jenkins

DISTRO = "sst-staging-release"
ACCOUNT = "sst-release"
AGENT = "sst-wsl-release"
ROOT = Path(__file__).resolve().parents[2]


def copy_into_agent(target: str, content: bytes) -> None:
    command = 'umask 077; mkdir -p "$HOME/.jenkins-agent" "$HOME/jenkins"; cat > "$HOME/.jenkins-agent/' + target + '"'
    subprocess.run(
        ["wsl.exe", "-d", DISTRO, "-u", ACCOUNT, "--", "sh", "-ec", command],
        input=content, check=True, timeout=60,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--job-only", action="store_true")
    args = parser.parse_args()
    jenkins = Jenkins()
    job_source = (ROOT / "ci" / "staging" / "Release.Jenkinsfile").read_bytes()
    encoded = base64.b64encode(job_source).decode("ascii")
    setup = """
import hudson.model.Node
import hudson.model.ParametersDefinitionProperty
import hudson.model.StringParameterDefinition
import hudson.slaves.DumbSlave
import hudson.slaves.JNLPLauncher
import jenkins.model.Jenkins
import org.jenkinsci.plugins.workflow.cps.CpsFlowDefinition
import org.jenkinsci.plugins.workflow.job.WorkflowJob

def controller = Jenkins.get()
def agent = controller.getNode('sst-wsl-release')
if (agent == null) {
    agent = new DumbSlave('sst-wsl-release', '/home/sst-release/jenkins', new JNLPLauncher())
    agent.numExecutors = 1
    agent.mode = Node.Mode.EXCLUSIVE
    agent.labelString = 'staging-release'
    controller.addNode(agent)
}
assert agent.getLabelString() == 'staging-release'
assert agent.getMode() == Node.Mode.EXCLUSIVE
def job = controller.getItem('staging-release')
if (job == null) {
    job = controller.createProject(WorkflowJob, 'staging-release')
}
assert !job.isBuilding()
job.definition = new CpsFlowDefinition(new String('__PIPELINE__'.decodeBase64(), 'UTF-8'), true)
if (job.getProperty(ParametersDefinitionProperty) == null) {
    job.addProperty(new ParametersDefinitionProperty(new StringParameterDefinition('HEAD_SHA', '')))
}
job.save()
println agent.toComputer().getJnlpMac()
""".replace("__PIPELINE__", encoded)
    request = Request(jenkins.url + "/scriptText", data=urlencode({"script": setup}).encode(),
                      headers=jenkins.headers)
    with jenkins.opener.open(request, timeout=30) as response:
        secret = response.read().strip()
    if len(secret) != 64 or any(byte not in b"0123456789abcdef" for byte in secret):
        raise RuntimeError("Jenkins did not register the dedicated Release agent")
    if args.job_only:
        print("Updated the trusted Release job.", flush=True)
        return
    request = Request(jenkins.url + "/jnlpJars/agent.jar", headers=jenkins.headers)
    with jenkins.opener.open(request, timeout=60) as response:
        copy_into_agent("agent.jar", response.read())
    copy_into_agent("secret", secret)
    print(f"Connecting {AGENT} from {DISTRO}, with Windows filesystem mounts disabled.", flush=True)
    command = (
        'exec java -jar "$HOME/.jenkins-agent/agent.jar" -url http://127.0.0.1:8095/ '
        '-name sst-wsl-release -webSocket -secret @"$HOME/.jenkins-agent/secret" '
        '-workDir "$HOME/jenkins"'
    )
    subprocess.run(["wsl.exe", "-d", DISTRO, "-u", ACCOUNT, "--", "sh", "-ec", command], check=True)


if __name__ == "__main__":
    main()
