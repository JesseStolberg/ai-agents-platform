"""User model — represents a registered platform account."""

import uuid

from sqlalchemy.dialects.postgresql import UUID

from app.extensions import db


class User(db.Model):
    """A registered user, identified by email with a bcrypt password hash."""

    __tablename__ = "users"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, server_default=db.func.now())

    def __repr__(self):
        return f"<User {self.email}>"
