"""OpenRouter chat completion client, including streaming."""

import json
from urllib.parse import urljoin

import requests
from django.conf import settings


class ChatClientError(RuntimeError):
    pass


def _endpoint():
    return urljoin(settings.OPENROUTER_BASE_URL.rstrip("/") + "/", "chat/completions")


def _headers():
    return {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }


def _require_api_key():
    if not settings.OPENROUTER_API_KEY:
        raise ChatClientError("OPENROUTER_API_KEY is not configured.")


def complete(prompt):
    _require_api_key()
    response = requests.post(
        _endpoint(),
        headers=_headers(),
        json={
            "model": settings.OPENROUTER_MODEL,
            "temperature": settings.OPENROUTER_TEMPERATURE,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=settings.OPENROUTER_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    body = response.json()

    choices = body.get("choices") or []
    if not choices:
        raise ChatClientError("OpenRouter returned an empty response.")

    content = (choices[0].get("message") or {}).get("content") or ""
    return content.strip()


def _parse_stream_content(raw):
    try:
        payload = json.loads(raw)
        choices = payload.get("choices") or []
        if not choices:
            return ""
        return (choices[0].get("delta") or {}).get("content") or ""
    except (ValueError, TypeError, IndexError):
        return ""


def complete_stream(prompt):
    _require_api_key()
    response = requests.post(
        _endpoint(),
        headers=_headers(),
        json={
            "model": settings.OPENROUTER_MODEL,
            "temperature": settings.OPENROUTER_TEMPERATURE,
            "stream": True,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=(10, settings.OPENROUTER_TIMEOUT_SECONDS),
        stream=True,
    )
    response.raise_for_status()

    try:
        for line in response.iter_lines(decode_unicode=True):
            if not line:
                continue
            raw = line[5:].strip() if line.startswith("data:") else line.strip()
            if not raw or raw == "[DONE]":
                if raw == "[DONE]":
                    break
                continue
            content = _parse_stream_content(raw)
            if content:
                yield content
    finally:
        response.close()
