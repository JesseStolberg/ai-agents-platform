"""Gmail OAuth routes: initiate the consent flow and handle the callback."""

from secrets import compare_digest, token_urlsafe

from flask import g, jsonify, request, session

from app.api.integrations import bp
from app.extensions import db
from app.models.integration import Integration
from app.services.oauth.google import (
    MissingRefreshTokenError,
    build_consent_url,
    exchange_code_for_tokens,
)
from app.utils.auth import require_auth


@bp.route("/gmail/connect", methods=["POST"])
@require_auth
def connect():
    """Generate a Google OAuth consent URL and stash CSRF state in the session.

    Returns ``{"auth_url": "https://accounts.google.com/..."}`` (200).
    The client should redirect the user to that URL.
    """
    state = token_urlsafe(32)
    session["oauth_state"] = state
    session["oauth_user_id"] = str(g.current_user.id)
    return jsonify({"auth_url": build_consent_url(state)}), 200


@bp.route("/gmail/callback", methods=["GET"])
def callback():
    """Handle the redirect from Google after the user grants consent.

    Validates the CSRF state, exchanges the authorization code for tokens,
    and persists a new Integration row.  Returns ``{"integration_id": "..."}``
    (201) on success.
    """
    code = request.args.get("code")
    state = request.args.get("state")
    if code is None or state is None:
        return jsonify(
            {
                "error": "missing_oauth_params",
                "message": "Missing required OAuth parameters.",
            }
        ), 400

    oauth_state = session.pop("oauth_state", None)
    oauth_user_id = session.pop("oauth_user_id", None)
    if oauth_state is None or oauth_user_id is None:
        return jsonify(
            {
                "error": "no_pending_oauth_flow",
                "message": "No OAuth flow in progress. Please restart the connection.",
            }
        ), 400

    if not compare_digest(state, oauth_state):
        return jsonify(
            {
                "error": "state_mismatch",
                "message": "OAuth state parameter is invalid. Please restart the connection.",
            }
        ), 400

    try:
        tokens = exchange_code_for_tokens(code)
    except MissingRefreshTokenError:
        return jsonify(
            {
                "error": "refresh_token_missing",
                "message": "Revoke app access at myaccount.google.com/permissions and retry.",
            }
        ), 400

    integration = Integration(
        user_id=oauth_user_id,
        type="gmail",
        credentials=tokens,
        status="active",
    )
    db.session.add(integration)
    db.session.commit()
    return jsonify({"integration_id": str(integration.id)}), 201
