"""
NexusAI Search Index

Inverted index with BM25 ranking.
No external search APIs.
"""

import math
from typing import List, Dict, Set, Optional
from collections import defaultdict
from dataclasses import dataclass


@dataclass
class SearchResult:
    """Search result with score"""
    document_id: str
    chunk_id: str
    text: str
    score: float
    metadata: Dict


class SearchIndex:
    """
    Inverted index with BM25 ranking.
    Self-developed ranking algorithm — no external search APIs.
    """

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        """
        Initialize search index.

        Args:
            k1: BM25 term saturation parameter
            b: BM25 length normalization parameter
        """
        self.k1 = k1
        self.b = b

        # Inverted index: term -> {document_id: [positions]}
        self.index: Dict[str, Dict[str, List[int]]] = defaultdict(lambda: defaultdict(list))

        # Document statistics
        self.doc_lengths: Dict[str, int] = {}
        self.doc_terms: Dict[str, Set[str]] = defaultdict(set)

        # Global statistics
        self.total_docs = 0
        self.avg_doc_length = 0

    def add_document(self, document_id: str, tokens: List[str], chunk_id: str = None):
        """
        Add document to index.

        Args:
            document_id: Document identifier
            tokens: Tokenized document text
            chunk_id: Optional chunk identifier
        """
        # Update document length
        self.doc_lengths[document_id] = len(tokens)

        # Index each term
        for position, token in enumerate(tokens):
            self.index[token][document_id].append(position)
            self.doc_terms[document_id].add(token)

        self.total_docs = len(self.doc_lengths)
        self._update_avg_length()

    def _update_avg_length(self):
        """Update average document length"""
        if self.total_docs > 0:
            total_length = sum(self.doc_lengths.values())
            self.avg_doc_length = total_length / self.total_docs

    def get_term_frequency(self, term: str, document_id: str) -> int:
        """Get term frequency in document"""
        if term in self.index and document_id in self.index[term]:
            return len(self.index[term][document_id])
        return 0

    def get_document_frequency(self, term: str) -> int:
        """Get number of documents containing term"""
        if term in self.index:
            return len(self.index[term])
        return 0

    def calculate_bm25(self, term: str, document_id: str) -> float:
        """
        Calculate BM25 score for term-document pair.

        BM25 formula:
        IDF(qi) = log((N - df(qi) + 0.5) / (df(qi) + 0.5) + 1)
        score = IDF(qi) * (f(qi, D) * (k1 + 1)) / (f(qi, D) + k1 * (1 - b + b * |D| / avgdl))

        Args:
            term: Search term
            document_id: Document identifier

        Returns:
            BM25 score
        """
        N = self.total_docs
        df = self.get_document_frequency(term)
        tf = self.get_term_frequency(term, document_id)
        doc_length = self.doc_lengths.get(document_id, 0)

        if df == 0 or N == 0:
            return 0.0

        # IDF calculation
        idf = math.log((N - df + 0.5) / (df + 0.5) + 1)

        # TF normalization
        length_norm = 1 - self.b + self.b * (doc_length / self.avg_doc_length)
        tf_norm = (tf * (self.k1 + 1)) / (tf + self.k1 * length_norm)

        return idf * tf_norm

    def search(self, query_tokens: List[str], top_k: int = 10) -> List[SearchResult]:
        """
        Search for documents matching query.

        Args:
            query_tokens: Tokenized query
            top_k: Number of results to return

        Returns:
            List of search results ranked by BM25 score
        """
        # Calculate scores for each document
        doc_scores: Dict[str, float] = defaultdict(float)
        doc_terms: Dict[str, Set[str]] = defaultdict(set)

        for term in query_tokens:
            if term in self.index:
                for document_id in self.index[term]:
                    doc_scores[document_id] += self.calculate_bm25(term, document_id)
                    doc_terms[document_id].add(term)

        # Rank by score
        ranked_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)

        # Convert to search results
        results = []
        for document_id, score in ranked_docs[:top_k]:
            # Get matching terms
            matching_terms = doc_terms[document_id]

            results.append(SearchResult(
                document_id=document_id,
                chunk_id=None,  # Will be filled by retrieval
                text="",  # Will be filled by retrieval
                score=score,
                metadata={
                    'matching_terms': list(matching_terms),
                    'num_matches': len(matching_terms)
                }
            ))

        return results

    def get_index_stats(self) -> Dict:
        """Get index statistics"""
        return {
            'total_documents': self.total_docs,
            'total_terms': len(self.index),
            'avg_doc_length': self.avg_doc_length,
            'doc_lengths': self.doc_lengths.copy()
        }

    def save(self, path: str):
        """Save index to disk"""
        import pickle
        with open(path, 'wb') as f:
            pickle.dump({
                'index': self.index,
                'doc_lengths': self.doc_lengths,
                'doc_terms': self.doc_terms,
                'total_docs': self.total_docs,
                'avg_doc_length': self.avg_doc_length,
                'k1': self.k1,
                'b': self.b
            }, f)

    def load(self, path: str):
        """Load index from disk"""
        import pickle
        with open(path, 'rb') as f:
            data = pickle.load(f)
            self.index = data['index']
            self.doc_lengths = data['doc_lengths']
            self.doc_terms = data['doc_terms']
            self.total_docs = data['total_docs']
            self.avg_doc_length = data['avg_doc_length']
            self.k1 = data.get('k1', 1.5)
            self.b = data.get('b', 0.75)
