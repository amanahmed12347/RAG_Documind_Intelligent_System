"""MongoDB access for user accounts."""

from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from config.mongo import users


def find_by_email(email):
    return users().find_one({"email": email})


def exists_by_email(email):
    return users().count_documents({"email": email}, limit=1) > 0


def create_user(email, name, password_hash):
    document = {
        "email": email,
        "name": name,
        "password": password_hash,
        "createdAt": datetime.now(timezone.utc),
    }
    try:
        result = users().insert_one(document)
    except DuplicateKeyError as exc:
        raise ValueError("Email already registered") from exc
    document["_id"] = result.inserted_id
    return document
