"""
NexusAI Search Engine — Main Integration

Integrates all search components into a unified search engine.
No external search APIs.
"""

from typing import List, Dict, Optional
from pathlib import Path

from .crawler import WebCrawler, CrawlConfig
from .extractor import HTMLExtractor
from .processor import DocumentProcessor
from .database import SearchDatabase
from .indexer import SearchIndex
from .query import QueryProcessor
from .ranking import RankingEngine


class NexusAISearch:
    """
    Main NexusAI Search Engine.
    Integrates crawler, extractor, processor, database, index, query, and ranking.
    No external search APIs — entirely self-developed.
    """

    def __init__(self, db_path: str = "nexusai_search.db"):
        """
        Initialize search engine.

        Args:
            db_path: Path to SQLite database
        """
        # Initialize components
        self.crawler = WebCrawler()
        self.extractor = HTMLExtractor()
        self.processor = DocumentProcessor()
        self.database = SearchDatabase(db_path)
        self.index = SearchIndex()
        self.query_processor = QueryProcessor()
        self.ranking_engine = RankingEngine()

        # Load existing index if available
        self._load_index()

    def _load_index(self):
        """Load search index from database"""
        # Rebuild index from database
        documents = self.database.get_all_documents()
        for doc in documents:
            chunks = self.database.get_chunks(doc['id'])
            for chunk in chunks:
                # Reconstruct tokens (simplified)
                tokens = chunk['text'].split()
                self.index.add_document(doc['id'], tokens, chunk['id'])

        print(f"[SearchEngine] Loaded {len(documents)} documents into index")

    def crawl_and_index(self, seed_urls: List[str], max_pages: int = 100):
        """
        Crawl websites and index content.

        Args:
            seed_urls: Starting URLs
            max_pages: Maximum pages to crawl
        """
        print(f"[SearchEngine] Starting crawl from {len(seed_urls)} seed URLs")

        # Crawl
        crawled = self.crawler.crawl(seed_urls, max_pages=max_pages)

        print(f"[SearchEngine] Crawled {len(crawled)} pages")

        # Process each page
        for url, html in crawled.items():
            # Extract content
            extracted = self.extractor.extract(html, url)

            # Process document
            processed = self.processor.process(
                url=url,
                title=extracted.title,
                content=extracted.content
            )

            # Store in database
            self.database.insert_document(
                document_id=processed.document_id,
                url=processed.url,
                title=processed.title,
                content=processed.content,
                language=processed.language,
                checksum=processed.checksum,
                chunk_count=len(processed.chunks)
            )

            # Store chunks
            for chunk in processed.chunks:
                self.database.insert_chunk(
                    chunk_id=chunk['chunk_id'],
                    document_id=processed.document_id,
                    position=chunk['position'],
                    text=chunk['text'],
                    token_count=chunk['token_count']
                )

                # Add to index
                self.index.add_document(
                    document_id=processed.document_id,
                    tokens=chunk['tokens'],
                    chunk_id=chunk['chunk_id']
                )

                # Add to inverted index
                for i, token in enumerate(chunk['tokens']):
                    self.database.insert_index_entry(
                        term=token,
                        document_id=processed.document_id,
                        chunk_id=chunk['chunk_id'],
                        frequency=chunk['tokens'].count(token),
                        position=i
                    )

        print(f"[SearchEngine] Indexing complete")

    def search(self, query: str, top_k: int = 10) -> List[Dict]:
        """
        Search for documents matching query.

        Args:
            query: Search query
            top_k: Number of results to return

        Returns:
            List of search results
        """
        # Process query
        processed_query = self.query_processor.process(query)

        # Search index
        index_results = self.index.search(processed_query.tokens, top_k=top_k * 2)

        # Retrieve full documents
        results = []
        for result in index_results:
            doc = self.database.get_document(result.document_id)
            if doc:
                chunks = self.database.get_chunks(result.document_id)
                if chunks:
                    chunk = chunks[0]  # Get first chunk for snippet
                    results.append({
                        'document_id': result.document_id,
                        'chunk_id': chunk['id'],
                        'text': chunk['text'],
                        'url': doc['url'],
                        'title': doc['title'],
                        'score': result.score,
                        'doc_length': doc['chunk_count'],
                        'crawl_date': doc['crawl_date'],
                        'metadata': result.metadata
                    })

        # Rank results
        index_stats = self.index.get_index_stats()
        ranked = self.ranking_engine.rank(results, processed_query.tokens, index_stats)

        # Format for output
        formatted_results = []
        for r in ranked[:top_k]:
            formatted_results.append({
                'title': r.title,
                'url': r.url,
                'snippet': r.text[:200] + '...' if len(r.text) > 200 else r.text,
                'score': r.final_score,
                'metadata': {
                    'bm25_score': r.bm25_score,
                    'tfidf_score': r.tfidf_score,
                    'freshness_score': r.freshness_score,
                    'matching_terms': r.metadata.get('matching_terms', [])
                }
            })

        return formatted_results

    def get_stats(self) -> Dict:
        """Get search engine statistics"""
        db_stats = self.database.get_stats()
        index_stats = self.index.get_index_stats()
        crawler_stats = self.crawler.get_stats()

        return {
            'database': db_stats,
            'index': index_stats,
            'crawler': crawler_stats
        }

    def close(self):
        """Close database connection"""
        self.database.close()
