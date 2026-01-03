"""Pydantic models for GraphRAG system."""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
from enum import Enum


class DocumentType(str, Enum):
    """Supported document types."""
    PDF = "pdf"
    DOCX = "docx"
    PPTX = "pptx"
    TXT = "txt"
    MD = "md"
    HTML = "html"
    WEB = "web"


class Document(BaseModel):
    """Document model."""
    id: str
    title: str
    content: str
    doc_type: DocumentType
    source: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Chunk(BaseModel):
    """Text chunk model."""
    id: str
    document_id: str
    content: str
    chunk_index: int
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Entity(BaseModel):
    """Knowledge graph entity."""
    id: str
    name: str
    type: str
    properties: Dict[str, Any] = Field(default_factory=dict)
    description: Optional[str] = None


class Relationship(BaseModel):
    """Knowledge graph relationship."""
    id: str
    source_id: str
    target_id: str
    relation_type: str
    properties: Dict[str, Any] = Field(default_factory=dict)
    weight: float = 1.0


class GraphNode(BaseModel):
    """Graph node representation."""
    id: str
    labels: List[str]
    properties: Dict[str, Any] = Field(default_factory=dict)


class GraphRelationship(BaseModel):
    """Graph relationship representation."""
    id: str
    type: str
    start_node: str
    end_node: str
    properties: Dict[str, Any] = Field(default_factory=dict)


class QueryResult(BaseModel):
    """Query result model."""
    answer: str
    sources: List[str]
    entities: List[Entity] = Field(default_factory=list)
    relationships: List[Relationship] = Field(default_factory=list)
    confidence: float = 0.0
    metadata: Dict[str, Any] = Field(default_factory=dict)


class WebPage(BaseModel):
    """Web page model."""
    url: str
    title: str
    content: str
    links: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    scraped_at: datetime = Field(default_factory=datetime.utcnow)
