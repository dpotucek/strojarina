"""Application factory for the strojarina web app."""

import os

from flask import Flask, send_from_directory

from app.api.division import bp as division_bp
from app.api.machining import bp as machining_bp
from app.api.mechanics import bp as mechanics_bp
from app.api.metrology import bp as metrology_bp
from app.api.mixtures import bp as mixtures_bp
from app.api.threads import bp as threads_bp
from app.pages import bp as pages_bp


# src/ directory - keeps template/static/data locations stable after the
# blueprint refactor (the package lives in src/app/, the assets in src/).
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def create_app():
    app = Flask(
        __name__,
        template_folder=os.path.join(_BASE_DIR, 'templates'),
        static_folder=os.path.join(_BASE_DIR, 'static'),
    )

    app.register_blueprint(pages_bp)
    app.register_blueprint(division_bp)
    app.register_blueprint(threads_bp)
    app.register_blueprint(machining_bp)
    app.register_blueprint(metrology_bp)
    app.register_blueprint(mechanics_bp)
    app.register_blueprint(mixtures_bp)

    @app.route('/static/data/<path:filename>')
    def serve_data_files(filename):
        """Serve files from data directory"""
        return send_from_directory(os.path.join(_BASE_DIR, '..', 'data'), filename)

    return app
