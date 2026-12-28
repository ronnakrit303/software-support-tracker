FROM python:3.13-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SUPPORT_TRACKER_DB=/data/lifecycle.sqlite3

WORKDIR /app

COPY requirements.txt .
# The app runs with installed wheels and does not need pip or its vendored libraries at runtime.
RUN python -m pip install --disable-pip-version-check --no-cache-dir -r requirements.txt \
    && python -m pip check \
    && python -m pip uninstall --yes pip

RUN groupadd --gid 10001 tracker \
    && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin tracker \
    && install -d -o 10001 -g 10001 -m 0750 /data

COPY support_tracker/ support_tracker/

USER 10001:10001
EXPOSE 8000

CMD ["python", "-m", "uvicorn", "support_tracker.web:app", "--host", "0.0.0.0", "--port", "8000"]
