#!/usr/bin/env bash
set -euo pipefail

base=/opt/software-support-tracker
volume=/var/lib/software-support-tracker
original="$volume/sqlite"
work=/run/sst-monitoring-drill
fixture="$volume/sst-monitoring-drill-sqlite"
source "$base/staging.env"
image=$(cat "$base/active-image")
mode=$1

[[ $image =~ ^sst-staging:[a-f0-9]{40}-good$ ]]
mountpoint -q "$volume"
systemctl is-active --quiet sst-data.service
install -d -m 0700 "$work"
exec 9>/run/lock/sst-monitoring-drill.lock
flock -w 30 9

compose() {
    local data_dir=$1
    shift
    SUPPORT_TRACKER_IMAGE="$image" SUPPORT_TRACKER_PORT=8000 SUPPORT_TRACKER_DATA_DIR="$data_dir" \
        docker compose -p sst-staging -f "$base/compose.yaml" "$@"
}

restore() {
    compose "$original" up -d --no-build --wait --wait-timeout 45 web >&2
    local container
    container=$(compose "$original" ps -q web)
    [[ $(docker inspect --format '{{range .Mounts}}{{if eq .Destination "/data"}}{{.Source}}{{end}}{{end}}' "$container") == "$original" ]]
}

guard_restore() {
    systemd-run --unit="sst-monitoring-$mode-restore" --on-active=5min /bin/bash "$work/drill.sh" restore >&2
}

case "$mode" in
    outage)
        guard_restore
        compose "$original" stop -t 3 web >&2
        date -u +'%Y-%m-%dT%H:%M:%SZ'
        ;;
    stale)
        [[ ! -e "$fixture" ]]
        install -d -o 10001 -g 10001 -m 0750 "$fixture"
        python3 - "$original/lifecycle.sqlite3" "$fixture/lifecycle.sqlite3" <<'PY'
import sqlite3
import sys
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path

source, target = (Path(value) for value in sys.argv[1:])
with closing(sqlite3.connect(source.as_uri() + '?mode=ro', uri=True)) as live:
    with closing(sqlite3.connect(target)) as test:
        live.backup(test)
        old = datetime.now(timezone.utc) - timedelta(hours=49)
        with test:
            changed = test.execute('UPDATE product_snapshots SET last_success_at=? WHERE product=?', (old.isoformat(), 'python'))
            if changed.rowcount != 1:
                raise ValueError('Expected one Python snapshot in the copy')
PY
        chown 10001:10001 "$fixture/lifecycle.sqlite3"
        guard_restore
        compose "$fixture" up -d --no-build --wait --wait-timeout 45 web >&2
        date -u +'%Y-%m-%dT%H:%M:%SZ'
        ;;
    restore)
        restore
        date -u +'%Y-%m-%dT%H:%M:%SZ'
        ;;
    cleanup)
        restore
        for name in outage stale; do
            if systemctl is-active --quiet "sst-monitoring-$name-restore.timer"; then
                systemctl stop "sst-monitoring-$name-restore.timer"
            fi
        done
        if [[ -d $fixture ]]; then
            rm -f -- "$fixture/lifecycle.sqlite3" "$fixture/lifecycle.sqlite3-shm" "$fixture/lifecycle.sqlite3-wal"
            rmdir -- "$fixture"
        fi
        date -u +'%Y-%m-%dT%H:%M:%SZ'
        ;;
    *) exit 2 ;;
esac
