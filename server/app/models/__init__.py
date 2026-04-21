"""Import all models so Alembic can discover them for migrations."""

from app.models.integration import Integration  # noqa: F401
from app.models.user import User  # noqa: F401
