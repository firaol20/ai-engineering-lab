from dataclasses import dataclass
import hmac
import os
from typing import Dict, Optional

from dotenv import load_dotenv
from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader

load_dotenv()

DEFAULT_TIER = "free"
VALID_TIERS = {"free", "pro"}

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


@dataclass(frozen=True)
class APIKeyInfo:
    """Represents a validated API key and its associated usage tier."""

    key: str
    tier: str = DEFAULT_TIER


def parse_api_keys(raw_keys: str) -> Dict[str, str]:
    """Parse a comma-separated API_KEYS string into a {key: tier} mapping.

    Supports both `key:tier` (e.g. `dev-free:free,dev-pro:pro`) and plain `key`
    entries (which default to the `free` tier).
    """
    parsed: Dict[str, str] = {}
    if not raw_keys:
        return parsed

    for entry in raw_keys.split(","):
        item = entry.strip()
        if not item:
            continue

        if ":" in item:
            key_part, tier_part = item.split(":", 1)
            key = key_part.strip()
            tier = tier_part.strip().lower() or DEFAULT_TIER
            if tier not in VALID_TIERS:
                tier = DEFAULT_TIER
        else:
            key = item
            tier = DEFAULT_TIER

        if key:
            parsed[key] = tier

    return parsed


class APIKeyStore:
    """In-memory store for configured API keys and their tiers."""

    def __init__(self, keys: Optional[Dict[str, str]] = None) -> None:
        self._keys: Dict[str, str] = dict(keys) if keys is not None else {}

    @classmethod
    def from_env(cls, env_var: str = "API_KEYS") -> "APIKeyStore":
        raw_keys = os.getenv(env_var, "")
        return cls(parse_api_keys(raw_keys))

    def is_configured(self) -> bool:
        return len(self._keys) > 0

    def validate(self, provided_key: str) -> Optional[APIKeyInfo]:
        """Validate a provided API key using constant-time comparison."""
        matched_info: Optional[APIKeyInfo] = None
        for stored_key, tier in self._keys.items():
            if hmac.compare_digest(provided_key, stored_key):
                matched_info = APIKeyInfo(key=stored_key, tier=tier)
        return matched_info


api_key_store = APIKeyStore.from_env()


def get_api_key_store() -> APIKeyStore:
    """FastAPI dependency returning the active APIKeyStore."""
    return api_key_store


def verify_api_key(
    api_key: Optional[str] = Security(api_key_header),
    store: APIKeyStore = Depends(get_api_key_store),
) -> APIKeyInfo:
    """Validate the X-API-Key header and return the matching APIKeyInfo."""
    if not store.is_configured():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="API authentication is not configured.",
        )

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key.",
        )

    key_info = store.validate(api_key)
    if key_info is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key.",
        )

    return key_info
