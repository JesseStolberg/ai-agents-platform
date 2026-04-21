"""Custom SQLAlchemy column type for selective field-level encryption in JSONB.

Usage::

    credentials = db.Column(
        EncryptedJSON(encrypted_keys=["access_token", "refresh_token"])
    )

Specified keys are encrypted before being written to the database and
decrypted transparently when rows are read back.  Unspecified keys are stored
as plain JSON.
"""

from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import TypeDecorator

from app.utils.crypto import decrypt_value, encrypt_value


class EncryptedJSON(TypeDecorator):
    """JSONB column type that encrypts a configurable subset of keys at rest."""

    impl = JSONB
    cache_ok = True

    def __init__(self, encrypted_keys: list[str], *args, **kwargs):
        """*encrypted_keys* — list of dict keys whose values will be encrypted."""
        self.encrypted_keys = encrypted_keys
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        """Encrypt specified keys before writing to the database."""
        if value is None:
            return None
        result = dict(value)
        for key in self.encrypted_keys:
            if key in result and result[key] is not None:
                result[key] = encrypt_value(result[key])
        return result

    def process_result_value(self, value, dialect):
        """Decrypt specified keys after reading from the database."""
        if value is None:
            return None
        result = dict(value)
        for key in self.encrypted_keys:
            if key in result and result[key] is not None:
                result[key] = decrypt_value(result[key])
        return result
