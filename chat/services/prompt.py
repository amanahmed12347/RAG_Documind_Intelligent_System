"""Prompt construction for grounded document answers."""

from django.conf import settings


def build(question, results, history):
    context_parts = []
    context_length = 0

    for index, result in enumerate(results):
        block = (
            f"Source {index + 1} | document={result['documentName']} "
            f"| chunk={result['chunkIndex']}\n{result['text']}\n\n"
        )
        if context_length + len(block) > settings.RAG_MAX_CONTEXT_CHARS:
            break
        context_parts.append(block)
        context_length += len(block)

    history_parts = []
    if history:
        for message in history[-6:]:
            label = "User" if message.get("role") == "user" else "Assistant"
            history_parts.append(f"{label}: {message.get('content', '')}\n")

    return (
        "You are a Document Q&A assistant.\n\n"
        "Rules:\n"
        "- Answer using only the provided document context.\n"
        "- If the context is insufficient, respond exactly: "
        "I don't know based on the provided documents.\n"
        "- Keep the answer concise, factual, and grounded.\n"
        "- Do not use prior knowledge.\n\n"
        "Document context:\n"
        f"{''.join(context_parts)}\n"
        "Conversation history:\n"
        f"{''.join(history_parts)}\n"
        "User question:\n"
        f"{question}\n"
    )
