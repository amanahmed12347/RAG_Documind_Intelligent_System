"""OpenRouter embedding client."""

from urllib.parse import urljoin

import requests
from django.conf import settings


class EmbeddingClientError(RuntimeError):
    pass


def embed(text):
    if not settings.OPENROUTER_API_KEY:
        raise EmbeddingClientError("OPENROUTER_API_KEY is not configured.")

    url = urljoin(settings.OPENROUTER_BASE_URL.rstrip("/") + "/", "embeddings")
    payload = {
        "model": settings.EMBEDDING_MODEL,
        "input": text,
        "dimensions": settings.EMBEDDING_DIMENSION,
    }
    response = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=settings.OPENROUTER_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    body = response.json()

    data = body.get("data") or []
    if not data or not data[0].get("embedding"):
        raise EmbeddingClientError("OpenRouter embedding returned an empty response.")

    return [float(value) for value in data[0]["embedding"]]


def dimension():
    return settings.EMBEDDING_DIMENSION
