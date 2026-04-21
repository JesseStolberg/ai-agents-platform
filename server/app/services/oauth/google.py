"""Google OAuth 2.0 helpers: consent URL, token exchange, and token refresh.

All functions read OAuth credentials from the Flask app config, so they must
be called within an application context.
"""

from authlib.integrations.requests_client import OAuth2Session
from flask import current_app

AUTH_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
GMAIL_MODIFY_SCOPE = "https://www.googleapis.com/auth/gmail.modify"


class MissingRefreshTokenError(Exception):
    """Raised when Google's token response does not include a refresh token.

    This typically means the user has already granted access and the app did
    not force a new consent screen.  The fix is to revoke access and retry.
    """

    pass


def _session() -> OAuth2Session:
    """Return an OAuth2Session configured with app credentials."""
    return OAuth2Session(
        current_app.config["GOOGLE_CLIENT_ID"],
        current_app.config["GOOGLE_CLIENT_SECRET"],
        scope=GMAIL_MODIFY_SCOPE,
        redirect_uri=current_app.config["GOOGLE_OAUTH_REDIRECT_URI"],
    )


def build_consent_url(state: str) -> str:
    """Return the Google consent page URL for the Gmail modify scope.

    ``access_type=offline`` requests a refresh token.  ``prompt=consent``
    forces the consent screen even for returning users, ensuring a new
    refresh token is always issued.
    """
    session = _session()
    url, _ = session.create_authorization_url(
        AUTH_ENDPOINT,
        state=state,
        access_type="offline",
        prompt="consent",
    )
    return url


def exchange_code_for_tokens(code: str) -> dict:
    """Exchange an authorization *code* for an access + refresh token pair.

    Raises ``MissingRefreshTokenError`` if Google omits the refresh token,
    which happens when ``prompt=consent`` was not honoured.
    """
    session = _session()
    tokens = session.fetch_token(
        TOKEN_ENDPOINT,
        code=code,
        grant_type="authorization_code",
    )
    if "refresh_token" not in tokens:
        raise MissingRefreshTokenError()
    return tokens


def refresh_access_token(refresh_token: str) -> dict:
    """Use *refresh_token* to obtain a fresh access token.

    Google sometimes omits the refresh token from the refresh response; if so,
    the original token is re-injected to keep the credentials dict complete.
    """
    session = _session()
    tokens = session.refresh_token(TOKEN_ENDPOINT, refresh_token=refresh_token)
    if "refresh_token" not in tokens:
        tokens["refresh_token"] = refresh_token
    return tokens
