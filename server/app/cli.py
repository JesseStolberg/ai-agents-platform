"""Flask CLI command groups: ``flask user`` and ``flask keys``.

Usage examples::

    flask user delete user@example.com
    flask keys generate fernet
    flask keys generate secret
"""

import secrets

import click
from cryptography.fernet import Fernet
from sqlalchemy import select

from app.extensions import db
from app.models.user import User

# Map key-type names to their generator callables.
_generators = {
    "fernet": lambda: Fernet.generate_key().decode(),
    "secret": lambda: secrets.token_urlsafe(32),
}


def register_cli(app):
    """Register all CLI groups on *app*."""

    @app.cli.group()
    def user():
        """User management commands."""
        pass

    @user.command("delete")
    @click.argument("email")
    @click.option("--yes", is_flag=True, help="Skip confirmation prompt.")
    def user_delete(email, yes):
        """Delete a user by EMAIL."""
        row = db.session.scalar(select(User).filter_by(email=email))
        if row is None:
            click.echo(f"No user found with email: {email}")
            return
        if not yes:
            click.confirm(f"Delete {row.email} (id={row.id})?", abort=True)
        db.session.delete(row)
        db.session.commit()
        click.echo(f"Deleted user: {row.email}")

    @app.cli.group()
    def keys():
        """Generate secret keys. Supports: fernet, secret."""
        pass

    @keys.command("generate")
    @click.argument("name", type=click.Choice(list(_generators)))
    def generate_secret(name):
        """Print a new key of type NAME to stdout."""
        click.echo(_generators[name]())
