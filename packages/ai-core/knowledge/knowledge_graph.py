"""
NexusAI Knowledge Graph Service
Provides entity and relationship operations for knowledge graph

Creator: Hasibul Only
"""
import os
import sys
import json
import uuid
import psycopg2
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

REPO_ROOT = os.path.dirname(os.path.dirname(AI_CORE))

@dataclass
class Entity:
    id: str
    entity_name: str
    entity_type: str
    attributes: Dict[str, Any]
    confidence: float
    provenance: Dict[str, Any]

@dataclass
class Relationship:
    id: str
    source_entity_id: str
    target_entity_id: str
    relationship_type: str
    attributes: Dict[str, Any]
    confidence: float
    provenance: Dict[str, Any]

class KnowledgeGraphService:
    """Knowledge graph service using semantic_memory for entities"""

    def __init__(self, db_connection=None):
        self.db_connection = db_connection
        if db_connection is None:
            self.db_connection = self._get_db_connection()

    def _get_db_connection(self):
        """Get database connection from environment"""
        env_path = os.path.join(REPO_ROOT, '.env')
        if os.path.exists(env_path):
            with open(env_path, 'r') as f:
                for line in f:
                    if line.startswith('DATABASE_URL='):
                        db_url = line.strip().split('=', 1)[1]
                        return psycopg2.connect(db_url)
        raise Exception("DATABASE_URL not found in .env")

    def _ensure_connection(self):
        """Ensure database connection is alive"""
        if self.db_connection and self.db_connection.closed:
            self.db_connection = self._get_db_connection()

    def create_entity(self, account_id: str, entity_name: str, entity_type: str,
                     attributes: Dict, confidence: float = 0.5,
                     provenance: Dict = None) -> str:
        """Create an entity in the knowledge graph"""
        self._ensure_connection()
        entity_id = str(uuid.uuid4())

        try:
            with self.db_connection.cursor() as cur:
                # Delete existing entity with same name for this account
                cur.execute("""
                    DELETE FROM nexus.semantic_memory
                    WHERE account_id = %s AND concept = %s AND concept_type = 'entity'
                """, (account_id, entity_name))

                # Store entity as a concept in semantic_memory
                entity_data = {
                    "entity_id": entity_id,
                    "attributes": attributes,
                    "confidence": confidence,
                    "provenance": provenance or {}
                }

                cur.execute("""
                    INSERT INTO nexus.semantic_memory
                    (id, account_id, concept, concept_type, attributes, confidence, created_at, updated_at)
                    VALUES (%s, %s, %s, 'entity', %s, %s, clock_timestamp(), clock_timestamp())
                """, (entity_id, account_id, entity_name, json.dumps(entity_data), confidence))
                self.db_connection.commit()

            print(f"[KnowledgeGraph] Created entity: {entity_name} ({entity_id})")
            return entity_id
        except Exception as e:
            self.db_connection.rollback()
            print(f"[KnowledgeGraph] ERROR creating entity: {e}")
            raise

    def create_relationship(self, account_id: str, source_entity: str, target_entity: str,
                          relationship_type: str, attributes: Dict = None,
                          confidence: float = 0.5, provenance: Dict = None) -> str:
        """Create a relationship between entities"""
        self._ensure_connection()
        relationship_id = str(uuid.uuid4())

        try:
            with self.db_connection.cursor() as cur:
                # Store relationship as a concept with relationship metadata
                rel_key = f"rel:{source_entity}:{relationship_type}:{target_entity}"
                rel_data = {
                    "relationship_id": relationship_id,
                    "source_entity": source_entity,
                    "target_entity": target_entity,
                    "relationship_type": relationship_type,
                    "attributes": attributes or {},
                    "confidence": confidence,
                    "provenance": provenance or {}
                }

                # Delete existing relationship
                cur.execute("""
                    DELETE FROM nexus.semantic_memory
                    WHERE account_id = %s AND concept = %s AND concept_type = 'relationship'
                """, (account_id, rel_key))

                cur.execute("""
                    INSERT INTO nexus.semantic_memory
                    (id, account_id, concept, concept_type, attributes, confidence, created_at, updated_at)
                    VALUES (%s, %s, %s, 'relationship', %s, %s, clock_timestamp(), clock_timestamp())
                """, (relationship_id, account_id, rel_key, json.dumps(rel_data), confidence))
                self.db_connection.commit()

            print(f"[KnowledgeGraph] Created relationship: {source_entity} -> {target_entity}")
            return relationship_id
        except Exception as e:
            self.db_connection.rollback()
            print(f"[KnowledgeGraph] ERROR creating relationship: {e}")
            raise

    def get_entity(self, account_id: str, entity_name: str) -> Optional[Entity]:
        """Retrieve an entity by name"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT id, concept, attributes, confidence
                    FROM nexus.semantic_memory
                    WHERE account_id = %s AND concept = %s AND concept_type = 'entity'
                    LIMIT 1
                """, (account_id, entity_name))
                row = cur.fetchone()
                if row:
                    attrs = row[2]
                    if isinstance(attrs, str):
                        attrs = json.loads(attrs)
                    return Entity(
                        id=str(row[0]),
                        entity_name=row[1],
                        entity_type="entity",
                        attributes=attrs.get("attributes", {}),
                        confidence=float(row[3]),
                        provenance=attrs.get("provenance", {})
                    )
            return None
        except Exception as e:
            print(f"[KnowledgeGraph] ERROR getting entity: {e}")
            return None

    def get_relationships(self, account_id: str, entity_name: str) -> List[Relationship]:
        """Get all relationships for an entity"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT id, concept, attributes, confidence
                    FROM nexus.semantic_memory
                    WHERE account_id = %s AND concept_type = 'relationship'
                    AND (concept LIKE %s OR concept LIKE %s)
                """, (account_id, f"rel:{entity_name}:%", f"rel:%:{entity_name}"))

                rows = cur.fetchall()
                relationships = []
                for row in rows:
                    attrs = row[2]
                    if isinstance(attrs, str):
                        attrs = json.loads(attrs)
                    relationships.append(Relationship(
                        id=str(row[0]),
                        source_entity_id=attrs.get("source_entity"),
                        target_entity_id=attrs.get("target_entity"),
                        relationship_type=attrs.get("relationship_type"),
                        attributes=attrs.get("attributes", {}),
                        confidence=float(row[3]),
                        provenance=attrs.get("provenance", {})
                    ))
            print(f"[KnowledgeGraph] Found {len(relationships)} relationships for {entity_name}")
            return relationships
        except Exception as e:
            print(f"[KnowledgeGraph] ERROR getting relationships: {e}")
            return []

    def traverse_graph(self, account_id: str, start_entity: str, max_depth: int = 2) -> Dict:
        """Traverse the graph from a starting entity"""
        self._ensure_connection()
        graph = {"nodes": {}, "edges": []}
        visited = set()

        def traverse(entity_name: str, depth: int):
            if depth > max_depth or entity_name in visited:
                return

            visited.add(entity_name)

            # Get entity
            entity = self.get_entity(account_id, entity_name)
            if entity:
                graph["nodes"][entity_name] = {
                    "type": entity.entity_type,
                    "attributes": entity.attributes
                }

            # Get relationships
            relationships = self.get_relationships(account_id, entity_name)
            for rel in relationships:
                if rel.source_entity_id not in graph["nodes"]:
                    graph["nodes"][rel.source_entity_id] = {"type": "entity", "attributes": {}}
                if rel.target_entity_id not in graph["nodes"]:
                    graph["nodes"][rel.target_entity_id] = {"type": "entity", "attributes": {}}

                graph["edges"].append({
                    "source": rel.source_entity_id,
                    "target": rel.target_entity_id,
                    "type": rel.relationship_type,
                    "confidence": rel.confidence
                })

                # Traverse connected entities
                if rel.source_entity_id == entity_name:
                    traverse(rel.target_entity_id, depth + 1)
                elif rel.target_entity_id == entity_name:
                    traverse(rel.source_entity_id, depth + 1)

        traverse(start_entity, 0)
        return graph

