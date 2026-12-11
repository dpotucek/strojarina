FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app/src

WORKDIR /app

# Pin the DaPTools wheel version explicitly - upgrade by bumping this ARG
# and committing the matching wheel into ./wheels (no globs, no silent bumps).
ARG DAPTOOLS_VERSION=1.2.0

# Production dependencies + DaPTools from the versioned local wheel.
# openpyxl (dependency of daptools) is resolved from PyPI automatically.
COPY wheels/daptools-${DAPTOOLS_VERSION}-py3-none-any.whl /tmp/
COPY requirements-docker.txt /tmp/
RUN pip install --no-cache-dir -r /tmp/requirements-docker.txt \
        "file:///tmp/daptools-${DAPTOOLS_VERSION}-py3-none-any.whl" \
    && rm -f /tmp/daptools-*.whl

# Non-privileged runtime user
RUN adduser --system --uid 1000 --group app

# Only what the application needs at runtime - no tests, no dev tooling
COPY --chown=app:app src/ /app/src/
COPY --chown=app:app data/ /app/data/

USER app

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/api/options', timeout=3)" || exit 1

# Production WSGI server; the Flask dev server stays available only for local dev
CMD ["gunicorn", "--workers", "2", "--threads", "4", "--bind", "0.0.0.0:5000", "--access-logfile", "-", "flask_app:app"]
