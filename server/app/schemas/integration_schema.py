"""Marshmallow schema for serializing Integration records.

All fields are dump-only — this schema is never used to deserialize input.
Credentials and user_id are intentionally excluded from the output.
"""

from marshmallow import Schema, fields


class IntegrationSchema(Schema):
    """Safe public representation of an Integration — no credentials exposed."""

    id = fields.UUID(dump_only=True)
    type = fields.String(dump_only=True)
    status = fields.String(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
