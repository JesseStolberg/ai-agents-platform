"""Flask configuration classes.

All sensitive values are read from environment variables at import time so that
a missing variable raises immediately rather than at first use.
"""

import os


class Config:
    """Base configuration — values shared across all environments."""

    SECRET_KEY = os.environ["SECRET_KEY"]
    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    REDIS_URL = os.environ["REDIS_URL"]
    ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
    OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
    GOOGLE_CLIENT_ID = os.environ["GOOGLE_CLIENT_ID"]
    GOOGLE_CLIENT_SECRET = os.environ["GOOGLE_CLIENT_SECRET"]
    GOOGLE_OAUTH_REDIRECT_URI = os.environ["GOOGLE_OAUTH_REDIRECT_URI"]


class DevelopmentConfig(Config):
    """Local development — enables Flask debug mode and the interactive debugger."""

    DEBUG = True


class ProductionConfig(Config):
    """Production — debug mode off, all secrets required."""

    DEBUG = False


class TestingConfig(Config):
    """Test suite — enables Flask test client helpers."""

    TESTING = True
