"""Field-level symmetric encryption using Fernet.

Keys are read from the ``ENCRYPTION_KEYS`` environment variable as a
comma-separated list of base64-encoded Fernet keys.  Multiple keys enable
zero-downtime key rotation: the first key encrypts new values while all keys
can decrypt existing ones (via ``MultiFernet``)."""

import os

from cryptography.fernet import Fernet, MultiFernet

_keys = [k.strip() for k in os.environ["ENCRYPTION_KEYS"].split(",") if k.strip()]
if not _keys:
    raise ValueError("ENCRYPTION_KEYS env var is empty — at least one Fernet key is required")
_fernet = MultiFernet([Fernet(k) for k in _keys])


def encrypt_value(plaintext: str) -> str:
    """Encrypt *plaintext* and return a base64-encoded Fernet token."""
    return _fernet.encrypt(plaintext.encode()).decode()


def decrypt_value(ciphertext: str) -> str:
    """Decrypt a Fernet token and return the original plaintext."""
    return _fernet.decrypt(ciphertext.encode()).decode()
