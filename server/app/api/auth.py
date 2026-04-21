"""Authentication endpoints: register, login, logout."""

from flask import Blueprint, current_app, request, session
from marshmallow import ValidationError
from sqlalchemy import select

from app.extensions import db
from app.models.user import User
from app.schemas.user_schema import LoginSchema, UserSchema
from app.utils.auth import AuthenticationError, hash_password, verify_password

# Pre-computed hash used to keep login timing consistent for unknown emails,
# preventing user enumeration via response-time differences.
_DUMMY_HASH = hash_password("This-hash-equalises-timing-for-check-password")

bp = Blueprint("auth", __name__)


@bp.route("/register", methods=["POST"])
def register():
    """Create a new user account and open a session.

    Returns the serialized user on success (201).  Raises a validation error
    (400) if the email is already registered.
    """
    data = UserSchema().load(request.json)
    if db.session.scalar(select(User).filter_by(email=data["email"])) is not None:
        raise ValidationError({"email": ["Email already registered."]})
    user = User(email=data["email"], password_hash=hash_password(data["password"]))
    db.session.add(user)
    db.session.commit()
    session["user_id"] = user.id
    return UserSchema().dump(user), 201


@bp.route("/login", methods=["POST"])
def login():
    """Verify credentials and open a session.

    Returns the serialized user on success (200).  Always raises
    ``AuthenticationError`` (401) on failure — the message intentionally does
    not distinguish between wrong email and wrong password.
    """
    auth_error = AuthenticationError("Invalid email or password.")
    data = LoginSchema().load(request.json)
    user = db.session.scalar(select(User).filter_by(email=data["email"]))
    if user is None:
        # Run a dummy check so unknown-email and wrong-password take similar time.
        verify_password("x", _DUMMY_HASH)
        raise auth_error
    try:
        password_ok = verify_password(data["password"], user.password_hash)
    except ValueError:
        current_app.logger.warning(
            "Corrupt password hash for user_id=%s prefix=%r",
            user.id,
            user.password_hash[:4] if user.password_hash else None,
        )
        raise auth_error
    if not password_ok:
        raise auth_error
    session["user_id"] = user.id
    return UserSchema().dump(user), 200


@bp.route("/logout", methods=["POST"])
def logout():
    """Clear the current session."""
    session.clear()
    return {"status": "ok"}, 200
