#!/usr/bin/env bash
set -euo pipefail

base=/opt/software-support-tracker
data=/var/lib/software-support-tracker/sqlite
db="$data/lifecycle.sqlite3"
active_file="$base/active-image"
host=staging.sst.test
ca=/var/lib/caddy/.local/share/caddy/pki/authorities/local/root.crt
query='ubuntu=22.04&python=3.11&postgresql=15'
source "$base/staging.env"

systemctl is-active --quiet sst-data.service
mountpoint -q /var/lib/software-support-tracker
exec 9>/run/lock/sst-staging.lock
flock -w 60 9

tmp=$(mktemp -d "$base/.work.XXXXXXXX")
trap 'rm -f -- "$tmp/image.tar" "$tmp/database" "$tmp/response"; rmdir -- "$tmp"' EXIT

compose() {
    local image=$1
    shift
    SUPPORT_TRACKER_IMAGE="$image" SUPPORT_TRACKER_DATA_DIR="$data" \
        docker compose --project-name sst-staging --file "$base/compose.yaml" "$@"
}

https() {
    curl --silent --show-error --fail --max-time 5 --cacert "$ca" \
        --resolve "$host:443:127.0.0.1" "https://$host$1"
}

smoke() {
    https /health | grep -q '"database":"readable"' &&
        https "/compare?$query" >"$tmp/response" &&
        grep -Fq -e '<h2>Ubuntu <span>22.04</span></h2>' -e '<h3>Ubuntu <span>22.04</span></h3>' "$tmp/response" &&
        grep -Fq -e '<h2>Python <span>3.11</span></h2>' -e '<h3>Python <span>3.11</span></h3>' "$tmp/response" &&
        grep -Fq -e '<h2>PostgreSQL <span>15</span></h2>' -e '<h3>PostgreSQL <span>15</span></h3>' "$tmp/response"
}

running_id() {
    local container
    container=$(compose "$1" ps --quiet web)
    test -n "$container"
    docker inspect --format '{{.Image}}' "$container"
}

start_web() {
    compose "$1" up -d --no-build --wait --wait-timeout 45 web
}

fingerprint() {
    python3 "$base/sqlite_tools.py" fingerprint "$db"
}

valid_version() {
    [[ $1 =~ ^[[:alnum:]._/+=-]{1,1024}$ && $1 != null && $1 != None ]]
}

deploy() {
    local prefix=$1 sha=$2 flavor=$3 hash=$4 image_id=$5 version=$6
    local image="sst-staging:$sha-$flavor" previous previous_id
    local started=$SECONDS failed_smoke=0 rollback_started
    [[ $sha =~ ^[a-f0-9]{40}$ && $hash =~ ^[a-f0-9]{64}$ && $image_id =~ ^sha256:[a-f0-9]{64}$ ]]
    [[ $flavor == good || $flavor == rollback ]]
    valid_version "$version"
    previous=$(cat "$active_file" 2>/dev/null || true)
    previous_id=
    if [[ -n $previous ]]; then
        previous_id=$(running_id "$previous")
    fi
    if [[ $flavor == rollback ]]; then
        test -n "$previous_id"
        test "$image_id" != "$previous_id"
    fi

    aws s3api get-object --bucket "$RELEASE_BUCKET" --key "$prefix/$sha/$hash.tar.gz" \
        --version-id "$version" "$tmp/image.tar" >/dev/null
    echo "$hash  $tmp/image.tar" | sha256sum --check --status
    docker load --input "$tmp/image.tar"
    test "$(docker image inspect --format '{{.Id}}' "$image")" = "$image_id"

    if start_web "$image" && [[ $(running_id "$image") == "$image_id" ]]; then
        if [[ $flavor == rollback ]]; then
            local status
            if status=$(curl --silent --show-error --max-time 5 --cacert "$ca" --output /dev/null \
                --write-out '%{http_code}' --resolve "$host:443:127.0.0.1" "https://$host/__staging_missing_smoke"); then
                [[ $status == 404 ]] && failed_smoke=1
            fi
        elif smoke; then
            printf '%s\n' "$image" >"$base/active-image.new"
            mv -- "$base/active-image.new" "$active_file"
            printf 'SST_DEPLOYED_IMAGE=%s\nSST_DEPLOY_SECONDS=%s\n' "$image_id" "$((SECONDS - started))"
            return
        fi
    fi

    if [[ -n $previous ]]; then
        rollback_started=$SECONDS
        start_web "$previous"
        test "$(running_id "$previous")" = "$previous_id"
        smoke
        if [[ $failed_smoke == 1 ]]; then
            printf 'SST_REJECTED_IMAGE=%s\nSST_ROLLED_BACK_IMAGE=%s\nSST_ROLLBACK_SECONDS=%s\n' \
                "$image_id" "$previous_id" "$((SECONDS - rollback_started))"
            return
        fi
    else
        compose "$image" stop web
    fi
    echo 'Release smoke failed.' >&2
    return 1
}

