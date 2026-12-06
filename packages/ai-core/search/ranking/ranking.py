"""
NexusAI Ranking Algorithm

TF-IDF, BM25, and optional embedding-based ranking.
No external search APIs.
"""

import math
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class RankedResult:
    """Ranked search result"""
    document_id: str
    chunk_id: str
    text: str
    url: str
    title: str
    bm25_score: float
    tfidf_score: float
    freshness_score: float
    position_score: float
    final_score: float
    metadata: Dict


class RankingEngine:
    """
    Ranking engine combining BM25, TF-IDF, freshness, and position.
    Self-developed ranking — no external search APIs.
    """

    def __init__(self,
                 bm25_weight: float = 0.6,
                 tfidf_weight: float = 0.2,
                 freshness_weight: float = 0.1,
                 position_weight: float = 0.1):
        """
        Initialize ranking engine.

        Args:
            bm25_weight: Weight for BM25 score
            tfidf_weight: Weight for TF-IDF score
            freshness_weight: Weight for document freshness
            position_weight: Weight for term position
        """
        self.bm25_weight = bm25_weight
        self.tfidf_weight = tfidf_weight
        self.freshness_weight = freshness_weight
        self.position_weight = position_weight

    def calculate_tfidf(self, term_freq: int, doc_length: int,
                       term_df: int, total_docs: int) -> float:
        """
        Calculate TF-IDF score.

        Args:
            term_freq: Term frequency in document
            doc_length: Document length
            term_df: Document frequency of term
            total_docs: Total number of documents

        Returns:
            TF-IDF score
        """
        # TF: term frequency normalized by document length
        tf = term_freq / doc_length if doc_length > 0 else 0

        # IDF: inverse document frequency
        idf = math.log((total_docs + 1) / (term_df + 1)) + 1

        return tf * idf

    def calculate_freshness(self, crawl_date: str) -> float:
        """
        Calculate freshness score (newer documents score higher).

        Args:
            crawl_date: ISO format date string

        Returns:
            Freshness score (0-1)
        """
        try:
            crawl_dt = datetime.fromisoformat(crawl_date)
            now = datetime.now()
            days_old = (now - crawl_dt).days

            # Decay score over time (7-day half-life)
            if days_old < 0:
                return 1.0
            return math.exp(-days_old / 7.0)
        except:
            return 0.5  # Default if date parsing fails

    def calculate_position_score(self, positions: List[int], doc_length: int) -> float:
        """
        Calculate position score (earlier matches score higher).

        Args:
            positions: List of term positions
            doc_length: Document length

        Returns:
            Position score (0-1)
        """
        if not positions or doc_length == 0:
            return 0.0

        # Average position (normalized to 0-1, earlier is better)
        avg_position = sum(positions) / len(positions)
        normalized_position = 1 - (avg_position / doc_length)

        return max(0.0, min(1.0, normalized_position))

    def rank(self,
             results: List[Dict],
             query_tokens: List[str],
             index_stats: Dict) -> List[RankedResult]:
        """
        Rank search results using combined scoring.

        Args:
            results: Raw search results from index
            query_tokens: Tokenized query
            index_stats: Index statistics (total_docs, etc.)

        Returns:
            Ranked results
        """
        ranked = []

        for result in results:
            document_id = result.get('document_id')
            chunk_id = result.get('chunk_id')
            text = result.get('text', '')
            url = result.get('url', '')
            title = result.get('title', '')
            crawl_date = result.get('crawl_date')
            doc_length = result.get('doc_length', 0)

            # BM25 score (from index)
            bm25_score = result.get('score', 0.0)

            # TF-IDF score
            tfidf_score = 0.0
            for token in query_tokens:
                term_freq = result.get('term_freq', {}).get(token, 0)
                term_df = result.get('term_df', {}).get(token, 0)
                tfidf_score += self.calculate_tfidf(
                    term_freq, doc_length, term_df, index_stats.get('total_docs', 1)
                )

            # Freshness score
            freshness_score = 0.0
            if crawl_date:
                freshness_score = self.calculate_freshness(crawl_date)

            # Position score
            position_score = 0.0
            positions = result.get('positions', [])
            if positions:
                position_score = self.calculate_position_score(positions, doc_length)

            # Combine scores
            final_score = (
                self.bm25_weight * bm25_score +
                self.tfidf_weight * tfidf_score +
                self.freshness_weight * freshness_score +
                self.position_weight * position_score
            )

            ranked.append(RankedResult(
                document_id=document_id,
                chunk_id=chunk_id,
                text=text,
                url=url,
                title=title,
                bm25_score=bm25_score,
                tfidf_score=tfidf_score,
                freshness_score=freshness_score,
                position_score=position_score,
                final_score=final_score,
                metadata=result
            ))

        # Sort by final score
        ranked.sort(key=lambda x: x.final_score, reverse=True)

        return ranked

    def rerank_with_ai(self,
                      results: List[RankedResult],
                      query: str,
                      ai_model) -> List[RankedResult]:
        """
        Rerank results using AI model (optional, for semantic relevance).

        Args:
            results: Already ranked results
            query: Original query
            ai_model: NexusAI model for semantic scoring

        Returns:
            Reranked results
        """
        # This is a placeholder for AI-based reranking
        # Would use NexusAI Core-01 to score semantic relevance
        # For now, return original ranking
        return results
