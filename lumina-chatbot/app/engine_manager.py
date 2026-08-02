"""
Owns the single shared instance of the hybrid engine and keeps the
retrieval index in sync with the database. Any time knowledge base
entries are added/updated/deleted via the API, call `refresh_index()`
so subsequent queries see the change immediately.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.database import KnowledgeEntry
from app.engines.hybrid import HybridChatEngine
from app.engines.retrieval import RetrievalEngine
from app.engines.rules import RuleEngine
from app.logger import get_logger

logger = get_logger(__name__)

rule_engine = RuleEngine()
retrieval_engine = RetrievalEngine()
hybrid_engine = HybridChatEngine(rule_engine, retrieval_engine)


def refresh_index(db: Session) -> None:
    """Rebuild the retrieval engine's search index from current DB contents."""
    entries = db.query(KnowledgeEntry).all()
    payload = [{"question": e.question, "answer": e.answer} for e in entries]
    retrieval_engine.index(payload)
    logger.info("Retrieval index refreshed (%d entries)", len(payload))
