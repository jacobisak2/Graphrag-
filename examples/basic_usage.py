"""Basic usage example for GraphRAG system."""
import sys
sys.path.append('..')

from graphrag import GraphRAG
from loguru import logger


def main():
    """Demonstrate basic GraphRAG usage."""
    # Initialize GraphRAG
    logger.info("Starting GraphRAG example...")
    graph_rag = GraphRAG()

    # Example 1: Ingest a single file
    logger.info("\n=== Example 1: Ingest a document ===")
    # graph_rag.ingest_file("path/to/your/document.pdf")

    # Example 2: Ingest a directory
    logger.info("\n=== Example 2: Ingest a directory ===")
    # results = graph_rag.ingest_directory("path/to/documents", recursive=True)
    # logger.info(f"Ingestion results: {results}")

    # Example 3: Ingest from a URL
    logger.info("\n=== Example 3: Scrape and ingest a webpage ===")
    # graph_rag.ingest_url("https://example.com", recursive=False)

    # Example 4: Query the system
    logger.info("\n=== Example 4: Query the system ===")
    question = "What is GraphRAG?"
    result = graph_rag.query(question)

    print(f"\nQuestion: {question}")
    print(f"Answer: {result.answer}")
    print(f"Sources: {result.sources}")
    print(f"Confidence: {result.confidence}")

    # Example 5: Simple question answering
    logger.info("\n=== Example 5: Simple Q&A ===")
    answer = graph_rag.ask("Explain the main concepts")
    print(f"Answer: {answer}")

    # Example 6: Find similar documents
    logger.info("\n=== Example 6: Find similar documents ===")
    similar_docs = graph_rag.find_similar_documents("machine learning", top_k=3)
    print("\nSimilar documents:")
    for doc in similar_docs:
        print(f"- {doc['title']} (score: {doc['avg_score']:.3f})")

    # Example 7: Explore a topic
    logger.info("\n=== Example 7: Explore a topic ===")
    topic_info = graph_rag.explore_topic("artificial intelligence", depth=2)
    print(f"\nTopic exploration: {topic_info}")

    # Example 8: Get system statistics
    logger.info("\n=== Example 8: System statistics ===")
    stats = graph_rag.get_statistics()
    print(f"\nSystem statistics:")
    print(f"Graph: {stats['graph']}")
    print(f"Vector store: {stats['vector_store']}")


if __name__ == "__main__":
    main()
