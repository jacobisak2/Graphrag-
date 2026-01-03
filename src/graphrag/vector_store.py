"""Pinecone vector store for semantic search."""
from typing import List, Dict, Any, Optional, Tuple
import hashlib
from pinecone import Pinecone, ServerlessSpec
from sentence_transformers import SentenceTransformer
from loguru import logger
from config import settings
from src.models.schemas import Chunk


class VectorStore:
    """Pinecone-based vector store for semantic search."""

    def __init__(self):
        """Initialize Pinecone and embedding model."""
        # Initialize Pinecone
        self.pc = Pinecone(api_key=settings.pinecone_api_key)
        self.index_name = settings.pinecone_index_name

        # Initialize embedding model
        logger.info(f"Loading embedding model: {settings.embedding_model}")
        self.embedding_model = SentenceTransformer(settings.embedding_model)
        logger.info("Embedding model loaded")

        # Create or connect to index
        self._ensure_index_exists()
        self.index = self.pc.Index(self.index_name)
        logger.info(f"Connected to Pinecone index: {self.index_name}")

    def _ensure_index_exists(self):
        """Create Pinecone index if it doesn't exist."""
        try:
            existing_indexes = [index.name for index in self.pc.list_indexes()]

            if self.index_name not in existing_indexes:
                logger.info(f"Creating Pinecone index: {self.index_name}")
                self.pc.create_index(
                    name=self.index_name,
                    dimension=settings.embedding_dimension,
                    metric="cosine",
                    spec=ServerlessSpec(cloud="aws", region=settings.pinecone_environment),
                )
                logger.info("Index created successfully")
            else:
                logger.info(f"Index {self.index_name} already exists")
        except Exception as e:
            logger.error(f"Error ensuring index exists: {e}")
            raise

    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a text."""
        try:
            embedding = self.embedding_model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return []

    def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        try:
            embeddings = self.embedding_model.encode(texts, convert_to_numpy=True, batch_size=settings.batch_size)
            return [emb.tolist() for emb in embeddings]
        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            return []

    def add_chunk(self, chunk: Chunk) -> bool:
        """Add a chunk with its embedding to the vector store."""
        try:
            # Generate embedding if not provided
            if not chunk.embedding:
                chunk.embedding = self.generate_embedding(chunk.content)

            # Prepare metadata
            metadata = {
                "chunk_id": chunk.id,
                "document_id": chunk.document_id,
                "content": chunk.content[:1000],  # Store truncated content
                "chunk_index": chunk.chunk_index,
                **chunk.metadata,
            }

            # Upsert to Pinecone
            self.index.upsert(vectors=[(chunk.id, chunk.embedding, metadata)])
            logger.debug(f"Chunk added to vector store: {chunk.id}")
            return True
        except Exception as e:
            logger.error(f"Error adding chunk to vector store: {e}")
            return False

    def add_chunks_batch(self, chunks: List[Chunk]) -> bool:
        """Add multiple chunks to the vector store."""
        try:
            # Generate embeddings for chunks that don't have them
            texts_to_embed = []
            indices_to_embed = []

            for i, chunk in enumerate(chunks):
                if not chunk.embedding:
                    texts_to_embed.append(chunk.content)
                    indices_to_embed.append(i)

            if texts_to_embed:
                embeddings = self.generate_embeddings_batch(texts_to_embed)
                for idx, embedding in zip(indices_to_embed, embeddings):
                    chunks[idx].embedding = embedding

            # Prepare vectors for upsert
            vectors = []
            for chunk in chunks:
                metadata = {
                    "chunk_id": chunk.id,
                    "document_id": chunk.document_id,
                    "content": chunk.content[:1000],
                    "chunk_index": chunk.chunk_index,
                    **chunk.metadata,
                }
                vectors.append((chunk.id, chunk.embedding, metadata))

            # Upsert in batches
            batch_size = 100
            for i in range(0, len(vectors), batch_size):
                batch = vectors[i : i + batch_size]
                self.index.upsert(vectors=batch)

            logger.info(f"Added {len(chunks)} chunks to vector store")
            return True
        except Exception as e:
            logger.error(f"Error adding chunks batch: {e}")
            return False

    def search(
        self, query: str, top_k: int = 10, filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Search for similar chunks using semantic search."""
        try:
            # Generate query embedding
            query_embedding = self.generate_embedding(query)

            # Search in Pinecone
            results = self.index.query(
                vector=query_embedding, top_k=top_k, include_metadata=True, filter=filter_dict
            )

            # Format results
            matches = []
            for match in results.matches:
                matches.append(
                    {
                        "id": match.id,
                        "score": match.score,
                        "metadata": match.metadata,
                    }
                )

            logger.debug(f"Found {len(matches)} matches for query")
            return matches
        except Exception as e:
            logger.error(f"Error searching vector store: {e}")
            return []

    def search_by_document(self, query: str, document_id: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search within a specific document."""
        filter_dict = {"document_id": document_id}
        return self.search(query, top_k=top_k, filter_dict=filter_dict)

    def get_chunk_by_id(self, chunk_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a chunk by its ID."""
        try:
            result = self.index.fetch(ids=[chunk_id])
            if chunk_id in result.vectors:
                vector_data = result.vectors[chunk_id]
                return {
                    "id": chunk_id,
                    "embedding": vector_data.values,
                    "metadata": vector_data.metadata,
                }
            return None
        except Exception as e:
            logger.error(f"Error fetching chunk: {e}")
            return None

    def delete_chunk(self, chunk_id: str) -> bool:
        """Delete a chunk from the vector store."""
        try:
            self.index.delete(ids=[chunk_id])
            logger.debug(f"Chunk deleted: {chunk_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting chunk: {e}")
            return False

    def delete_by_document(self, document_id: str) -> bool:
        """Delete all chunks belonging to a document."""
        try:
            self.index.delete(filter={"document_id": document_id})
            logger.info(f"Deleted all chunks for document: {document_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting document chunks: {e}")
            return False

    def get_statistics(self) -> Dict[str, Any]:
        """Get vector store statistics."""
        try:
            stats = self.index.describe_index_stats()
            return {
                "total_vectors": stats.total_vector_count,
                "dimension": stats.dimension,
                "index_fullness": stats.index_fullness,
            }
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}

    def clear_index(self):
        """Clear all vectors from the index. Use with caution!"""
        try:
            self.index.delete(delete_all=True)
            logger.warning("Vector store cleared")
        except Exception as e:
            logger.error(f"Error clearing index: {e}")
