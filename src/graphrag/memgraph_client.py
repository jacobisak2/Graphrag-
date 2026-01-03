"""Memgraph database client for GraphRAG."""
from typing import List, Dict, Any, Optional
from gqlalchemy import Memgraph
from loguru import logger
from config import settings
from src.models.schemas import Entity, Relationship, GraphNode, GraphRelationship


class MemgraphClient:
    """Client for interacting with Memgraph database."""

    def __init__(self):
        """Initialize Memgraph connection."""
        self.client = Memgraph(
            host=settings.memgraph_host,
            port=settings.memgraph_port,
            username=settings.memgraph_username if settings.memgraph_username else None,
            password=settings.memgraph_password if settings.memgraph_password else None,
        )
        logger.info("Memgraph client initialized")

    def create_indexes(self):
        """Create indexes for better performance."""
        try:
            # Create index on Entity id
            self.client.execute("CREATE INDEX ON :Entity(id);")
            # Create index on Chunk id
            self.client.execute("CREATE INDEX ON :Chunk(id);")
            # Create index on Document id
            self.client.execute("CREATE INDEX ON :Document(id);")
            logger.info("Indexes created successfully")
        except Exception as e:
            logger.warning(f"Indexes might already exist: {e}")

    def add_entity(self, entity: Entity) -> bool:
        """Add an entity to the graph."""
        try:
            query = """
            MERGE (e:Entity {id: $id})
            SET e.name = $name,
                e.type = $type,
                e.description = $description,
                e.properties = $properties
            RETURN e
            """
            self.client.execute(
                query,
                {
                    "id": entity.id,
                    "name": entity.name,
                    "type": entity.type,
                    "description": entity.description,
                    "properties": entity.properties,
                },
            )
            logger.debug(f"Entity added: {entity.name}")
            return True
        except Exception as e:
            logger.error(f"Error adding entity: {e}")
            return False

    def add_relationship(self, relationship: Relationship) -> bool:
        """Add a relationship between entities."""
        try:
            query = """
            MATCH (source:Entity {id: $source_id})
            MATCH (target:Entity {id: $target_id})
            MERGE (source)-[r:RELATES {type: $relation_type}]->(target)
            SET r.properties = $properties,
                r.weight = $weight
            RETURN r
            """
            self.client.execute(
                query,
                {
                    "source_id": relationship.source_id,
                    "target_id": relationship.target_id,
                    "relation_type": relationship.relation_type,
                    "properties": relationship.properties,
                    "weight": relationship.weight,
                },
            )
            logger.debug(f"Relationship added: {relationship.relation_type}")
            return True
        except Exception as e:
            logger.error(f"Error adding relationship: {e}")
            return False

    def add_document_node(
        self, doc_id: str, title: str, doc_type: str, source: str, metadata: Dict[str, Any]
    ) -> bool:
        """Add a document node to the graph."""
        try:
            query = """
            MERGE (d:Document {id: $doc_id})
            SET d.title = $title,
                d.doc_type = $doc_type,
                d.source = $source,
                d.metadata = $metadata
            RETURN d
            """
            self.client.execute(
                query,
                {
                    "doc_id": doc_id,
                    "title": title,
                    "doc_type": doc_type,
                    "source": source,
                    "metadata": metadata,
                },
            )
            logger.debug(f"Document node added: {title}")
            return True
        except Exception as e:
            logger.error(f"Error adding document node: {e}")
            return False

    def add_chunk_node(
        self, chunk_id: str, doc_id: str, content: str, chunk_index: int, metadata: Dict[str, Any]
    ) -> bool:
        """Add a chunk node and link it to document."""
        try:
            query = """
            MATCH (d:Document {id: $doc_id})
            MERGE (c:Chunk {id: $chunk_id})
            SET c.content = $content,
                c.chunk_index = $chunk_index,
                c.metadata = $metadata
            MERGE (c)-[:BELONGS_TO]->(d)
            RETURN c
            """
            self.client.execute(
                query,
                {
                    "chunk_id": chunk_id,
                    "doc_id": doc_id,
                    "content": content,
                    "chunk_index": chunk_index,
                    "metadata": metadata,
                },
            )
            logger.debug(f"Chunk node added: {chunk_id}")
            return True
        except Exception as e:
            logger.error(f"Error adding chunk node: {e}")
            return False

    def link_entity_to_chunk(self, entity_id: str, chunk_id: str) -> bool:
        """Link an entity to a chunk where it was mentioned."""
        try:
            query = """
            MATCH (e:Entity {id: $entity_id})
            MATCH (c:Chunk {id: $chunk_id})
            MERGE (e)-[:MENTIONED_IN]->(c)
            RETURN e, c
            """
            self.client.execute(query, {"entity_id": entity_id, "chunk_id": chunk_id})
            return True
        except Exception as e:
            logger.error(f"Error linking entity to chunk: {e}")
            return False

    def find_entities_by_type(self, entity_type: str) -> List[Entity]:
        """Find all entities of a specific type."""
        try:
            query = "MATCH (e:Entity {type: $entity_type}) RETURN e"
            results = self.client.execute_and_fetch(query, {"entity_type": entity_type})
            entities = []
            for record in results:
                node = record["e"]
                entities.append(
                    Entity(
                        id=node._properties.get("id"),
                        name=node._properties.get("name"),
                        type=node._properties.get("type"),
                        properties=node._properties.get("properties", {}),
                        description=node._properties.get("description"),
                    )
                )
            return entities
        except Exception as e:
            logger.error(f"Error finding entities: {e}")
            return []

    def find_related_entities(
        self, entity_id: str, relation_type: Optional[str] = None, max_depth: int = 2
    ) -> List[Entity]:
        """Find entities related to a given entity."""
        try:
            if relation_type:
                query = f"""
                MATCH (e:Entity {{id: $entity_id}})-[r:RELATES*1..{max_depth}]-(related:Entity)
                WHERE r.type = $relation_type
                RETURN DISTINCT related
                """
                results = self.client.execute_and_fetch(
                    query, {"entity_id": entity_id, "relation_type": relation_type}
                )
            else:
                query = f"""
                MATCH (e:Entity {{id: $entity_id}})-[*1..{max_depth}]-(related:Entity)
                RETURN DISTINCT related
                """
                results = self.client.execute_and_fetch(query, {"entity_id": entity_id})

            entities = []
            for record in results:
                node = record["related"]
                entities.append(
                    Entity(
                        id=node._properties.get("id"),
                        name=node._properties.get("name"),
                        type=node._properties.get("type"),
                        properties=node._properties.get("properties", {}),
                        description=node._properties.get("description"),
                    )
                )
            return entities
        except Exception as e:
            logger.error(f"Error finding related entities: {e}")
            return []

    def get_entity_context(self, entity_id: str) -> Dict[str, Any]:
        """Get full context for an entity including chunks and relationships."""
        try:
            query = """
            MATCH (e:Entity {id: $entity_id})
            OPTIONAL MATCH (e)-[:MENTIONED_IN]->(c:Chunk)-[:BELONGS_TO]->(d:Document)
            OPTIONAL MATCH (e)-[r:RELATES]-(related:Entity)
            RETURN e, collect(DISTINCT c) as chunks, collect(DISTINCT d) as documents,
                   collect(DISTINCT {entity: related, relation: r}) as relationships
            """
            result = list(self.client.execute_and_fetch(query, {"entity_id": entity_id}))

            if not result:
                return {}

            record = result[0]
            return {
                "entity": record["e"]._properties,
                "chunks": [c._properties for c in record["chunks"] if c],
                "documents": [d._properties for d in record["documents"] if d],
                "relationships": [
                    {
                        "entity": rel["entity"]._properties if rel["entity"] else None,
                        "relation": rel["relation"]._properties if rel["relation"] else None,
                    }
                    for rel in record["relationships"]
                    if rel["entity"]
                ],
            }
        except Exception as e:
            logger.error(f"Error getting entity context: {e}")
            return {}

    def search_entities_by_name(self, name_pattern: str) -> List[Entity]:
        """Search entities by name pattern."""
        try:
            query = """
            MATCH (e:Entity)
            WHERE e.name CONTAINS $pattern
            RETURN e
            """
            results = self.client.execute_and_fetch(query, {"pattern": name_pattern})
            entities = []
            for record in results:
                node = record["e"]
                entities.append(
                    Entity(
                        id=node._properties.get("id"),
                        name=node._properties.get("name"),
                        type=node._properties.get("type"),
                        properties=node._properties.get("properties", {}),
                        description=node._properties.get("description"),
                    )
                )
            return entities
        except Exception as e:
            logger.error(f"Error searching entities: {e}")
            return []

    def get_chunks_by_document(self, doc_id: str) -> List[Dict[str, Any]]:
        """Get all chunks for a document."""
        try:
            query = """
            MATCH (c:Chunk)-[:BELONGS_TO]->(d:Document {id: $doc_id})
            RETURN c
            ORDER BY c.chunk_index
            """
            results = self.client.execute_and_fetch(query, {"doc_id": doc_id})
            return [record["c"]._properties for record in results]
        except Exception as e:
            logger.error(f"Error getting chunks: {e}")
            return []

    def clear_database(self):
        """Clear all data from the database. Use with caution!"""
        try:
            self.client.execute("MATCH (n) DETACH DELETE n")
            logger.warning("Database cleared")
        except Exception as e:
            logger.error(f"Error clearing database: {e}")

    def get_graph_statistics(self) -> Dict[str, int]:
        """Get statistics about the graph."""
        try:
            stats = {}

            # Count entities
            result = list(self.client.execute_and_fetch("MATCH (e:Entity) RETURN count(e) as count"))
            stats["entities"] = result[0]["count"] if result else 0

            # Count documents
            result = list(self.client.execute_and_fetch("MATCH (d:Document) RETURN count(d) as count"))
            stats["documents"] = result[0]["count"] if result else 0

            # Count chunks
            result = list(self.client.execute_and_fetch("MATCH (c:Chunk) RETURN count(c) as count"))
            stats["chunks"] = result[0]["count"] if result else 0

            # Count relationships
            result = list(self.client.execute_and_fetch("MATCH ()-[r]->() RETURN count(r) as count"))
            stats["relationships"] = result[0]["count"] if result else 0

            return stats
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}
