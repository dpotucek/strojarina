# Maintenance tasks.
# Since the PyPI migration daptools is installed from PyPI (pinned in
# requirements-docker.txt and requirements-dev.txt); no local wheel
# management is needed. To upgrade: bump the daptools version in both
# requirements files, commit, push - CI builds and Watchtower deploys.

.PHONY: dev-install tests lint

# Local development setup (fresh venv)
dev-install:
	.venv/bin/pip install -r requirements-dev.txt -r requirements-docker.txt

tests:
	.venv/bin/python -m pytest tests

lint:
	.venv/bin/ruff check src/ tests/
