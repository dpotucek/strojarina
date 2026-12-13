#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compatibility entrypoint for the strojarina web app.

The application itself lives in the `app` package (blueprints per feature
domain). This module keeps the historical `from flask_app import app`
interface used by tests, the Docker image and dev workflows.
"""

import os

from app import create_app

app = create_app()

if __name__ == '__main__':
    # Dev entrypoint only. In production the app runs under gunicorn
    # (see Dockerfile CMD) and FLASK_DEBUG must never be enabled there.
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=str(os.environ.get('FLASK_DEBUG', '0')).lower() in ('1', 'true', 'yes'),
    )
