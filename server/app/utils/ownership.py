"""Ownership enforcement helper for resource routes."""

from flask import abort, g

from app.extensions import db


def get_owned_or_404(model, resource_id):
    """Return the *model* row with *resource_id* if it belongs to the current user.

    Returns 404 on both a missing row and an ownership mismatch — returning 403
    on a mismatch would leak the existence of another user's resource.
    """
    row = db.session.get(model, resource_id)
    if row is None or row.user_id != g.current_user.id:
        abort(404)
    return row
