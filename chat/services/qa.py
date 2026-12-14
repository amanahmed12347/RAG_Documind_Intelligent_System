"""Retrieval-augmented question answering."""

import json

from django.conf import settings

from chat.services import llm, prompt
from documents.services.vector_store import get_vector_store

UNKNOWN_ANSWER = "I don't know based on the provided documents."


def _retrieve(question, top_k, user_id):
    results = get_vector_store().search(question, top_k, user_id)
    return [
        result
        for result in results
        if result["score"] >= settings.RAG_MIN_RELEVANCE_SCORE
    ]


def _sources(results):
    return [
        {
            "documentName": result["documentName"],
            "chunkIndex": result["chunkIndex"],
            "score": result["score"],
            "text": result["text"],
        }
        for result in results
    ]


def answer(data, user_id):
    top_k = data.get("topK") or settings.RAG_DEFAULT_TOP_K
    results = _retrieve(data["question"], top_k, user_id)

    if not results:
        return {"answer": UNKNOWN_ANSWER, "sources": []}

    built_prompt = prompt.build(data["question"], results, data.get("history") or [])
    answer_text = llm.complete(built_prompt)
    return {"answer": answer_text, "sources": _sources(results)}


def answer_stream(data, user_id):
    top_k = data.get("topK") or settings.RAG_DEFAULT_TOP_K
    results = _retrieve(data["question"], top_k, user_id)

    if not results:
        yield json.dumps({"content": UNKNOWN_ANSWER, "sources": []})
        yield "[DONE]"
        return

    built_prompt = prompt.build(data["question"], results, data.get("history") or [])

    try:
        for chunk in llm.complete_stream(built_prompt):
            yield json.dumps({"content": chunk, "sources": None})
    except Exception as exc:  # keep the SSE connection healthy for the UI
        yield json.dumps({"content": f" [error: {exc}]", "sources": None})

    yield json.dumps({"content": None, "sources": _sources(results)})
    yield "[DONE]"
