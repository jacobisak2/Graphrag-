"""Query engine combining graph and semantic search."""
from typing import List, Dict, Any, Optional
from loguru import logger

from src.models.schemas import QueryResult, Entity
from src.graphrag.memgraph_client import MemgraphClient
from src.graphrag.vector_store import VectorStore
from src.graphrag.llm_client import LLMClient


class QueryEngine:
    """Hybrid query engine using graph and vector search."""

    def __init__(
        self,
        memgraph_client: MemgraphClient = None,
        vector_store: VectorStore = None,
        llm_client: LLMClient = None,
    ):
        """Initialize query engine."""
        self.memgraph = memgraph_client or MemgraphClient()
        self.vector_store = vector_store or VectorStore()
        self.llm = llm_client or LLMClient()

        logger.info("Query engine initialized")

    def query(
        self,
        question: str,
        top_k: int = 10,
        use_graph_context: bool = True,
        use_query_expansion: bool = True,
        max_graph_depth: int = 2,
    ) -> QueryResult:
        """Execute a hybrid query combining semantic search and graph traversal."""
        try:
            logger.info(f"Processing query: {question}")

            # Step 1: Query expansion (optional)
            queries = [question]
            if use_query_expansion:
                expanded = self.llm.generate_query_expansion(question, num_expansions=2)
                queries.extend(expanded)
                logger.debug(f"Expanded queries: {expanded}")

            # Step 2: Semantic search across all query variations
            all_matches = []
            for query in queries:
                matches = self.vector_store.search(query, top_k=top_k)
                all_matches.extend(matches)

            # Deduplicate and sort by score
            seen_ids = set()
            unique_matches = []
            for match in all_matches:
                if match["id"] not in seen_ids:
                    seen_ids.add(match["id"])
                    unique_matches.append(match)

            unique_matches.sort(key=lambda x: x["score"], reverse=True)
            top_matches = unique_matches[:top_k]

            logger.debug(f"Found {len(top_matches)} relevant chunks")

            # Step 3: Build context from chunks
            context_parts = []
            sources = []

            for i, match in enumerate(top_matches, 1):
                metadata = match["metadata"]
                content = metadata.get("content", "")
                source = metadata.get("source", "Unknown")

                context_parts.append(f"[{i}] {content}")
                if source not in sources:
                    sources.append(source)

            # Step 4: Get graph context (optional)
            entities = []
            relationships = []

            if use_graph_context:
                # Extract keywords from question
                keywords = self.llm.extract_keywords(question, max_keywords=5)

                # Search for relevant entities
                for keyword in keywords:
                    found_entities = self.memgraph.search_entities_by_name(keyword)
                    entities.extend(found_entities)

                # Get entity contexts
                entity_contexts = []
                for entity in entities[:5]:  # Limit to top 5 entities
                    entity_context = self.memgraph.get_entity_context(entity.id)

                    if entity_context:
                        # Add entity description to context
                        entity_info = entity_context.get("entity", {})
                        entity_desc = entity_info.get("description", "")
                        if entity_desc:
                            entity_contexts.append(f"Entity: {entity.name} - {entity_desc}")

                        # Get related entities
                        related = self.memgraph.find_related_entities(entity.id, max_depth=max_graph_depth)
                        relationships.extend(
                            [
                                {
                                    "source": entity.name,
                                    "target": rel.name,
                                    "type": "RELATED",
                                }
                                for rel in related[:3]
                            ]
                        )

                if entity_contexts:
                    context_parts.append("\n--- Knowledge Graph Context ---")
                    context_parts.extend(entity_contexts)

            # Step 5: Build final context
            context = "\n\n".join(context_parts)

            # Step 6: Generate answer using LLM
            entity_dicts = [{"name": e.name, "type": e.type, "description": e.description} for e in entities]

            answer = self.llm.generate_answer(question, context, entities=entity_dicts)

            # Step 7: Calculate confidence based on match scores
            avg_score = sum(m["score"] for m in top_matches) / len(top_matches) if top_matches else 0.0
            confidence = min(avg_score, 1.0)

            result = QueryResult(
                answer=answer,
                sources=sources,
                entities=entities,
                relationships=relationships,
                confidence=confidence,
                metadata={
                    "num_chunks": len(top_matches),
                    "num_entities": len(entities),
                    "num_relationships": len(relationships),
                },
            )

            logger.info("Query completed successfully")
            return result

        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return QueryResult(
                answer="I encountered an error while processing your query.",
                sources=[],
                entities=[],
                relationships=[],
                confidence=0.0,
            )

    def query_simple(self, question: str, top_k: int = 5) -> str:
        """Simple query that returns just the answer."""
        result = self.query(question, top_k=top_k, use_graph_context=False, use_query_expansion=False)
        return result.answer

    def query_entity(self, entity_name: str) -> Dict[str, Any]:
        """Query information about a specific entity."""
        try:
            # Search for entity
            entities = self.memgraph.search_entities_by_name(entity_name)

            if not entities:
                return {"error": f"Entity '{entity_name}' not found"}

            entity = entities[0]

            # Get full context
            context = self.memgraph.get_entity_context(entity.id)

            # Get related entities
            related = self.memgraph.find_related_entities(entity.id, max_depth=2)

            return {
                "entity": {
                    "id": entity.id,
                    "name": entity.name,
                    "type": entity.type,
                    "description": entity.description,
                },
                "context": context,
                "related_entities": [{"name": e.name, "type": e.type} for e in related],
            }

        except Exception as e:
            logger.error(f"Error querying entity: {e}")
            return {"error": str(e)}

    def find_similar_documents(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Find documents similar to a query."""
        try:
            matches = self.vector_store.search(query, top_k=top_k * 3)  # Get more chunks initially

            # Group by document
            doc_scores = {}
            for match in matches:
                doc_id = match["metadata"].get("document_id")
                score = match["score"]

                if doc_id not in doc_scores:
                    doc_scores[doc_id] = {
                        "document_id": doc_id,
                        "title": match["metadata"].get("document_title", "Unknown"),
                        "source": match["metadata"].get("source", "Unknown"),
                        "max_score": score,
                        "avg_score": score,
                        "chunk_count": 1,
                    }
                else:
                    doc_scores[doc_id]["max_score"] = max(doc_scores[doc_id]["max_score"], score)
                    doc_scores[doc_id]["avg_score"] = (
                        doc_scores[doc_id]["avg_score"] * doc_scores[doc_id]["chunk_count"] + score
                    ) / (doc_scores[doc_id]["chunk_count"] + 1)
                    doc_scores[doc_id]["chunk_count"] += 1

            # Sort by average score
            sorted_docs = sorted(doc_scores.values(), key=lambda x: x["avg_score"], reverse=True)

            return sorted_docs[:top_k]

        except Exception as e:
            logger.error(f"Error finding similar documents: {e}")
            return []

    def explore_topic(self, topic: str, depth: int = 2) -> Dict[str, Any]:
        """Explore a topic by finding entities and their relationships."""
        try:
            # Find relevant entities
            entities = self.memgraph.search_entities_by_name(topic)

            if not entities:
                # Try semantic search to find relevant chunks
                matches = self.vector_store.search(topic, top_k=5)
                return {
                    "topic": topic,
                    "entities": [],
                    "message": "No entities found. Here are relevant document chunks:",
                    "chunks": [
                        {
                            "content": m["metadata"].get("content", ""),
                            "source": m["metadata"].get("source", ""),
                        }
                        for m in matches
                    ],
                }

            # Build topic graph
            topic_graph = {"topic": topic, "entities": [], "relationships": []}

            for entity in entities[:5]:
                entity_data = {
                    "name": entity.name,
                    "type": entity.type,
                    "description": entity.description,
                }

                # Find related entities
                related = self.memgraph.find_related_entities(entity.id, max_depth=depth)

                entity_data["related"] = [{"name": e.name, "type": e.type} for e in related]

                topic_graph["entities"].append(entity_data)

            return topic_graph

        except Exception as e:
            logger.error(f"Error exploring topic: {e}")
            return {"error": str(e)}

    def batch_query(self, questions: List[str], top_k: int = 5) -> List[QueryResult]:
        """Process multiple queries in batch."""
        results = []

        for question in questions:
            result = self.query(question, top_k=top_k)
            results.append(result)

        return results
