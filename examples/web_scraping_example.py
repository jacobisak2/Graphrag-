"""Web scraping example for GraphRAG system."""
import sys
sys.path.append('..')

from graphrag import GraphRAG
from loguru import logger


def main():
    """Demonstrate web scraping capabilities."""
    graph_rag = GraphRAG()

    # Example 1: Scrape a single page
    logger.info("=== Scraping a single webpage ===")
    url = "https://en.wikipedia.org/wiki/Graph_database"
    success = graph_rag.ingest_url(url, extract_entities=True, recursive=False)

    if success:
        logger.info(f"Successfully ingested {url}")
    else:
        logger.error(f"Failed to ingest {url}")

    # Example 2: Recursive scraping (same domain)
    logger.info("\n=== Recursive scraping ===")
    # Warning: This can scrape many pages!
    # base_url = "https://example.com/docs"
    # graph_rag.ingest_url(base_url, recursive=True, extract_entities=True)

    # Example 3: Scrape from sitemap
    logger.info("\n=== Scraping from sitemap ===")
    # sitemap_url = "https://example.com/sitemap.xml"
    # graph_rag.ingest_sitemap(sitemap_url, extract_entities=True)

    # Query the scraped content
    logger.info("\n=== Querying scraped content ===")
    question = "What is a graph database?"
    result = graph_rag.query(question, top_k=5)

    print(f"\nQuestion: {question}")
    print(f"Answer: {result.answer}")
    print(f"\nSources:")
    for source in result.sources:
        print(f"- {source}")

    # Explore entities found
    if result.entities:
        print(f"\nEntities found:")
        for entity in result.entities[:5]:
            print(f"- {entity.name} ({entity.type})")


if __name__ == "__main__":
    main()
