"""Integration model — represents a connected third-party service for a user.

Each user may have at most one integration per type (enforced by the unique
constraint on ``user_id`` + ``type``).  OAuth tokens inside ``credentials``
are encrypted at rest via the ``EncryptedJSON`` column type.

TODO: add an ``updated_at`` column to support proactive token refresh before
      access tokens expire.
"""

import uuid

from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID

from app.extensions import db
from app.models.types import EncryptedJSON


class Integration(db.Model):
    """A third-party service connected to a user account via OAuth."""

    __tablename__ = "integrations"

    __table_args__ = (
        # One integration per service per user.
        UniqueConstraint("user_id", "type", name="uq_integrations_user_id_type"),
        CheckConstraint(
            "status IN ('active', 'disconnected', 'error')",
            name="ck_integrations_status",
        ),
    )

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, server_default=db.func.now())
    # access_token and refresh_token are encrypted at the column boundary.
    credentials = db.Column(
        EncryptedJSON(encrypted_keys=["access_token", "refresh_token"]), nullable=False
    )
    type = db.Column(db.String(32), nullable=False)
    status = db.Column(db.String(16), nullable=False, server_default="active")
