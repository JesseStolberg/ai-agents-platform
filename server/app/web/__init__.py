"""Dev-only web routes."""

from flask import Blueprint, abort, current_app, render_template

bp = Blueprint("web", __name__)


@bp.route("/dev")
def dev_console():
    if not current_app.debug:
        abort(404)
    return render_template("dev.html")
