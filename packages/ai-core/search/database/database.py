"""
NexusAI Search Database

Local SQLite database for storing indexed documents.
No external database services.
"""

import sqlite3
from typing import List, Dict, Optional, Any
from pathlib import Path
from datetime import datetime
import json


class SearchDatabase:
    """
    SQLite database for storing indexed documents and search index.
    Local-only, no external database services.
    """

    def __init__(self, db_path: str = "nexusai_search.db"):
        self.db_path = db_path
        self.conn = None
        self._initialize()

    def _initialize(self):
        """Initialize database schema"""
        self.conn = sqlite3.connect(self.db_path)
        self._create_tables()

    def _create_tables(self):
        """Create database tables"""
        cursor = self.conn.cursor()

        # Documents table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                url TEXT UNIQUE NOT NULL,
                title TEXT,
                content TEXT,
                language TEXT,
                checksum TEXT,
                crawl_date TIMESTAMP,
                indexed_date TIMESTAMP,
                chunk_count INTEGER
            )
        """)

        # Chunks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
                id TEXT PRIMARY KEY,
                document_id TEXT NOT NULL,
                position INTEGER,
                text TEXT,
                token_count INTEGER,
                FOREIGN KEY (document_id) REFERENCES documents(id)
            )
        """)

        # Inverted index table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS inverted_index (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                term TEXT NOT NULL,
                document_id TEXT NOT NULL,
                chunk_id TEXT,
                frequency INTEGER,
                position INTEGER,
                FOREIGN KEY (document_id) REFERENCES documents(id)
            )
        """)

        # Metadata table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS metadata (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)

        # Create indexes for faster search
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_term ON inverted_index(term)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_document ON inverted_index(document_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_document_id ON chunks(document_id)")

        self.conn.commit()

    def insert_document(self, document_id: str, url: str, title: str,
                       content: str, language: str, checksum: str,
                       chunk_count: int) -> bool:
        """Insert document into database"""
        try:
            cursor = self.conn.cursor()
            now = datetime.now().isoformat()
            cursor.execute("""
                INSERT OR REPLACE INTO documents
                (id, url, title, content, language, checksum, crawl_date, indexed_date, chunk_count)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (document_id, url, title, content, language, checksum, now, now, chunk_count))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"[Database] Error inserting document: {e}")
            return False

    def insert_chunk(self, chunk_id: str, document_id: str, position: int,
                    text: str, token_count: int) -> bool:
        """Insert chunk into database"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO chunks
                (id, document_id, position, text, token_count)
                VALUES (?, ?, ?, ?, ?)
            """, (chunk_id, document_id, position, text, token_count))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"[Database] Error inserting chunk: {e}")
            return False

    def insert_index_entry(self, term: str, document_id: str, chunk_id: str,
                          frequency: int, position: int) -> bool:
        """Insert inverted index entry"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO inverted_index
                (term, document_id, chunk_id, frequency, position)
                VALUES (?, ?, ?, ?, ?)
            """, (term, document_id, chunk_id, frequency, position))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"[Database] Error inserting index entry: {e}")
            return False

    def get_document(self, document_id: str) -> Optional[Dict]:
        """Get document by ID"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id, url, title, content, language, checksum, crawl_date, indexed_date, chunk_count
            FROM documents WHERE id = ?
        """, (document_id,))
        row = cursor.fetchone()
        if row:
            return {
                'id': row[0],
                'url': row[1],
                'title': row[2],
                'content': row[3],
                'language': row[4],
                'checksum': row[5],
                'crawl_date': row[6],
                'indexed_date': row[7],
                'chunk_count': row[8]
            }
        return None

    def get_chunks(self, document_id: str) -> List[Dict]:
        """Get all chunks for a document"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id, document_id, position, text, token_count
            FROM chunks WHERE document_id = ? ORDER BY position
        """, (document_id,))
        rows = cursor.fetchall()
        return [
            {
                'id': row[0],
                'document_id': row[1],
                'position': row[2],
                'text': row[3],
                'token_count': row[4]
            }
            for row in rows
        ]

    def search_index(self, terms: List[str]) -> List[Dict]:
        """
        Search inverted index for terms.

        Args:
            terms: List of search terms

        Returns:
            List of matching index entries
        """
        cursor = self.conn.cursor()
        placeholders = ','.join(['?' for _ in terms])
        cursor.execute(f"""
            SELECT term, document_id, chunk_id, frequency, position
            FROM inverted_index WHERE term IN ({placeholders})
        """, terms)
        rows = cursor.fetchall()
        return [
            {
                'term': row[0],
                'document_id': row[1],
                'chunk_id': row[2],
                'frequency': row[3],
                'position': row[4]
            }
            for row in rows
        ]

    def get_all_documents(self) -> List[Dict]:
        """Get all documents"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id, url, title, language, crawl_date, chunk_count
            FROM documents
        """)
        rows = cursor.fetchall()
        return [
            {
                'id': row[0],
                'url': row[1],
                'title': row[2],
                'language': row[3],
                'crawl_date': row[4],
                'chunk_count': row[5]
            }
            for row in rows
        ]

    def get_stats(self) -> Dict[str, int]:
        """Get database statistics"""
        cursor = self.conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM documents")
        doc_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM chunks")
        chunk_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM inverted_index")
        index_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(DISTINCT term) FROM inverted_index")
        term_count = cursor.fetchone()[0]

        return {
            'documents': doc_count,
            'chunks': chunk_count,
            'index_entries': index_count,
            'unique_terms': term_count
        }

    def set_metadata(self, key: str, value: str):
        """Set metadata value"""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO metadata (key, value) VALUES (?, ?)
        """, (key, value))
        self.conn.commit()

    def get_metadata(self, key: str) -> Optional[str]:
        """Get metadata value"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT value FROM metadata WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row[0] if row else None

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
