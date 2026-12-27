#!/usr/bin/env bash
set -euo pipefail

base=/opt/software-support-tracker
systemctl is-active --quiet sst-data.service
mountpoint -q /var/lib/software-support-tracker

if ! (command -v caddy >/dev/null &&
      command -v curl >/dev/null && docker compose version >/dev/null); then
    sed -E -i 's#http://([^ ]+\.)?ubuntu\.com/ubuntu/?#https://archive.ubuntu.com/ubuntu/#g' \
        /etc/apt/sources.list.d/ubuntu.sources
    apt-get update -qq -o Acquire::Retries=3
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io docker-compose-v2 caddy curl
fi

if ! command -v aws >/dev/null; then
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq gnupg unzip
    installer=$(mktemp -d)
    trap 'rm -rf -- "$installer"' EXIT
    key_id=FB5DB77FD5C118B80511ADA8A6310ACC4672475C
    archive=https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip
    curl --proto '=https' -fsSL --retry 3 --max-time 180 "$archive" -o "$installer/aws.zip"
    curl --proto '=https' -fsSL --retry 3 --max-time 30 "$archive.sig" -o "$installer/aws.zip.sig"
    curl --proto '=https' -fsSL --max-time 30 \
        https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html -o "$installer/install.html"
    python3 - "$installer" <<'PY'
import html
import re
import sys
from pathlib import Path

folder = Path(sys.argv[1])
page = html.unescape((folder / "install.html").read_text())
key = re.search(r"-----BEGIN PGP PUBLIC KEY BLOCK-----.*?-----END PGP PUBLIC KEY BLOCK-----", page, re.DOTALL)
if key is None:
    raise SystemExit("AWS CLI signing key not found in the vendor guide")
block = re.sub(r"<[^>]*>", "", key[0])
(folder / "aws.asc").write_text("\n".join(line.strip() for line in block.splitlines()) + "\n")
PY
    install -d -m 0700 "$installer/gnupg"
    gpg --batch --homedir "$installer/gnupg" --import "$installer/aws.asc"
    gpg --batch --homedir "$installer/gnupg" --status-fd 1 \
        --verify "$installer/aws.zip.sig" "$installer/aws.zip" >"$installer/signature"
    grep -Fq "[GNUPG:] VALIDSIG $key_id " "$installer/signature"
    unzip -q "$installer/aws.zip" -d "$installer"
    "$installer/aws/install"
fi

systemctl enable --now docker
cat >/etc/caddy/Caddyfile <<'CADDY'
{
    skip_install_trust
}
staging.sst.test {
    tls internal
    reverse_proxy 127.0.0.1:8000
}
CADDY
caddy validate --config /etc/caddy/Caddyfile
systemctl enable --now caddy
systemctl reload caddy

cat >/etc/systemd/system/sst-updater.service <<'SERVICE'
[Unit]
Description=Refresh Software Support Tracker snapshot
Requires=docker.service sst-data.service
After=docker.service sst-data.service network-online.target

[Service]
Type=oneshot
ExecStart=/opt/software-support-tracker/staging.sh refresh
SERVICE
cat >/etc/systemd/system/sst-updater.timer <<'TIMER'
[Unit]
Description=Refresh Software Support Tracker daily

[Timer]
OnCalendar=daily
Persistent=true

[Install]
WantedBy=timers.target
TIMER
systemctl daemon-reload
docker compose version
caddy version
test -x "$base/staging.sh"
