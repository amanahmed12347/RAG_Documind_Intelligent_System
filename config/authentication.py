"""JWT authentication for the stateless JSON API."""

import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed


class AuthenticatedUser:
    """Minimal user object understood by DRF permissions and views."""

    is_authenticated = True
    is_anonymous = False

    def __init__(self, email):
        self.email = email
        self.username = email

    def get_username(self):
        return self.email

    def __str__(self):
        return self.email


class JwtAuthentication(BaseAuthentication):
    keyword = "Bearer"

    def authenticate(self, request):
        parts = get_authorization_header(request).split()
        if not parts:
            return None

        if parts[0].lower() != self.keyword.lower().encode():
            return None

        if len(parts) != 2:
            raise AuthenticationFailed("Invalid Authorization header")

        try:
            token = parts[1].decode()
        except UnicodeDecodeError as exc:
            raise AuthenticationFailed("Invalid Authorization header") from exc

        try:
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        except jwt.ExpiredSignatureError as exc:
            raise AuthenticationFailed("Token has expired") from exc
        except jwt.InvalidTokenError as exc:
            raise AuthenticationFailed("Invalid token") from exc

        email = payload.get("sub")
        if not email:
            raise AuthenticationFailed("Invalid token payload")

        return AuthenticatedUser(email), token

    def authenticate_header(self, request):
        return self.keyword