probe_timeout() {
    local image=$1 before
    before=$(fingerprint)
    compose "$image" run --rm --no-deps -e PYTHONPATH=/app \
        -v "$base/probe_timeout.py:/tmp/probe_timeout.py:ro" updater python /tmp/probe_timeout.py
    test "$(fingerprint)" = "$before"
    test "$(python3 "$base/sqlite_tools.py" failures "$db")" -eq 3
    smoke
    printf 'SST_TIMEOUT_SNAPSHOT=%s\n' "$before"
}

backup() {
    local proof hash key version
    proof=$(python3 "$base/sqlite_tools.py" backup "$db" "$tmp/database")
    hash=$(sha256sum "$tmp/database" | cut -d' ' -f1)
    key="backups/$hash.sqlite3"
    version=$(aws s3api put-object --bucket "$BACKUP_BUCKET" --key "$key" --body "$tmp/database" \
        --query VersionId --output text)
    valid_version "$version"
    printf 'SST_BACKUP_SHA=%s\nSST_BACKUP_VERSION=%s\nSST_BACKUP_SNAPSHOT=%s\n' "$hash" "$version" "$proof"
}

restore() {
    local image=$1 hash=$2 version=$3 expected=$4
    local prior="$data/.pre-restore-$BASHPID.sqlite3" started
    [[ $hash =~ ^[a-f0-9]{64}$ && $expected =~ ^[a-f0-9]{64}$ ]]
    valid_version "$version"
    aws s3api get-object --bucket "$BACKUP_BUCKET" --key "restore/$hash.sqlite3" \
        --version-id "$version" "$tmp/database" >/dev/null
    echo "$hash  $tmp/database" | sha256sum --check --status
    test "$(python3 "$base/sqlite_tools.py" fingerprint "$tmp/database")" = "$expected"
    started=$SECONDS
    compose "$image" stop web
    if [[ -e "$db-wal" || -e "$db-shm" ]]; then
        start_web "$image"
        echo 'SQLite WAL sidecars are still present after stopping the web.' >&2
        return 1
    fi
    if ! mv -- "$db" "$prior"; then
        start_web "$image"
        return 1
    fi
    if install -o 10001 -g 10001 -m 0640 "$tmp/database" "$db" &&
        start_web "$image" && [[ $(fingerprint) == "$expected" ]] && smoke; then
        rm -- "$prior"
        printf 'SST_RESTORED_SNAPSHOT=%s\nSST_RESTORE_SECONDS=%s\n' "$expected" "$((SECONDS - started))"
        return
    fi
    compose "$image" stop web
    mv -- "$prior" "$db"
    start_web "$image"
    smoke
    echo 'Restore smoke failed. The pre-rehearsal database was put back.' >&2
    return 1
}

action=$1
shift
case "$action" in
    deploy) deploy releases "$@" ;;
    deploy-scoped)
        [[ $# == 4 ]]
        deploy releases/staging "$1" good "$2" "$3" "$4"
        ;;
    refresh) compose "$(cat "$active_file")" run --rm --no-deps updater ;;
    timeout) probe_timeout "$(cat "$active_file")" ;;
    backup) backup ;;
    restore) restore "$(cat "$active_file")" "$@" ;;
    inspect)
        printf 'SST_ACTIVE_IMAGE=%s\nSST_ACTIVE_SNAPSHOT=%s\n' \
            "$(running_id "$(cat "$active_file")")" "$(fingerprint)"
        smoke
        ;;
    *) exit 2 ;;
esac
