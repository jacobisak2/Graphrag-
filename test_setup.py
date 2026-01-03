#!/usr/bin/env python3
"""Test script to verify GraphRAG setup."""
import sys
from loguru import logger


def test_imports():
    """Test if all modules can be imported."""
    logger.info("Testing imports...")

    try:
        from graphrag import GraphRAG
        from src.graphrag.memgraph_client import MemgraphClient
        from src.graphrag.vector_store import VectorStore
        from src.graphrag.llm_client import LLMClient
        from src.pipeline.document_loader import DocumentLoader
        from src.pipeline.text_splitter import TextSplitter
        from src.scraper.web_scraper import WebScraper
        logger.success("✓ All modules imported successfully")
        return True
    except ImportError as e:
        logger.error(f"✗ Import error: {e}")
        return False


def test_configuration():
    """Test configuration loading."""
    logger.info("Testing configuration...")

    try:
        from config import settings

        # Check required settings
        if not settings.pinecone_api_key:
            logger.warning("⚠ PINECONE_API_KEY not set")
            return False

        if not settings.groq_api_key:
            logger.warning("⚠ GROQ_API_KEY not set")
            return False

        logger.success("✓ Configuration loaded successfully")
        return True
    except Exception as e:
        logger.error(f"✗ Configuration error: {e}")
        return False


def test_memgraph_connection():
    """Test Memgraph connection."""
    logger.info("Testing Memgraph connection...")

    try:
        from src.graphrag.memgraph_client import MemgraphClient

        client = MemgraphClient()
        stats = client.get_graph_statistics()
        logger.success(f"✓ Connected to Memgraph. Stats: {stats}")
        return True
    except Exception as e:
        logger.error(f"✗ Memgraph connection failed: {e}")
        logger.info("Make sure Memgraph is running (docker run -p 7687:7687 memgraph/memgraph-platform)")
        return False


def test_vector_store():
    """Test Pinecone vector store."""
    logger.info("Testing Pinecone vector store...")

    try:
        from src.graphrag.vector_store import VectorStore

        vector_store = VectorStore()
        stats = vector_store.get_statistics()
        logger.success(f"✓ Connected to Pinecone. Stats: {stats}")
        return True
    except Exception as e:
        logger.error(f"✗ Pinecone connection failed: {e}")
        logger.info("Check your PINECONE_API_KEY in .env file")
        return False


def test_llm_client():
    """Test Groq LLM client."""
    logger.info("Testing Groq LLM client...")

    try:
        from src.graphrag.llm_client import LLMClient

        llm = LLMClient()
        # Try a simple completion
        response = llm.generate_completion("Say 'test successful' and nothing else", temperature=0.1)

        if response:
            logger.success(f"✓ Groq LLM working. Response: {response[:100]}")
            return True
        else:
            logger.warning("⚠ Groq responded but with empty response")
            return False
    except Exception as e:
        logger.error(f"✗ Groq LLM failed: {e}")
        logger.info("Check your GROQ_API_KEY in .env file")
        return False


def test_document_loader():
    """Test document loading capabilities."""
    logger.info("Testing document loader...")

    try:
        from src.pipeline.document_loader import DocumentLoader

        # Just test if the class can be instantiated
        loader = DocumentLoader()
        logger.success("✓ Document loader ready")
        return True
    except Exception as e:
        logger.error(f"✗ Document loader failed: {e}")
        return False


def test_graphrag_system():
    """Test complete GraphRAG system."""
    logger.info("Testing complete GraphRAG system...")

    try:
        from graphrag import GraphRAG

        graph_rag = GraphRAG()
        stats = graph_rag.get_statistics()

        logger.success("✓ GraphRAG system initialized successfully")
        logger.info(f"System statistics: {stats}")
        return True
    except Exception as e:
        logger.error(f"✗ GraphRAG system failed: {e}")
        return False


def main():
    """Run all tests."""
    logger.info("="*80)
    logger.info("GraphRAG Setup Test")
    logger.info("="*80)

    tests = [
        ("Imports", test_imports),
        ("Configuration", test_configuration),
        ("Memgraph Connection", test_memgraph_connection),
        ("Pinecone Vector Store", test_vector_store),
        ("Groq LLM Client", test_llm_client),
        ("Document Loader", test_document_loader),
        ("Complete System", test_graphrag_system),
    ]

    results = {}

    for name, test_func in tests:
        logger.info(f"\n--- Testing: {name} ---")
        try:
            results[name] = test_func()
        except Exception as e:
            logger.error(f"Test crashed: {e}")
            results[name] = False

    # Summary
    logger.info("\n" + "="*80)
    logger.info("Test Summary")
    logger.info("="*80)

    total = len(results)
    passed = sum(1 for v in results.values() if v)

    for name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {name}")

    logger.info(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        logger.success("\n🎉 All tests passed! GraphRAG is ready to use!")
        return 0
    else:
        logger.warning(f"\n⚠ {total - passed} test(s) failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
