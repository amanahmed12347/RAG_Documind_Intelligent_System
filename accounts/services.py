"""Authentication business logic."""

from django.contrib.auth.hashers import check_password, make_password

from accounts import repository
from accounts.jwt import generate_token
from config.exceptions import BadRequest


def _auth_response(user):
    email = user["email"]
    name = user.get("name") or email.split("@")[0]
    return {
        "token": generate_token(email),
        "email": email,
        "name": name,
    }


def signup(data):
    email = data["email"].strip().lower()
    name = data["name"].strip()

    if repository.exists_by_email(email):
        raise BadRequest("Email already registered")

    try:
        user = repository.create_user(email, name, make_password(data["password"]))
    except ValueError as exc:
        raise BadRequest(str(exc)) from exc

    return _auth_response(user)


def login(data):
    email = data["email"].strip().lower()
    user = repository.find_by_email(email)

    if not user or not check_password(data["password"], user.get("password", "")):
        raise BadRequest("Invalid email or password")

    return _auth_response(user)
