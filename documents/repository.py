"""MongoDB access for uploaded document metadata."""

from config.mongo import documents
from config.utils import isoformat


def serialize(document):
    return {
        "id": str(document["_id"]),
        "userId": document.get("userId"),
        "fileName": document.get("fileName"),
        "chunkCount": document.get("chunkCount", 0),
        "uploadedAt": isoformat(document.get("uploadedAt")),
    }


def list_by_user(user_id):
    cursor = documents().find({"userId": user_id}).sort("uploadedAt", -1)
    return [serialize(document) for document in cursor]


def find_by_user_and_id(user_id, document_id):
    return documents().find_one({"_id": document_id, "userId": user_id})


def insert(document_id, user_id, file_name, chunk_count, uploaded_at):
    document = {
        "_id": document_id,
        "userId": user_id,
        "fileName": file_name,
        "chunkCount": chunk_count,
        "uploadedAt": uploaded_at,
    }
    documents().insert_one(document)
    return document


def delete(user_id, document_id):
    result = documents().delete_one({"_id": document_id, "userId": user_id})
    return result.deleted_count > 0
