"""Authentication helpers: session guard decorator, password hashing."""

from functools import wraps

from bcrypt import checkpw, gensalt, hashpw
from flask import g, session

from app.extensions import db
from app.models.user import User


class AuthenticationError(Exception):
    """Raised when a request cannot be associated with an authenticated user."""

    pass


def require_auth(f):
    """Decorator that enforces an active session on the wrapped route.

    Loads the session user into ``g.current_user`` so handlers don't need to
    repeat the lookup. Raises ``AuthenticationError`` (→ 401) if the session
    cookie is absent or references a deleted user.
    """

    @wraps(f)
    def wrapper(*args, **kwargs):
        user_id = session.get("user_id")
        if user_id is None:
            raise AuthenticationError("Authentication required")
        user = db.session.get(User, user_id)
        if user is None:
            # Session cookie references a user that no longer exists.
            raise AuthenticationError("Authentication required")
        g.current_user = user
        return f(*args, **kwargs)

    return wrapper


def hash_password(plaintext: str) -> str:
    """Return a bcrypt hash of *plaintext* using cost factor 12."""
    return hashpw(plaintext.encode(), gensalt()).decode()


def verify_password(plaintext: str, hashed: str) -> bool:
    """Return True if *plaintext* matches *hashed*, False otherwise.

    Raises ``ValueError`` if *hashed* is not a valid bcrypt hash.
    """
    return checkpw(plaintext.encode(), hashed.encode())
