"""Main GraphRAG interface."""
from typing import List, Dict, Any, Optional
from loguru import logger

from src.graphrag.memgraph_client import MemgraphClient
from src.graphrag.vector_store import VectorStore
from src.graphrag.llm_client import LLMClient
from src.graphrag.query_engine import QueryEngine
from src.pipeline.processor import DataPipeline
from src.scraper.web_scraper import WebScraper
from src.models.schemas import QueryResult


class GraphRAG:
    """Main GraphRAG system interface."""

    def __init__(self):
        """Initialize GraphRAG system."""
        logger.info("Initializing GraphRAG system...")

        # Initialize core components
        self.memgraph = MemgraphClient()
        self.vector_store = VectorStore()
        self.llm = LLMClient()

        # Initialize pipeline and query engine
        self.pipeline = DataPipeline(
            memgraph_client=self.memgraph,
            vector_store=self.vector_store,
            llm_client=self.llm,
        )

        self.query_engine = QueryEngine(
            memgraph_client=self.memgraph,
            vector_store=self.vector_store,
            llm_client=self.llm,
        )

        # Initialize scraper
        self.scraper = WebScraper()

        # Create indexes
        self.memgraph.create_indexes()

        logger.info("GraphRAG system initialized successfully")

    def ingest_file(self, file_path: str, extract_entities: bool = True) -> bool:
        """Ingest a single file into the system."""
        return self.pipeline.process_file(file_path, extract_entities=extract_entities)

    def ingest_directory(self, directory: str, recursive: bool = True, extract_entities: bool = True) -> Dict[str, int]:
        """Ingest all files from a directory."""
        return self.pipeline.process_directory(directory, recursive=recursive, extract_entities=extract_entities)

    def ingest_url(self, url: str, extract_entities: bool = True, recursive: bool = False) -> bool:
        """Ingest content from a URL."""
        try:
            self.scraper.reset()

            if recursive:
                pages = self.scraper.scrape_recursive(url, same_domain_only=True)
            else:
                page = self.scraper.scrape_page(url)
                pages = [page] if page else []

            if not pages:
                logger.error(f"Failed to scrape URL: {url}")
                return False

            # Convert to documents and process
            documents = self.scraper.convert_to_documents()
            results = self.pipeline.process_documents_batch(documents, extract_entities=extract_entities)

            logger.info(f"Ingested {results['success']} pages from {url}")
            return results["success"] > 0

        except Exception as e:
            logger.error(f"Error ingesting URL {url}: {e}")
            return False

    def ingest_sitemap(self, sitemap_url: str, extract_entities: bool = True) -> bool:
        """Ingest all URLs from a sitemap."""
        try:
            self.scraper.reset()
            pages = self.scraper.scrape_sitemap(sitemap_url)

            if not pages:
                logger.error(f"No pages found in sitemap: {sitemap_url}")
                return False

            documents = self.scraper.convert_to_documents()
            results = self.pipeline.process_documents_batch(documents, extract_entities=extract_entities)

            logger.info(f"Ingested {results['success']} pages from sitemap")
            return results["success"] > 0

        except Exception as e:
            logger.error(f"Error ingesting sitemap {sitemap_url}: {e}")
            return False

    def query(
        self,
        question: str,
        top_k: int = 10,
        use_graph_context: bool = True,
        use_query_expansion: bool = True,
    ) -> QueryResult:
        """Query the GraphRAG system."""
        return self.query_engine.query(
            question,
            top_k=top_k,
            use_graph_context=use_graph_context,
            use_query_expansion=use_query_expansion,
        )

    def ask(self, question: str) -> str:
        """Simple question answering interface."""
        return self.query_engine.query_simple(question)

    def find_entity(self, entity_name: str) -> Dict[str, Any]:
        """Find information about an entity."""
        return self.query_engine.query_entity(entity_name)

    def explore_topic(self, topic: str, depth: int = 2) -> Dict[str, Any]:
        """Explore a topic and its relationships."""
        return self.query_engine.explore_topic(topic, depth=depth)

    def find_similar_documents(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Find documents similar to a query."""
        return self.query_engine.find_similar_documents(query, top_k=top_k)

    def get_statistics(self) -> Dict[str, Any]:
        """Get system statistics."""
        return self.pipeline.get_pipeline_statistics()

    def clear_all(self):
        """Clear all data from the system. Use with caution!"""
        logger.warning("Clearing all data from GraphRAG system...")
        self.memgraph.clear_database()
        self.vector_store.clear_index()
        logger.warning("All data cleared")
