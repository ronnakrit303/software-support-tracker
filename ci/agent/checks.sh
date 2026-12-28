#!/bin/sh
set -eu

# The trusted agent image supplies these commands and fixtures.
# Fail before checkout if deploy credentials have been attached to this agent.
assert_ci_credentials() {
    if env | cut -d= -f1 | grep -q '^AWS_' || [ -e "$HOME/.aws" ] || [ -S /var/run/docker.sock ]; then
        echo 'PR agent must not have AWS settings, AWS credential files, or the Docker socket.'
        exit 1
    fi
}

case "$1" in
    checkout)
        assert_ci_credentials
        git init -q
        git remote add origin https://github.com/ronnakrit303/software-support-tracker.git
        git fetch --no-tags origin "refs/pull/$PR_NUMBER/head:refs/remotes/origin/pr-head" refs/heads/main:refs/remotes/origin/main
        test "$(git rev-parse refs/remotes/origin/pr-head)" = "$HEAD_SHA"
        git checkout --detach "$HEAD_SHA"
        ;;
    ruff)
        /opt/ci-tools/bin/ruff check .
        ;;
    bandit)
        assert_ci_credentials
        /opt/ci-tools/bin/python -I /opt/pr-ci/bandit_report.py
        ;;
    pip-audit)
        if [ "$GATE_FIXTURE" = 'pip-audit' ]; then
            exec /opt/ci-tools/bin/pip-audit --progress-spinner off --no-deps --disable-pip -r /opt/pr-ci/pip-audit-fixture.txt
        fi
        target=$(mktemp -d)
        trap 'rm -rf -- "$target"' EXIT
        python -m pip install --disable-pip-version-check --only-binary=:all: --target "$target" -r requirements.txt -r requirements-dev.txt
        /opt/ci-tools/bin/pip-audit --progress-spinner off --path "$target"
        ;;
    gitleaks)
        if [ "$GATE_FIXTURE" = 'gitleaks' ]; then
            fixture=$(mktemp -d)
            trap 'rm -rf -- "$fixture"' EXIT
            printf 'CI_GATE_FIXTURE_%016d\n' 42 > "$fixture/marker.txt"
            gitleaks dir --no-banner --redact=100 --config /opt/pr-ci/gitleaks.toml "$fixture"
        else
            base=$(git merge-base origin/main HEAD)
            gitleaks git --no-banner --redact=100 --config /opt/pr-ci/gitleaks.toml --log-opts="$base..HEAD" .
        fi
        ;;
    terraform)
        assert_ci_credentials
        export TF_IN_AUTOMATION=1 TF_PLUGIN_CACHE_DIR="$HOME/terraform-plugin-cache"
        mkdir -p "$TF_PLUGIN_CACHE_DIR"
        terraform -chdir=infra fmt -check -recursive
        for directory in infra/modules/web_security_group infra/staging; do
            terraform -chdir="$directory" init -backend=false -input=false -lockfile=readonly
            terraform -chdir="$directory" validate -no-color
            terraform -chdir="$directory" test -no-color
        done
        ;;
    pytest)
        python -m venv .ci-venv
        .ci-venv/bin/python -m pip install --disable-pip-version-check --only-binary=:all: -r requirements-dev.txt
        .ci-venv/bin/python -m pytest -q
        ;;
    *)
        echo 'Unknown Jenkins check.'
        exit 2
        ;;
esac
