FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app/src

WORKDIR /app

# Production dependencies - all from PyPI, versions pinned explicitly in
# requirements-docker.txt (including daptools). No vendored wheels needed.
COPY requirements-docker.txt /tmp/
RUN pip install --no-cache-dir -r /tmp/requirements-docker.txt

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
CMD ["gunicorn", "--workers", "2", "--threads", "4", \
     "--timeout", "60", "--graceful-timeout", "30", \
     "--keep-alive", "5", \
     "--max-requests", "1000", "--max-requests-jitter", "100", \
     "--bind", "0.0.0.0:5000", "--access-logfile", "-", \
     "flask_app:app"]
