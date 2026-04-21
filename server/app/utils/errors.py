"""Global JSON error handlers.

Every error response follows the envelope::

    {"error": "<snake_case_key>", "message": "<human readable>"}

Validation errors additionally include a ``"details"`` field with per-field
messages from Marshmallow.
"""

from flask import jsonify, request
from marshmallow import ValidationError
from werkzeug.exceptions import HTTPException

from app.utils.auth import AuthenticationError


def register_error_handlers(app):
    """Attach all error handlers to *app*."""

    @app.errorhandler(AuthenticationError)
    def handle_authentication_error(e):
        app.logger.info("Authentication failed")
        return jsonify(
            {"error": "authentication_required",
             "message": "Authentication required"}
        ), 401

    @app.errorhandler(ValidationError)
    def handle_validation_error(e):
        app.logger.info("Validation failed: %s", e.messages)
        return jsonify(
            {
                "error": "validation_failed",
                "message": "Invalid input",
                "details": e.messages,
            }
        ), 400

    @app.errorhandler(HTTPException)
    def handle_http_exception(e):
        app.logger.info("HTTP %s on %s: %s", e.code, request.path, e.description)
        return jsonify(
            {
                "error": e.name.lower().replace(" ", "_"),
                "message": e.description,
            }
        ), e.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(e):
        app.logger.exception("unexpected error")
        return jsonify({"error": "internal_error",
                        "message": "An unexpected error occurred"}), 500
