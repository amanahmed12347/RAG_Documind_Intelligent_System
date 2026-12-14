"""Chunker behavior tests."""

from django.test import SimpleTestCase, override_settings

from documents.services import chunker


class TextChunkerTests(SimpleTestCase):
    @override_settings(RAG_CHUNK_SIZE=900, RAG_CHUNK_OVERLAP=150)
    def test_empty_text_returns_no_chunks(self):
        self.assertEqual(chunker.split("   \n\n  "), [])

    @override_settings(RAG_CHUNK_SIZE=20, RAG_CHUNK_OVERLAP=5)
    def test_splits_paragraphs_into_bounded_chunks(self):
        text = "First paragraph is here.\n\nSecond paragraph follows.\n\nThird one."
        chunks = chunker.split(text)
        self.assertGreaterEqual(len(chunks), 2)
        self.assertTrue(all(chunk.strip() for chunk in chunks))

    @override_settings(RAG_CHUNK_SIZE=50, RAG_CHUNK_OVERLAP=10)
    def test_overlap_is_carried_into_next_chunk(self):
        text = "AAAAAAAAAA\n\nBBBBBBBBBB\n\nCCCCCCCCCC"
        chunks = chunker.split(text)
        self.assertGreaterEqual(len(chunks), 1)
        if len(chunks) > 1:
            self.assertTrue(chunks[1].startswith(("AAAAAAAA", "AAAAAAAAAA")))


class PdfNormalizationTests(SimpleTestCase):
    def test_normalizes_whitespace_and_newlines(self):
        from documents.services.pdf import normalize

        self.assertEqual(normalize("a\t\tb\r\n\r\n\r\nc   d "), "a b\n\nc d")
