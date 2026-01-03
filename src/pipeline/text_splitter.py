"""Text splitting utilities for chunking documents."""
from typing import List
import re
import hashlib
from loguru import logger

from src.models.schemas import Document, Chunk
from config import settings


class TextSplitter:
    """Split text into chunks for processing."""

    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        """Initialize text splitter."""
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap

    @staticmethod
    def generate_chunk_id(document_id: str, chunk_index: int) -> str:
        """Generate a unique chunk ID."""
        chunk_key = f"{document_id}_{chunk_index}"
        return hashlib.md5(chunk_key.encode()).hexdigest()

    def split_text(self, text: str, metadata: dict = None) -> List[str]:
        """Split text into chunks with overlap."""
        if not text:
            return []

        # Clean text
        text = re.sub(r"\s+", " ", text).strip()

        chunks = []
        start = 0

        while start < len(text):
            end = start + self.chunk_size

            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings
                sentence_end = max(
                    text.rfind(". ", start, end),
                    text.rfind("! ", start, end),
                    text.rfind("? ", start, end),
                    text.rfind("\n", start, end),
                )

                if sentence_end > start:
                    end = sentence_end + 1

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            # Move start position with overlap
            start = end - self.chunk_overlap
            if start <= 0:
                start = end

        return chunks

    def create_chunks(self, document: Document) -> List[Chunk]:
        """Create Chunk objects from a document."""
        text_chunks = self.split_text(document.content)
        chunks = []

        for i, text in enumerate(text_chunks):
            chunk_id = self.generate_chunk_id(document.id, i)

            chunk_metadata = {
                "document_title": document.title,
                "document_type": document.doc_type.value,
                "source": document.source,
            }
            chunk_metadata.update(document.metadata)

            chunk = Chunk(
                id=chunk_id,
                document_id=document.id,
                content=text,
                chunk_index=i,
                metadata=chunk_metadata,
            )
            chunks.append(chunk)

        logger.debug(f"Created {len(chunks)} chunks from document {document.title}")
        return chunks

    def split_by_sentences(self, text: str) -> List[str]:
        """Split text by sentences."""
        # Simple sentence splitting
        sentences = re.split(r"(?<=[.!?])\s+", text)
        return [s.strip() for s in sentences if s.strip()]

    def split_by_paragraphs(self, text: str) -> List[str]:
        """Split text by paragraphs."""
        paragraphs = text.split("\n\n")
        return [p.strip() for p in paragraphs if p.strip()]

    def recursive_split(self, text: str, separators: List[str] = None) -> List[str]:
        """Recursively split text using different separators."""
        if separators is None:
            separators = ["\n\n", "\n", ". ", " "]

        if not separators or len(text) <= self.chunk_size:
            return [text] if text else []

        separator = separators[0]
        chunks = []

        if separator:
            splits = text.split(separator)
        else:
            splits = [text]

        current_chunk = ""

        for split in splits:
            if len(current_chunk) + len(split) <= self.chunk_size:
                current_chunk += split + separator
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    current_chunk = ""

                # If split is still too large, use next separator
                if len(split) > self.chunk_size:
                    sub_chunks = self.recursive_split(split, separators[1:])
                    chunks.extend(sub_chunks)
                else:
                    current_chunk = split + separator

        if current_chunk:
            chunks.append(current_chunk.strip())

        return chunks
