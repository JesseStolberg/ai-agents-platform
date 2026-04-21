"""Gmail API client with transparent OAuth token refresh.

Public functions accept an ``Integration`` instance and return parsed JSON.
Token refresh is handled automatically: on a 401 response the access token is
refreshed and the request is retried once.  If the refresh token itself is
invalid (revoked or expired), ``RefreshFailedError`` is raised so the caller
can mark the integration as needing reconnection.
"""

import requests
from authlib.integrations.base_client import OAuthError
from sqlalchemy.orm.attributes import flag_modified

from app.extensions import db
from app.services.oauth.google import refresh_access_token


class RefreshFailedError(Exception):
    """Raised when the refresh token is permanently invalid (revoked or expired).

    The integration should be marked as ``"error"`` status and the user
    prompted to reconnect.
    """

    pass


def _call(integration, method: str, url: str, **kwargs) -> dict:
    """Make an authenticated request to the Gmail API and return parsed JSON.

    On a 401 response, refreshes the access token, persists the updated
    credentials, and retries the request once.  Raises ``RefreshFailedError``
    if Google rejects the refresh token with ``invalid_grant``.
    """
    headers = {
        **kwargs.pop("headers", {}),
        "Authorization": f"Bearer {integration.credentials['access_token']}",
    }
    response = requests.request(method, url, headers=headers, **kwargs)

    if response.status_code == 401:
        try:
            tokens = refresh_access_token(integration.credentials["refresh_token"])
            integration.credentials["access_token"] = tokens["access_token"]
            integration.credentials["refresh_token"] = tokens["refresh_token"]
            # Explicitly flag the JSONB column as dirty so SQLAlchemy flushes it.
            flag_modified(integration, "credentials")
            db.session.commit()
            headers["Authorization"] = f"Bearer {integration.credentials['access_token']}"
            response = requests.request(method, url, headers=headers, **kwargs)
        except OAuthError as e:
            if e.error == "invalid_grant":
                raise RefreshFailedError(e.error) from e
            raise

    response.raise_for_status()
    return response.json()


def get_profile(integration) -> dict:
    """Return the Gmail profile for the connected account.

    Response fields: ``emailAddress``, ``messagesTotal``, ``threadsTotal``,
    ``historyId``.
    """
    return _call(
        integration,
        "GET",
        "https://gmail.googleapis.com/gmail/v1/users/me/profile",
    )
