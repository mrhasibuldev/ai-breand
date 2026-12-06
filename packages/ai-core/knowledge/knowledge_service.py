"""
NexusAI Knowledge Service
Provides document ingestion, storage, and retrieval for knowledge base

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
class Document:
    id: str
    source_id: str
    content_hash: str
    title: str
    content: str
    language: str
    trust_level: str
    metadata: Dict[str, Any]

@dataclass
class DocumentChunk:
    id: str
    document_id: str
    chunk_index: int
    content: str
    content_hash: str
    metadata: Dict[str, Any]

class KnowledgeService:
    """Knowledge storage and retrieval service"""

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

    def check_ownership(self, document_id: str, account_id: str) -> bool:
        """Check if a document belongs to the given account"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT account_id FROM nexus.documents
                    WHERE id = %s
                """, (document_id,))
                row = cur.fetchone()
                if not row:
                    return False
                return row[0] == account_id
        except Exception as e:
            print(f"[KnowledgeService] Ownership check error: {e}")
            return False

    def ingest_document(self, account_id: str, source_id: str = None, title: str = None,
                       content: str = None, language: str = "en",
                       trust_level: str = "TIER_1", metadata: Dict = None) -> str:
        """Ingest a document into the knowledge base"""
        self._ensure_connection()
        import hashlib
        content_hash = hashlib.sha256(content.encode()).hexdigest()

        # Check if document already exists
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("SELECT id FROM nexus.documents WHERE content_hash = %s", (content_hash,))
                row = cur.fetchone()
                if row:
                    print(f"[KnowledgeService] Document already exists: {row[0]}")
                    return str(row[0])
        except:
            pass

        document_id = str(uuid.uuid4())
        word_count = len(content.split())
        char_count = len(content)

        try:
            with self.db_connection.cursor() as cur:
                # Insert document with all required fields (use allowed enum values)
                # source_id can be NULL if no knowledge source exists
                cur.execute("""
                    INSERT INTO nexus.documents
                    (id, source_id, content_hash, title, content, language, trust_level,
                     quality_score, information_lifetime, word_count, char_count,
                     status, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, 1.0, 'STATIC', %s, %s,
                            'active', clock_timestamp(), clock_timestamp())
                """, (document_id, source_id, content_hash, title, content, language, trust_level,
                     word_count, char_count))
                self.db_connection.commit()

            print(f"[KnowledgeService] Ingested document: {title} ({document_id})")
            return document_id
        except Exception as e:
            self.db_connection.rollback()
            print(f"[KnowledgeService] ERROR ingesting document: {e}")
            raise

    def chunk_document(self, document_id: str, chunk_size: int = 500,
                      overlap: int = 50) -> List[str]:
        """Chunk a document into smaller pieces"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("SELECT content FROM nexus.documents WHERE id = %s", (document_id,))
                row = cur.fetchone()
                if not row:
                    raise Exception(f"Document {document_id} not found")

                content = row[0]
                chunks = []
                start = 0
                index = 0

                while start < len(content):
                    end = start + chunk_size
                    chunk = content[start:end]
                    chunks.append(chunk)
                    start = end - overlap
                    index += 1

                return chunks
        except Exception as e:
            print(f"[KnowledgeService] ERROR chunking document: {e}")
            return []

    def store_chunks(self, document_id: str, chunks: List[str]) -> List[str]:
        """Store document chunks in database"""
        self._ensure_connection()
        import hashlib

        chunk_ids = []
        try:
            with self.db_connection.cursor() as cur:
                # Get document length for position calculation
                cur.execute("SELECT content FROM nexus.documents WHERE id = %s", (document_id,))
                row = cur.fetchone()
                if not row:
                    raise Exception(f"Document {document_id} not found")
                doc_length = len(row[0])

                for i, chunk in enumerate(chunks):
                    chunk_id = str(uuid.uuid4())
                    content_hash = hashlib.sha256(chunk.encode()).hexdigest()
                    # Calculate position as ratio in document (0.0 to 1.0)
                    position = (i * 100) / len(chunks) / 100.0 if len(chunks) > 0 else 0.0

                    cur.execute("""
                        INSERT INTO nexus.document_chunks
                        (id, document_id, chunk_index, content, content_hash, position_in_document, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s, clock_timestamp(), clock_timestamp())
                    """, (chunk_id, document_id, i, chunk, content_hash, position))
                    chunk_ids.append(chunk_id)

                self.db_connection.commit()

            print(f"[KnowledgeService] Stored {len(chunks)} chunks for document {document_id}")
            return chunk_ids
        except Exception as e:
            self.db_connection.rollback()
            print(f"[KnowledgeService] ERROR storing chunks: {e}")
            raise

    def retrieve_document(self, document_id: str) -> Optional[Document]:
        """Retrieve a document by ID"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT id, source_id, content_hash, title, content, language, trust_level
                    FROM nexus.documents
                    WHERE id = %s AND status = 'active' AND deleted_at IS NULL
                """, (document_id,))
                row = cur.fetchone()
                if row:
                    return Document(
                        id=str(row[0]),
                        source_id=str(row[1]) if row[1] else None,
                        content_hash=row[2],
                        title=row[3],
                        content=row[4],
                        language=row[5],
                        trust_level=row[6],
                        metadata={}
                    )
            return None
        except Exception as e:
            print(f"[KnowledgeService] ERROR retrieving document: {e}")
            return None

    def search_knowledge(self, account_id: str, query: str, limit: int = 5) -> List[Dict]:
        """Search knowledge base using lexical search (no vector embeddings yet)"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                # Search both documents and chunks
                cur.execute("""
                    SELECT d.id, d.title, d.content, d.language, d.trust_level,
                           d.created_at, dc.chunk_index, dc.content as chunk_content
                    FROM nexus.documents d
                    LEFT JOIN nexus.document_chunks dc ON d.id = dc.document_id
                    WHERE d.status = 'active' AND d.deleted_at IS NULL
                    AND (d.title ILIKE %s OR d.content ILIKE %s OR dc.content ILIKE %s)
                    ORDER BY d.created_at DESC
                    LIMIT %s
                """, (f"%{query}%", f"%{query}%", f"%{query}%", limit * 2))

                rows = cur.fetchall()
                results = []
                seen_docs = set()

                for row in rows:
                    doc_id = str(row[0])
                    if doc_id not in seen_docs:
                        results.append({
                            "document_id": doc_id,
                            "title": row[1],
                            "content": row[2][:500] + "..." if len(row[2]) > 500 else row[2],
                            "language": row[3],
                            "trust_level": row[4],
                            "created_at": row[5].isoformat() if row[5] else None
                        })
                        seen_docs.add(doc_id)
                        if len(results) >= limit:
                            break

            print(f"[KnowledgeService] Found {len(results)} documents for query: {query}")
            return results
        except Exception as e:
            print(f"[KnowledgeService] ERROR searching knowledge: {e}")
            return []

    def delete_document(self, document_id: str, authorized: bool = False) -> bool:
        """Soft delete a document"""
        if not authorized:
            raise PermissionError("Not authorized to delete document")
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    UPDATE nexus.documents
                    SET status = 'deleted', deleted_at = clock_timestamp()
                    WHERE id = %s
                """, (document_id,))
                self.db_connection.commit()
            print(f"[KnowledgeService] Deleted document {document_id}")
            return True
        except Exception as e:
            self.db_connection.rollback()
            print(f"[KnowledgeService] ERROR deleting document: {e}")
            return False

