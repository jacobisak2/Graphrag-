#!/usr/bin/env python3
"""Command-line interface for GraphRAG."""
import argparse
import sys
from pathlib import Path
from loguru import logger

from graphrag import GraphRAG


def setup_logging(verbose: bool = False):
    """Configure logging."""
    logger.remove()
    level = "DEBUG" if verbose else "INFO"
    logger.add(sys.stderr, level=level)


def cmd_ingest(args):
    """Handle ingest command."""
    graph_rag = GraphRAG()

    if args.file:
        logger.info(f"Ingesting file: {args.file}")
        success = graph_rag.ingest_file(args.file, extract_entities=args.extract_entities)
        if success:
            logger.success("File ingested successfully")
        else:
            logger.error("Failed to ingest file")
            sys.exit(1)

    elif args.directory:
        logger.info(f"Ingesting directory: {args.directory}")
        results = graph_rag.ingest_directory(
            args.directory,
            recursive=args.recursive,
            extract_entities=args.extract_entities
        )
        logger.success(f"Ingested {results['success']} documents, {results['failed']} failed")

    elif args.url:
        logger.info(f"Ingesting URL: {args.url}")
        success = graph_rag.ingest_url(
            args.url,
            extract_entities=args.extract_entities,
            recursive=args.recursive
        )
        if success:
            logger.success("URL ingested successfully")
        else:
            logger.error("Failed to ingest URL")
            sys.exit(1)

    elif args.sitemap:
        logger.info(f"Ingesting sitemap: {args.sitemap}")
        success = graph_rag.ingest_sitemap(args.sitemap, extract_entities=args.extract_entities)
        if success:
            logger.success("Sitemap ingested successfully")
        else:
            logger.error("Failed to ingest sitemap")
            sys.exit(1)


def cmd_query(args):
    """Handle query command."""
    graph_rag = GraphRAG()

    result = graph_rag.query(
        args.question,
        top_k=args.top_k,
        use_graph_context=not args.no_graph,
        use_query_expansion=not args.no_expansion
    )

    print("\n" + "="*80)
    print("ANSWER:")
    print("="*80)
    print(result.answer)

    if args.show_sources:
        print("\n" + "="*80)
        print("SOURCES:")
        print("="*80)
        for i, source in enumerate(result.sources, 1):
            print(f"{i}. {source}")

    if args.show_entities and result.entities:
        print("\n" + "="*80)
        print("ENTITIES:")
        print("="*80)
        for entity in result.entities[:10]:
            print(f"- {entity.name} ({entity.type})")

    print(f"\nConfidence: {result.confidence:.2%}")


def cmd_explore(args):
    """Handle explore command."""
    graph_rag = GraphRAG()

    if args.entity:
        logger.info(f"Exploring entity: {args.entity}")
        info = graph_rag.find_entity(args.entity)

        if "error" in info:
            logger.error(info["error"])
            sys.exit(1)

        print("\n" + "="*80)
        print(f"ENTITY: {info['entity']['name']}")
        print("="*80)
        print(f"Type: {info['entity']['type']}")
        print(f"Description: {info['entity'].get('description', 'N/A')}")

        if info.get('related_entities'):
            print("\nRelated Entities:")
            for rel in info['related_entities'][:10]:
                print(f"- {rel['name']} ({rel['type']})")

    elif args.topic:
        logger.info(f"Exploring topic: {args.topic}")
        info = graph_rag.explore_topic(args.topic, depth=args.depth)

        print("\n" + "="*80)
        print(f"TOPIC: {args.topic}")
        print("="*80)

        if "entities" in info and info["entities"]:
            for entity in info["entities"]:
                print(f"\n{entity['name']} ({entity['type']})")
                if entity.get('description'):
                    print(f"  {entity['description']}")
                if entity.get('related'):
                    print("  Related:")
                    for rel in entity['related'][:5]:
                        print(f"    - {rel['name']}")
        else:
            print("No entities found for this topic")


def cmd_stats(args):
    """Handle stats command."""
    graph_rag = GraphRAG()
    stats = graph_rag.get_statistics()

    print("\n" + "="*80)
    print("SYSTEM STATISTICS")
    print("="*80)

    print("\nGraph Database:")
    for key, value in stats['graph'].items():
        print(f"  {key}: {value:,}")

    print("\nVector Store:")
    for key, value in stats['vector_store'].items():
        print(f"  {key}: {value}")


def cmd_clear(args):
    """Handle clear command."""
    if not args.confirm:
        response = input("This will delete ALL data. Are you sure? (yes/no): ")
        if response.lower() not in ['yes', 'y']:
            logger.info("Operation cancelled")
            return

    graph_rag = GraphRAG()
    logger.warning("Clearing all data...")
    graph_rag.clear_all()
    logger.success("All data cleared")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="GraphRAG: Graph-based Retrieval Augmented Generation"
    )
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Ingest command
    ingest_parser = subparsers.add_parser('ingest', help='Ingest documents or URLs')
    ingest_parser.add_argument('-f', '--file', help='Path to file')
    ingest_parser.add_argument('-d', '--directory', help='Path to directory')
    ingest_parser.add_argument('-u', '--url', help='URL to scrape')
    ingest_parser.add_argument('-s', '--sitemap', help='Sitemap URL')
    ingest_parser.add_argument('-r', '--recursive', action='store_true', help='Recursive processing')
    ingest_parser.add_argument('--no-entities', dest='extract_entities', action='store_false',
                              help='Skip entity extraction')
    ingest_parser.set_defaults(func=cmd_ingest)

    # Query command
    query_parser = subparsers.add_parser('query', help='Query the system')
    query_parser.add_argument('question', help='Question to ask')
    query_parser.add_argument('-k', '--top-k', type=int, default=10, help='Number of results (default: 10)')
    query_parser.add_argument('--no-graph', action='store_true', help='Disable graph context')
    query_parser.add_argument('--no-expansion', action='store_true', help='Disable query expansion')
    query_parser.add_argument('--show-sources', action='store_true', help='Show sources')
    query_parser.add_argument('--show-entities', action='store_true', help='Show entities')
    query_parser.set_defaults(func=cmd_query)

    # Explore command
    explore_parser = subparsers.add_parser('explore', help='Explore entities or topics')
    explore_parser.add_argument('-e', '--entity', help='Entity name to explore')
    explore_parser.add_argument('-t', '--topic', help='Topic to explore')
    explore_parser.add_argument('--depth', type=int, default=2, help='Graph traversal depth (default: 2)')
    explore_parser.set_defaults(func=cmd_explore)

    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show system statistics')
    stats_parser.set_defaults(func=cmd_stats)

    # Clear command
    clear_parser = subparsers.add_parser('clear', help='Clear all data')
    clear_parser.add_argument('--confirm', action='store_true', help='Skip confirmation')
    clear_parser.set_defaults(func=cmd_clear)

    args = parser.parse_args()

    setup_logging(args.verbose)

    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == '__main__':
    main()
