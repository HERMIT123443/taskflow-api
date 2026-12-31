import os

from slowapi import Limiter
from slowapi.util import get_remote_address


def create_limiter():
    storage_uri = os.getenv(
        "RATELIMIT_STORAGE_URI",
        "memory://",
    )

    enabled = os.getenv(
        "RATELIMIT_ENABLED",
        "true",
    ).lower() in {"true", "1", "yes"}

    return Limiter(
        key_func=get_remote_address,
        storage_uri=storage_uri,
        strategy="fixed-window",
        enabled=enabled,
    )


limiter = create_limiter()
