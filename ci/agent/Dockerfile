FROM python:3.13-slim-bookworm AS python-runtime
FROM hashicorp/terraform:1.14.3 AS terraform-runtime
FROM ghcr.io/gitleaks/gitleaks:v8.30.1 AS gitleaks-runtime

FROM jenkins/ssh-agent:jdk21
USER root

COPY --from=python-runtime /usr/local/ /usr/local/
COPY --from=terraform-runtime /bin/terraform /usr/local/bin/terraform
COPY --from=gitleaks-runtime /usr/bin/gitleaks /usr/local/bin/gitleaks

RUN python --version && git --version && terraform version && gitleaks version \
    && python -m venv /opt/ci-tools \
    && /opt/ci-tools/bin/pip install --disable-pip-version-check --no-cache-dir \
        ruff==0.17.8 pip-audit==2.10.1 bandit==1.9.4

COPY --chmod=0555 checks.sh /opt/pr-ci/checks.sh
COPY gitleaks.toml pip-audit-fixture.txt bandit_report.py bandit-fixture.py.txt /opt/pr-ci/
