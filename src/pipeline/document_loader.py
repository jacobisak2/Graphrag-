"""Document loaders for various file formats."""
import os
from typing import List, Optional
from pathlib import Path
import hashlib
from datetime import datetime

from pypdf import PdfReader
from docx import Document as DocxDocument
from pptx import Presentation
import markdown
from bs4 import BeautifulSoup
from loguru import logger

from src.models.schemas import Document, DocumentType


class DocumentLoader:
    """Load documents from various file formats."""

    @staticmethod
    def generate_doc_id(source: str) -> str:
        """Generate a unique document ID based on source."""
        return hashlib.md5(source.encode()).hexdigest()

    @staticmethod
    def load_pdf(file_path: str) -> Optional[Document]:
        """Load PDF document."""
        try:
            reader = PdfReader(file_path)
            content = ""

            for page in reader.pages:
                text = page.extract_text()
                if text:
                    content += text + "\n"

            metadata = {
                "num_pages": len(reader.pages),
                "file_size": os.path.getsize(file_path),
            }

            if reader.metadata:
                metadata.update(
                    {
                        "title": reader.metadata.get("/Title", ""),
                        "author": reader.metadata.get("/Author", ""),
                        "subject": reader.metadata.get("/Subject", ""),
                    }
                )

            doc_id = DocumentLoader.generate_doc_id(file_path)
            title = metadata.get("title", Path(file_path).stem)

            return Document(
                id=doc_id,
                title=title,
                content=content,
                doc_type=DocumentType.PDF,
                source=file_path,
                metadata=metadata,
            )
        except Exception as e:
            logger.error(f"Error loading PDF {file_path}: {e}")
            return None

    @staticmethod
    def load_docx(file_path: str) -> Optional[Document]:
        """Load DOCX document."""
        try:
            doc = DocxDocument(file_path)
            content = "\n".join([paragraph.text for paragraph in doc.paragraphs])

            metadata = {
                "num_paragraphs": len(doc.paragraphs),
                "file_size": os.path.getsize(file_path),
            }

            # Extract core properties if available
            if doc.core_properties:
                metadata.update(
                    {
                        "title": doc.core_properties.title or "",
                        "author": doc.core_properties.author or "",
                        "subject": doc.core_properties.subject or "",
                        "created": str(doc.core_properties.created) if doc.core_properties.created else "",
                    }
                )

            doc_id = DocumentLoader.generate_doc_id(file_path)
            title = metadata.get("title", Path(file_path).stem)

            return Document(
                id=doc_id,
                title=title,
                content=content,
                doc_type=DocumentType.DOCX,
                source=file_path,
                metadata=metadata,
            )
        except Exception as e:
            logger.error(f"Error loading DOCX {file_path}: {e}")
            return None

    @staticmethod
    def load_pptx(file_path: str) -> Optional[Document]:
        """Load PPTX presentation."""
        try:
            prs = Presentation(file_path)
            content = ""

            for slide_num, slide in enumerate(prs.slides, 1):
                content += f"\n--- Slide {slide_num} ---\n"
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        content += shape.text + "\n"

            metadata = {
                "num_slides": len(prs.slides),
                "file_size": os.path.getsize(file_path),
            }

            doc_id = DocumentLoader.generate_doc_id(file_path)
            title = Path(file_path).stem

            return Document(
                id=doc_id,
                title=title,
                content=content,
                doc_type=DocumentType.PPTX,
                source=file_path,
                metadata=metadata,
            )
        except Exception as e:
            logger.error(f"Error loading PPTX {file_path}: {e}")
            return None

    @staticmethod
    def load_txt(file_path: str) -> Optional[Document]:
        """Load plain text file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            metadata = {
                "file_size": os.path.getsize(file_path),
                "encoding": "utf-8",
            }

            doc_id = DocumentLoader.generate_doc_id(file_path)
            title = Path(file_path).stem

            return Document(
                id=doc_id,
                title=title,
                content=content,
                doc_type=DocumentType.TXT,
                source=file_path,
                metadata=metadata,
            )
        except Exception as e:
            logger.error(f"Error loading TXT {file_path}: {e}")
            return None

    @staticmethod
    def load_markdown(file_path: str) -> Optional[Document]:
        """Load Markdown file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                md_content = f.read()

            # Convert to HTML and then extract text
            html = markdown.markdown(md_content)
            soup = BeautifulSoup(html, "html.parser")
            content = soup.get_text()

            metadata = {
                "file_size": os.path.getsize(file_path),
                "format": "markdown",
            }

            doc_id = DocumentLoader.generate_doc_id(file_path)
            title = Path(file_path).stem

            return Document(
                id=doc_id,
                title=title,
                content=content,
                doc_type=DocumentType.MD,
                source=file_path,
                metadata=metadata,
            )
        except Exception as e:
            logger.error(f"Error loading Markdown {file_path}: {e}")
            return None

    @staticmethod
    def load_html(file_path: str) -> Optional[Document]:
        """Load HTML file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()

            soup = BeautifulSoup(html_content, "html.parser")

            # Extract title
            title_tag = soup.find("title")
            title = title_tag.get_text() if title_tag else Path(file_path).stem

            # Extract text content
            content = soup.get_text(separator="\n", strip=True)

            metadata = {
                "file_size": os.path.getsize(file_path),
                "format": "html",
            }

            doc_id = DocumentLoader.generate_doc_id(file_path)

            return Document(
                id=doc_id, title=title, content=content, doc_type=DocumentType.HTML, source=file_path, metadata=metadata
            )
        except Exception as e:
            logger.error(f"Error loading HTML {file_path}: {e}")
            return None

    @staticmethod
    def load_document(file_path: str) -> Optional[Document]:
        """Load document based on file extension."""
        file_path = str(Path(file_path).resolve())
        extension = Path(file_path).suffix.lower()

        loaders = {
            ".pdf": DocumentLoader.load_pdf,
            ".docx": DocumentLoader.load_docx,
            ".pptx": DocumentLoader.load_pptx,
            ".txt": DocumentLoader.load_txt,
            ".md": DocumentLoader.load_markdown,
            ".html": DocumentLoader.load_html,
            ".htm": DocumentLoader.load_html,
        }

        loader = loaders.get(extension)
        if loader:
            logger.info(f"Loading document: {file_path}")
            return loader(file_path)
        else:
            logger.warning(f"Unsupported file type: {extension}")
            return None

    @staticmethod
    def load_directory(directory: str, recursive: bool = True) -> List[Document]:
        """Load all supported documents from a directory."""
        documents = []
        dir_path = Path(directory)

        if not dir_path.exists():
            logger.error(f"Directory not found: {directory}")
            return documents

        pattern = "**/*" if recursive else "*"
        supported_extensions = {".pdf", ".docx", ".pptx", ".txt", ".md", ".html", ".htm"}

        for file_path in dir_path.glob(pattern):
            if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
                doc = DocumentLoader.load_document(str(file_path))
                if doc:
                    documents.append(doc)

        logger.info(f"Loaded {len(documents)} documents from {directory}")
        return documents
