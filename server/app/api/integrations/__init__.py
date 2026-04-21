"""Integration CRUD endpoints and connection test.

Routes
------
GET  /api/integrations          — list all integrations for the current user
GET  /api/integrations/<id>     — fetch a single integration
DELETE /api/integrations/<id>   — remove an integration
POST /api/integrations/<id>/test — verify the integration is still working
"""

from flask import Blueprint, g
from sqlalchemy import select

from app.extensions import db
from app.models.integration import Integration
from app.schemas.integration_schema import IntegrationSchema
from app.services.integrations.gmail import RefreshFailedError, get_profile
from app.utils.auth import require_auth
from app.utils.ownership import get_owned_or_404

bp = Blueprint("integrations", __name__)


@bp.route("", methods=["GET"])
@require_auth
def get_integrations():
    """Return all integrations belonging to the current user."""
    integrations = db.session.scalars(
        select(Integration).filter_by(user_id=g.current_user.id)
    ).all()
    return IntegrationSchema(many=True).dump(integrations), 200


@bp.route("/<uuid:id>", methods=["GET"])
@require_auth
def get_integration(id):
    """Return a single integration by ID (404 if not owned by current user)."""
    return IntegrationSchema().dump(get_owned_or_404(Integration, id)), 200


@bp.route("/<uuid:id>", methods=["DELETE"])
@require_auth
def delete_integration(id):
    """Permanently delete an integration and its stored credentials."""
    db.session.delete(get_owned_or_404(Integration, id))
    db.session.commit()
    return "", 204


@bp.route("/<uuid:id>/test", methods=["POST"])
@require_auth
def test_integration(id):
    """Call the integration's API to confirm it is still active.

    Returns ``{"status": "ok", "email": "..."}`` on success (200), or marks
    the integration as ``"error"`` and returns 502 if the refresh token has
    been revoked.
    """
    integration = get_owned_or_404(Integration, id)
    try:
        profile = get_profile(integration)
    except RefreshFailedError:
        integration.status = "error"
        db.session.commit()
        return {"error": "refresh_failed", "message": "Integration needs to be reconnected."}, 502
    return {"status": "ok", "email": profile["emailAddress"]}, 200


# Provider-specific route modules must be imported after the blueprint is
# defined so they can attach their routes to it.
from app.api.integrations import gmail  # noqa: E402, F401
