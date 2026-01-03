"""Advanced pipeline example with custom processing."""
import sys
sys.path.append('..')

from graphrag import GraphRAG
from src.pipeline.document_loader import DocumentLoader
from src.pipeline.text_splitter import TextSplitter
from loguru import logger


def main():
    """Demonstrate advanced pipeline features."""
    graph_rag = GraphRAG()

    # Example 1: Custom document loading
    logger.info("=== Custom document processing ===")

    # Load documents manually
    documents = DocumentLoader.load_directory("./sample_docs", recursive=True)
    logger.info(f"Loaded {len(documents)} documents")

    # Process with custom settings
    for doc in documents:
        logger.info(f"Processing: {doc.title}")
        graph_rag.pipeline.process_document(doc, extract_entities=True)

    # Example 2: Custom text splitting
    logger.info("\n=== Custom text splitting ===")

    text_splitter = TextSplitter(chunk_size=256, chunk_overlap=50)

    sample_text = """
    GraphRAG is a powerful system that combines knowledge graphs with retrieval augmented generation.
    It uses Memgraph for graph storage, Pinecone for semantic search, and Groq for LLM operations.
    """

    chunks = text_splitter.split_text(sample_text)
    logger.info(f"Split text into {len(chunks)} chunks")

    # Example 3: Batch processing
    logger.info("\n=== Batch document processing ===")

    # Process multiple documents in parallel
    results = graph_rag.pipeline.process_documents_batch(documents, extract_entities=True)
    logger.info(f"Batch processing results: {results}")

    # Example 4: Entity extraction
    logger.info("\n=== Entity and relationship extraction ===")

    # Query entities
    question = "What are the main components?"
    result = graph_rag.query(question, use_graph_context=True)

    print(f"\nQuestion: {question}")
    print(f"Answer: {result.answer}")

    if result.entities:
        print("\nExtracted entities:")
        for entity in result.entities:
            print(f"- {entity.name} ({entity.type}): {entity.description}")

    if result.relationships:
        print("\nFound relationships:")
        for rel in result.relationships:
            print(f"- {rel.get('source', 'Unknown')} -> {rel.get('target', 'Unknown')}")

    # Example 5: Statistics
    logger.info("\n=== System statistics ===")
    stats = graph_rag.get_statistics()

    print(f"\nGraph statistics:")
    for key, value in stats['graph'].items():
        print(f"  {key}: {value}")

    print(f"\nVector store statistics:")
    for key, value in stats['vector_store'].items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
