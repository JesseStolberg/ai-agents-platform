"""Health check endpoint — used by load balancers and container orchestrators."""

from flask import Blueprint, jsonify

bp = Blueprint("health", __name__)


@bp.route("/health", methods=["GET"])
def check():
    """Return ``{"status": "ok"}`` when the server is reachable."""
    return jsonify({"status": "ok"})
