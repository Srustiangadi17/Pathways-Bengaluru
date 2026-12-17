"""Flask application factory and entry point for Pathways Bengaluru."""

from __future__ import annotations

import logging
import os
import sys

from flask import Flask, jsonify, request

from config import Config
from extensions import cors, limiter
from models import db, migrate
from routes import register_blueprints
from services.opportunity_service import seed_opportunities_if_empty


def _configure_logging(app: Flask) -> None:
    """Configure structured logging without exposing sensitive environment values."""
    level = logging.DEBUG if app.debug else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def create_app(config_class: type[Config] = Config) -> Flask:
    """Create and configure the Pathways Bengaluru Flask application."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    _configure_logging(app)

    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config.get("CORS_ALLOWED_ORIGINS", [])}},
    )
    limiter.init_app(app)

    register_blueprints(app)
    _register_error_handlers(app)

    is_flask_db_cmd = "db" in sys.argv
    if not is_flask_db_cmd and os.getenv("SKIP_AUTO_CREATE_ALL") != "1":
        with app.app_context():
            db.create_all()
            seed_opportunities_if_empty()

    return app


def _register_error_handlers(app: Flask) -> None:
    """Return safe, consistent JSON errors for API routes."""

    @app.errorhandler(404)
    def handle_not_found(err):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Endpoint not found."}), 404
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(429)
    def handle_rate_limit(err):
        return (
            jsonify(
                {
                    "error": "Too many requests. Please wait a moment and try again.",
                    "error_code": "RATE_LIMIT_EXCEEDED",
                }
            ),
            429,
        )

    @app.errorhandler(500)
    def handle_internal_error(err):
        app.logger.exception("Unhandled server error on %s", request.path)
        return jsonify({"error": "An internal server error occurred."}), 500


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug_mode = os.getenv("FLASK_ENV", "development").lower() == "development"
    app.run(host="0.0.0.0", port=port, debug=debug_mode)
