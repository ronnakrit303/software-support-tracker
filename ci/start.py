import os
import secrets
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "data" / "jenkins-pr"
COMPOSE = ["docker", "compose", "-f", "ci/compose.yaml"]


def main() -> None:
    LOCAL.mkdir(parents=True, exist_ok=True)
    password_file = LOCAL / "admin-password"
    if not password_file.exists():
        password_file.write_text(secrets.token_urlsafe(32), encoding="utf-8")
    key = LOCAL / "agent-key"
    if not key.exists():
        subprocess.run(
            ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "sst-local-pr-ci", "-f", str(key)],
            check=True,
        )
    env = os.environ | {
        "PR_CI_AGENT_PUBKEY": (LOCAL / "agent-key.pub").read_text(encoding="utf-8").strip(),
    }
    subprocess.run([*COMPOSE, "up", "-d", "--build"], cwd=ROOT, env=env, check=True)


if __name__ == "__main__":
    main()
