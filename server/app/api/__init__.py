"""Register all API blueprints with the Flask application."""

from app.api.auth import bp as auth_bp
from app.api.health import bp as health_bp
from app.api.integrations import bp as integrations_bp
from app.web import bp as web_bp


def register_api_blueprints(app):
    """Mount every API blueprint under ``/api``."""
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(integrations_bp, url_prefix="/api/integrations")
    app.register_blueprint(web_bp)
