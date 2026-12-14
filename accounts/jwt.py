"""JWT token helpers."""

from datetime import datetime, timedelta, timezone

import jwt
from django.conf import settings


def generate_token(email):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": email,
        "iat": now,
        "exp": now + timedelta(milliseconds=settings.JWT_EXPIRATION_MS),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")
