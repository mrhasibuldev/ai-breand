"""
NexusAI Search Engine Test

Test the complete search pipeline without external APIs.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from search.engine import NexusAISearch


def test_search_engine():
    """Test NexusAI Search Engine"""
    print("="*70)
    print("NEXUSAI SEARCH ENGINE TEST")
    print("="*70)

    # Initialize search engine
    print("\n[1/5] Initializing search engine...")
    search = NexusAISearch(db_path="test_nexusai_search.db")

    # Test with sample HTML (no actual crawling)
    print("\n[2/5] Testing with sample content...")

    sample_html = """
    <html>
    <head>
        <title>NexusAI - Independent AI Search</title>
        <meta name="description" content="NexusAI is an independent AI search engine">
    </head>
    <body>
        <h1>NexusAI Search Engine</h1>
        <p>NexusAI is a genuinely independent search engine that does not use external search APIs.</p>
        <p>It has its own web crawler, HTML extractor, document processor, search index, and ranking algorithm.</p>
        <p>The search engine respects robots.txt, rate limits, and privacy requirements.</p>
    </body>
    </html>
    """

    # Extract content
    from search.extractor import HTMLExtractor
    extractor = HTMLExtractor()
    extracted = extractor.extract(sample_html, "https://example.com/nexusai")
    print(f"  Title: {extracted.title}")
    print(f"  Description: {extracted.description}")
    print(f"  Content length: {len(extracted.content)}")

    # Process document
    from search.processor import DocumentProcessor
    processor = DocumentProcessor()
    processed = processor.process(
        url="https://example.com/nexusai",
        title=extracted.title,
        content=extracted.content
    )
    print(f"  Document ID: {processed.document_id}")
    print(f"  Language: {processed.language}")
    print(f"  Chunks: {len(processed.chunks)}")

    # Test query processing
    print("\n[3/5] Testing query processing...")
    from search.query import QueryProcessor
    query_processor = QueryProcessor()

    test_queries = [
        "NexusAI search engine",
        "independent AI"
    ]

    for query in test_queries:
        processed = query_processor.process(query)
        print(f"  Query: {query}")
        print(f"    Tokens: {processed.tokens}")
        print(f"    Language: {processed.language}")

    # Test ranking
    print("\n[4/5] Testing ranking...")
    from search.ranking import RankingEngine
    ranking = RankingEngine()

    sample_results = [
        {
            'document_id': 'doc1',
            'chunk_id': 'chunk1',
            'text': 'NexusAI is an independent search engine',
            'url': 'https://example.com/nexusai',
            'title': 'NexusAI Search',
            'score': 2.5,
            'doc_length': 50,
            'crawl_date': '2026-11-26T10:00:00',
            'positions': [0, 5, 10]
        }
    ]

    ranked = ranking.rank(sample_results, ['nexusai', 'search'], {'total_docs': 10})
    print(f"  Ranked results: {len(ranked)}")
    for r in ranked:
        print(f"    Score: {r.final_score:.4f} (BM25: {r.bm25_score:.4f}, TF-IDF: {r.tfidf_score:.4f})")

    # Test search
    print("\n[5/5] Testing search...")
    query = "NexusAI search"
    results = search.search(query, top_k=5)
    print(f"  Query: {query}")
    print(f"  Results: {len(results)}")

    # Get stats
    stats = search.get_stats()
    print("\n[Stats]")
    print(f"  Documents: {stats['database']['documents']}")
    print(f"  Chunks: {stats['database']['chunks']}")
    print(f"  Index entries: {stats['database']['index_entries']}")
    print(f"  Unique terms: {stats['database']['unique_terms']}")

    # Close
    search.close()

    print("\n" + "="*70)
    print("TEST COMPLETE")
    print("="*70)


if __name__ == "__main__":
    test_search_engine()