if __name__ == "__main__":
    print("=" * 60)
    print("Knowledge Graph Service Test")
    print("=" * 60)

    try:
        service = KnowledgeGraphService()

        # Get a real account ID from database
        with service.db_connection.cursor() as cur:
            cur.execute("SELECT id FROM nexus.accounts LIMIT 1")
            row = cur.fetchone()
            if row:
                account_id = str(row[0])
            else:
                raise Exception("No accounts found in database")

        print(f"Using account_id: {account_id}")

        # Create entities
        nexus_id = service.create_entity(account_id, "NexusAI", "system",
            {"description": "Independent AI brain", "type": "platform"}, 0.9)
        print(f"Created NexusAI entity: {nexus_id}")

        model_id = service.create_entity(account_id, "Neural Model", "component",
            {"description": "Transformer-based model", "parameters": "34M"}, 0.8)
        print(f"Created Neural Model entity: {model_id}")

        memory_id = service.create_entity(account_id, "Memory System", "component",
            {"description": "Persistent memory storage", "type": "PostgreSQL"}, 0.85)
        print(f"Created Memory System entity: {memory_id}")

        # Create relationships
        rel1 = service.create_relationship(account_id, "NexusAI", "Neural Model",
            "contains", {"since": "2024"}, 0.9)
        print(f"Created relationship 1: {rel1}")

        rel2 = service.create_relationship(account_id, "NexusAI", "Memory System",
            "uses", {"purpose": "persistence"}, 0.95)
        print(f"Created relationship 2: {rel2}")

        rel3 = service.create_relationship(account_id, "Neural Model", "Memory System",
            "saves_to", {"type": "checkpoint"}, 0.7)
        print(f"Created relationship 3: {rel3}")

        # Retrieve entity
        entity = service.get_entity(account_id, "NexusAI")
        if entity:
            print(f"Retrieved entity: {entity.entity_name}")

        # Get relationships
        rels = service.get_relationships(account_id, "NexusAI")
        print(f"Relationships for NexusAI: {len(rels)}")

        # Traverse graph
        graph = service.traverse_graph(account_id, "NexusAI", max_depth=2)
        print(f"Graph traversal: {len(graph['nodes'])} nodes, {len(graph['edges'])} edges")
        print(f"Nodes: {list(graph['nodes'].keys())}")

        print("\n" + "=" * 60)
        print("Knowledge Graph Service Test Complete")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if service and service.db_connection and not service.db_connection.closed:
            service.db_connection.close()
            print("Database connection closed")
