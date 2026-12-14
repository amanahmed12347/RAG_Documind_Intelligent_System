"""Small PyMongo access layer shared by all apps."""

import threading

from django.conf import settings
from pymongo import ASCENDING, MongoClient

_client = None
_client_lock = threading.Lock()
_indexes_ready = False


def get_client():
    global _client
    if _client is None:
        with _client_lock:
            if _client is None:
                _client = MongoClient(
                    settings.MONGO_URI,
                    serverSelectionTimeoutMS=5000,
                    tz_aware=True,
                )
    return _client


def get_database():
    client = get_client()
    try:
        return client.get_default_database()
    except Exception:
        return client["quickbite"]


def _ensure_indexes():
    global _indexes_ready
    if _indexes_ready:
        return
    with _client_lock:
        if _indexes_ready:
            return
        db = get_database()
        db.users.create_index([("email", ASCENDING)], unique=True, name="users_email_unique")
        db.documents.create_index([("userId", ASCENDING)], name="documents_user")
        db.conversations.create_index(
            [("userId", ASCENDING), ("updatedAt", -1)],
            name="conversations_user_updated",
        )
        _indexes_ready = True


def users():
    _ensure_indexes()
    return get_database().users


def documents():
    _ensure_indexes()
    return get_database().documents


def conversations():
    _ensure_indexes()
    return get_database().conversations
