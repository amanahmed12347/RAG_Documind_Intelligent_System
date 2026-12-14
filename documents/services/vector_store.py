"""JSON-file vector store with cosine similarity search."""

import json
import math
import os
import threading
from pathlib import Path

from django.conf import settings

from documents.services import embeddings


class FileVectorStore:
    def __init__(self, file_path):
        self.file_path = Path(file_path)
        self._lock = threading.RLock()
        self._vectors = []
        self._load()

    def _load(self):
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            if not self.file_path.exists() or self.file_path.stat().st_size == 0:
                return
            with self.file_path.open("r", encoding="utf-8") as handle:
                loaded = json.load(handle)
            if isinstance(loaded, list):
                with self._lock:
                    self._vectors = loaded
        except (OSError, ValueError):
            with self._lock:
                self._vectors = []

    def _persist(self):
        with self._lock:
            snapshot = list(self._vectors)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.file_path.with_name(self.file_path.name + ".tmp")
        with temp_path.open("w", encoding="utf-8") as handle:
            json.dump(snapshot, handle, indent=2)
        os.replace(temp_path, self.file_path)

    def upsert(self, chunks, user_id):
        if not chunks:
            return

        new_vectors = []
        for chunk in chunks:
            new_vectors.append(
                {
                    "id": chunk["id"],
                    "userId": user_id,
                    "documentId": chunk["documentId"],
                    "documentName": chunk["documentName"],
                    "chunkIndex": chunk["chunkIndex"],
                    "text": chunk["text"],
                    "embedding": embeddings.embed(chunk["text"]),
                }
            )

        with self._lock:
            self._vectors.extend(new_vectors)
        self._persist()

    def search(self, question, top_k, user_id):
        query_embedding = embeddings.embed(question)
        scored = []

        with self._lock:
            vectors = list(self._vectors)

        for vector in vectors:
            if vector.get("userId") != user_id:
                continue
            score = _cosine_similarity(query_embedding, vector.get("embedding") or [])
            scored.append((score, vector))

        scored.sort(key=lambda item: item[0], reverse=True)

        results = []
        for score, vector in scored[: max(0, top_k)]:
            results.append(
                {
                    "documentName": vector.get("documentName", ""),
                    "chunkIndex": vector.get("chunkIndex", 0),
                    "text": vector.get("text", ""),
                    "score": score,
                }
            )
        return results

    def delete_by_document_id(self, document_id, user_id):
        with self._lock:
            before = len(self._vectors)
            self._vectors = [
                vector
                for vector in self._vectors
                if not (
                    vector.get("documentId") == document_id
                    and vector.get("userId") == user_id
                )
            ]
            removed = before != len(self._vectors)
        if removed:
            self._persist()


def _cosine_similarity(left, right):
    if not left or not right or len(left) != len(right):
        return 0.0

    dot = 0.0
    norm_left = 0.0
    norm_right = 0.0
    for a, b in zip(left, right):
        dot += a * b
        norm_left += a * a
        norm_right += b * b

    if norm_left == 0 or norm_right == 0:
        return 0.0
    return dot / (math.sqrt(norm_left) * math.sqrt(norm_right))


_store = None
_store_lock = threading.Lock()


def get_vector_store():
    global _store
    if _store is None:
        with _store_lock:
            if _store is None:
                _store = FileVectorStore(settings.VECTOR_FILE_PATH)
    return _store


def reset_vector_store():
    global _store
    with _store_lock:
        _store = None
