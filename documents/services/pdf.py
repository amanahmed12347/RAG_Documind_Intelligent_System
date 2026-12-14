"""PDF text extraction and normalization."""

import re

from pypdf import PdfReader


def extract_text(file_obj):
    reader = PdfReader(file_obj)
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return normalize("\n".join(pages))


def normalize(text):
    text = (text or "").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
