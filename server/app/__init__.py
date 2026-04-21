"""Flask application factory."""

import os

from flask import Flask

from app.config import DevelopmentConfig, ProductionConfig, TestingConfig
from app.extensions import db, ma, migrate

CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def create_app(config_class=None):
    """Build and configure a Flask application instance."""
    app = Flask(__name__)

    if config_class is None:
        # passes Development config by default, fails on invalid value
        env = os.environ.get("FLASK_ENV", "development")
        try:
            config_class = CONFIG_MAP[env]
        except KeyError:
            raise RuntimeError(f"Invalid FLASK_ENV={env!r}. Must be one of: {list(CONFIG_MAP)}")

    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    ma.init_app(app)

    from app.cli import register_cli

    register_cli(app)

    from app.utils.errors import register_error_handlers

    register_error_handlers(app)

    from app import models  # noqa: F401
    from app.api import register_api_blueprints

    register_api_blueprints(app)

    app.logger.info("App created with config: %s", config_class.__name__)
    return app
