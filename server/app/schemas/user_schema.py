"""Marshmallow schemas for user registration and login."""

from marshmallow import Schema, ValidationError, fields


def validate_password_length(value: str) -> None:
    """Reject passwords shorter than 8 bytes or longer than 72 bytes.

    The 72-byte upper bound matches bcrypt's effective input limit — bytes
    beyond that position are silently ignored, which could weaken security.
    """
    byte_length = len(value.encode())
    if byte_length < 8:
        raise ValidationError("Password is too short (minimum 8 characters).")
    if byte_length > 72:
        raise ValidationError("Password is too long (maximum 72 characters).")


class UserSchema(Schema):
    """Serialize a User for API responses; deserialize registration input."""

    id = fields.UUID(dump_only=True)
    email = fields.Email(required=True)
    # load_only — never included in serialized responses.
    password = fields.String(required=True, load_only=True, validate=validate_password_length)
    created_at = fields.DateTime(dump_only=True)


class LoginSchema(Schema):
    """Deserialize login credentials — no password-strength rules on login."""

    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True)
