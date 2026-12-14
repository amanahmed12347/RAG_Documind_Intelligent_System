"""MongoDB access for conversations."""

from datetime import datetime, timezone

from config.mongo import conversations
from config.utils import isoformat


def serialize(conversation):
    return {
        "id": str(conversation["_id"]),
        "userId": conversation.get("userId"),
        "title": conversation.get("title"),
        "createdAt": isoformat(conversation.get("createdAt")),
        "updatedAt": isoformat(conversation.get("updatedAt")),
    }


def list_by_user(user_id):
    cursor = conversations().find({"userId": user_id}).sort("updatedAt", -1)
    return [serialize(conversation) for conversation in cursor]


def find_by_user_and_id(user_id, conversation_id):
    return conversations().find_one({"_id": conversation_id, "userId": user_id})


def create(user_id, title):
    now = datetime.now(timezone.utc)
    conversation = {
        "userId": user_id,
        "title": title,
        "createdAt": now,
        "updatedAt": now,
    }
    result = conversations().insert_one(conversation)
    conversation["_id"] = result.inserted_id
    return conversation


def rename(user_id, conversation_id, title):
    conversations().update_one(
        {"_id": conversation_id, "userId": user_id},
        {"$set": {"title": title, "updatedAt": datetime.now(timezone.utc)}},
    )
    return find_by_user_and_id(user_id, conversation_id)


def delete(user_id, conversation_id):
    result = conversations().delete_one({"_id": conversation_id, "userId": user_id})
    return result.deleted_count > 0
