from functools import lru_cache

from cryptography.fernet import Fernet

from app.config import get_settings

settings = get_settings()


@lru_cache
def _get_fernet() -> Fernet:
    key = settings.token_encryption_key
    if not key:
        # Dev-only fallback so the app boots without a configured key.
        # Never use this in a real deployment - tokens won't decrypt across restarts.
        key = Fernet.generate_key().decode()
    return Fernet(key.encode() if isinstance(key, str) else key)


def encrypt_token(raw_token: str) -> str:
    return _get_fernet().encrypt(raw_token.encode()).decode()


def decrypt_token(encrypted_token: str) -> str:
    return _get_fernet().decrypt(encrypted_token.encode()).decode()
