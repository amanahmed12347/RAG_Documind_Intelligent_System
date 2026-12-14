"""Document ingestion and deletion workflow."""

from datetime import datetime, timezone
from uuid import uuid4

from pypdf.errors import PdfReadError

from config.exceptions import BadRequest
from documents import repository
from documents.services import chunker, pdf
from documents.services.vector_store import get_vector_store


def _document_name(uploaded_file):
    name = getattr(uploaded_file, "name", None) or "document.pdf"
    return name.replace("\\", "/").split("/")[-1]


def ingest(uploaded_file, user_id):
    if uploaded_file is None:
        raise BadRequest("Uploaded file is empty.")

    size = getattr(uploaded_file, "size", 0) or 0
    if size == 0:
        raise BadRequest("Uploaded file is empty.")

    document_name = _document_name(uploaded_file)
    if not document_name.lower().endswith(".pdf"):
        raise BadRequest("Only PDF files are supported.")

    document_id = str(uuid4())

    try:
        text = pdf.extract_text(uploaded_file)
    except (PdfReadError, ValueError, OSError) as exc:
        raise BadRequest("Unable to read the uploaded PDF file.") from exc

    chunks = chunker.split(text)
    document_chunks = [
        {
            "id": str(uuid4()),
            "documentId": document_id,
            "documentName": document_name,
            "chunkIndex": index,
            "text": chunk,
        }
        for index, chunk in enumerate(chunks)
    ]

    get_vector_store().upsert(document_chunks, user_id)
    repository.insert(
        document_id=document_id,
        user_id=user_id,
        file_name=document_name,
        chunk_count=len(document_chunks),
        uploaded_at=datetime.now(timezone.utc),
    )

    return {
        "documentId": document_id,
        "fileName": document_name,
        "chunksStored": len(document_chunks),
    }


def delete_document(user_id, document_id):
    document = repository.find_by_user_and_id(user_id, document_id)
    if not document:
        raise BadRequest("Document not found")

    get_vector_store().delete_by_document_id(document_id, user_id)
    repository.delete(user_id, document_id)
