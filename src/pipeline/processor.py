"""Data processing pipeline for GraphRAG."""
from typing import List, Dict, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm
from loguru import logger
import uuid

from src.models.schemas import Document, Chunk, Entity, Relationship
from src.pipeline.document_loader import DocumentLoader
from src.pipeline.text_splitter import TextSplitter
from src.graphrag.memgraph_client import MemgraphClient
from src.graphrag.vector_store import VectorStore
from src.graphrag.llm_client import LLMClient
from config import settings


class DataPipeline:
    """End-to-end data processing pipeline."""

    def __init__(
        self,
        memgraph_client: MemgraphClient = None,
        vector_store: VectorStore = None,
        llm_client: LLMClient = None,
    ):
        """Initialize pipeline components."""
        self.memgraph = memgraph_client or MemgraphClient()
        self.vector_store = vector_store or VectorStore()
        self.llm = llm_client or LLMClient()
        self.text_splitter = TextSplitter()

        logger.info("Data pipeline initialized")

    def process_document(self, document: Document, extract_entities: bool = True) -> bool:
        """Process a single document through the pipeline."""
        try:
            logger.info(f"Processing document: {document.title}")

            # Step 1: Add document to graph
            self.memgraph.add_document_node(
                doc_id=document.id,
                title=document.title,
                doc_type=document.doc_type.value,
                source=document.source,
                metadata=document.metadata,
            )

            # Step 2: Split into chunks
            chunks = self.text_splitter.create_chunks(document)
            logger.info(f"Created {len(chunks)} chunks")

            # Step 3: Add chunks to graph and vector store
            for chunk in tqdm(chunks, desc="Processing chunks", disable=len(chunks) < 10):
                # Add to graph
                self.memgraph.add_chunk_node(
                    chunk_id=chunk.id,
                    doc_id=document.id,
                    content=chunk.content,
                    chunk_index=chunk.chunk_index,
                    metadata=chunk.metadata,
                )

                # Add to vector store
                self.vector_store.add_chunk(chunk)

            # Step 4: Extract entities and relationships (optional)
            if extract_entities:
                self._extract_and_store_entities(document, chunks)

            logger.info(f"Successfully processed document: {document.title}")
            return True

        except Exception as e:
            logger.error(f"Error processing document {document.title}: {e}")
            return False

    def _extract_and_store_entities(self, document: Document, chunks: List[Chunk]):
        """Extract entities and relationships from chunks."""
        all_entities = []
        entity_map = {}  # Map entity name to entity object

        # Process chunks in batches for entity extraction
        batch_size = 5
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]

            for chunk in batch:
                # Extract entities from chunk
                entities_data = self.llm.extract_entities(chunk.content)

                for entity_data in entities_data:
                    entity_name = entity_data.get("name", "")
                    entity_type = entity_data.get("type", "OTHER")
                    entity_desc = entity_data.get("description", "")

                    # Create or get entity
                    if entity_name not in entity_map:
                        entity_id = str(uuid.uuid4())
                        entity = Entity(
                            id=entity_id,
                            name=entity_name,
                            type=entity_type,
                            description=entity_desc,
                            properties={"first_seen": document.source},
                        )
                        entity_map[entity_name] = entity
                        all_entities.append(entity)

                        # Add to graph
                        self.memgraph.add_entity(entity)

                    # Link entity to chunk
                    self.memgraph.link_entity_to_chunk(entity_map[entity_name].id, chunk.id)

        # Extract relationships between entities
        if len(all_entities) > 1:
            # Use a representative chunk or summary for relationship extraction
            sample_chunks = chunks[: min(3, len(chunks))]
            combined_text = " ".join([c.content for c in sample_chunks])

            entities_list = [{"name": e.name, "type": e.type} for e in all_entities]
            relationships_data = self.llm.extract_relationships(combined_text, entities_list)

            for rel_data in relationships_data:
                source_name = rel_data.get("source", "")
                target_name = rel_data.get("target", "")
                relation_type = rel_data.get("relation", "RELATED_TO")

                if source_name in entity_map and target_name in entity_map:
                    relationship = Relationship(
                        id=str(uuid.uuid4()),
                        source_id=entity_map[source_name].id,
                        target_id=entity_map[target_name].id,
                        relation_type=relation_type,
                        properties={"description": rel_data.get("description", "")},
                    )
                    self.memgraph.add_relationship(relationship)

        logger.info(f"Extracted {len(all_entities)} entities")

    def process_documents_batch(self, documents: List[Document], extract_entities: bool = True) -> Dict[str, int]:
        """Process multiple documents in parallel."""
        results = {"success": 0, "failed": 0}

        with ThreadPoolExecutor(max_workers=settings.max_workers) as executor:
            futures = {
                executor.submit(self.process_document, doc, extract_entities): doc for doc in documents
            }

            for future in tqdm(as_completed(futures), total=len(documents), desc="Processing documents"):
                try:
                    if future.result():
                        results["success"] += 1
                    else:
                        results["failed"] += 1
                except Exception as e:
                    logger.error(f"Error in batch processing: {e}")
                    results["failed"] += 1

        logger.info(f"Batch processing complete: {results['success']} succeeded, {results['failed']} failed")
        return results

    def process_directory(self, directory: str, recursive: bool = True, extract_entities: bool = True) -> Dict[str, int]:
        """Process all documents in a directory."""
        logger.info(f"Processing directory: {directory}")

        # Load documents
        documents = DocumentLoader.load_directory(directory, recursive=recursive)

        if not documents:
            logger.warning("No documents found in directory")
            return {"success": 0, "failed": 0}

        # Process documents
        return self.process_documents_batch(documents, extract_entities=extract_entities)

    def process_file(self, file_path: str, extract_entities: bool = True) -> bool:
        """Process a single file."""
        document = DocumentLoader.load_document(file_path)

        if not document:
            logger.error(f"Failed to load document: {file_path}")
            return False

        return self.process_document(document, extract_entities=extract_entities)

    def get_pipeline_statistics(self) -> Dict[str, Any]:
        """Get statistics about the processed data."""
        stats = {
            "graph": self.memgraph.get_graph_statistics(),
            "vector_store": self.vector_store.get_statistics(),
        }
        return stats
