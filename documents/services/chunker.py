"""Paragraph-aware text chunking with overlap."""

import re

from django.conf import settings


def _overlap_tail(text, overlap):
    if overlap <= 0 or len(text) <= overlap:
        return ""
    return text[-overlap:].strip()


def split(text, chunk_size=None, chunk_overlap=None):
    chunk_size = settings.RAG_CHUNK_SIZE if chunk_size is None else chunk_size
    chunk_overlap = (
        settings.RAG_CHUNK_OVERLAP if chunk_overlap is None else chunk_overlap
    )

    if not text or not text.strip():
        return []

    chunks = []
    current = ""

    for paragraph in re.split(r"\n\s*\n", text):
        cleaned = paragraph.strip()
        if not cleaned:
            continue

        if current and len(current) + len(cleaned) + 2 > chunk_size:
            chunks.append(current.strip())
            current = _overlap_tail(current, chunk_overlap)

        if current:
            current += "\n\n"
        current += cleaned

    if current:
        chunks.append(current.strip())

    return chunks
