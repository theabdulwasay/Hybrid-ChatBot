"""
Retrieval-based engine.

Primary strategy: TF-IDF vectorization + cosine similarity (scikit-learn)
over every known question in the knowledge base — this handles synonyms,
word order, and partial overlap far better than naive string matching.

Fallback strategy: if scikit-learn isn't installed, falls back to
difflib.SequenceMatcher so the app still runs with zero extra dependencies.
"""
from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher

from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    _SKLEARN_AVAILABLE = True
except ImportError:  # pragma: no cover - exercised only when sklearn is absent
    _SKLEARN_AVAILABLE = False


@dataclass
class RetrievalMatch:
    answer: str
    matched_question: str
    confidence: float


class RetrievalEngine:
    """Finds the closest-matching knowledge base question for a query."""

    def __init__(self, threshold: float | None = None):
        self.threshold = threshold if threshold is not None else settings.SIMILARITY_THRESHOLD
        self._entries: list[dict] = []  # [{"question": ..., "answer": ...}]
        self._vectorizer = None
        self._matrix = None
        logger.info(
            "Retrieval engine initialized (backend=%s, threshold=%.2f)",
            "tfidf" if _SKLEARN_AVAILABLE else "difflib",
            self.threshold,
        )

    def index(self, entries: list[dict]) -> None:
        """(Re)build the search index from a list of {question, answer} dicts."""
        self._entries = entries
        if not entries:
            self._vectorizer, self._matrix = None, None
            return

        if _SKLEARN_AVAILABLE:
            questions = [e["question"] for e in entries]
            self._vectorizer = TfidfVectorizer(stop_words="english")
            self._matrix = self._vectorizer.fit_transform(questions)
        logger.info("Indexed %d knowledge base entries", len(entries))

    def query(self, text: str) -> RetrievalMatch | None:
        if not self._entries:
            return None

        if _SKLEARN_AVAILABLE:
            return self._query_tfidf(text)
        return self._query_difflib(text)

    # -- TF-IDF backend -------------------------------------------------

    def _query_tfidf(self, text: str) -> RetrievalMatch | None:
        query_vec = self._vectorizer.transform([text])
        scores = cosine_similarity(query_vec, self._matrix)[0]
        best_idx = scores.argmax()
        best_score = min(1.0, float(scores[best_idx]))
        if best_score >= self.threshold:
            entry = self._entries[best_idx]
            return RetrievalMatch(
                answer=entry["answer"], matched_question=entry["question"], confidence=best_score
            )
        return None

    # -- difflib fallback backend -----------------------------------------

    def _query_difflib(self, text: str) -> RetrievalMatch | None:
        best_score, best_entry = 0.0, None
        for entry in self._entries:
            score = SequenceMatcher(None, text.lower().strip(), entry["question"].lower().strip()).ratio()
            if score > best_score:
                best_score, best_entry = score, entry
        # difflib scores run higher on average than TF-IDF cosine similarity
        # for short strings, so use a steeper effective threshold.
        if best_entry and best_score >= max(self.threshold, 0.5):
            return RetrievalMatch(
                answer=best_entry["answer"], matched_question=best_entry["question"], confidence=best_score
            )
        return None