if __name__ == "__main__":
    print("=" * 60)
    print("Knowledge Service Test")
    print("=" * 60)

    try:
        service = KnowledgeService()

        # Test document ingestion
        test_doc = """
        NexusAI is an independent artificial intelligence brain.
        It is not just a chatbot but a comprehensive AI ecosystem.
        The system includes multiple neural models, memory systems, and knowledge graphs.
        Stage B implementation focuses on database, memory, and knowledge systems.
        All components are integrated with PostgreSQL for persistent storage.
        """

        doc_id = service.ingest_document(
            account_id="test-account",
            source_id=None,  # No knowledge source yet
            title="NexusAI Overview",
            content=test_doc,
            language="en",
            trust_level="TIER_1"
        )
        print(f"Ingested document: {doc_id}")

        # Test chunking
        chunks = service.chunk_document(doc_id, chunk_size=100)
        print(f"Created {len(chunks)} chunks")

        # Test storing chunks
        chunk_ids = service.store_chunks(doc_id, chunks)
        print(f"Stored {len(chunk_ids)} chunks")

        # Test retrieval
        doc = service.retrieve_document(doc_id)
        if doc:
            print(f"Retrieved document: {doc.title}")

        # Test search
        results = service.search_knowledge("test-account", "NexusAI", limit=3)
        print(f"Search results: {len(results)} documents")
        for r in results:
            print(f"  - {r['title']}")

        print("\n" + "=" * 60)
        print("Knowledge Service Test Complete")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if service and service.db_connection and not service.db_connection.closed:
            service.db_connection.close()
            print("Database connection closed")
