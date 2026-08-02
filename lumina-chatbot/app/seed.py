"""Seed the knowledge_entries table from data/knowledge_base.json on first run."""
from __future__ import annotations

import json

from sqlalchemy.orm import Session

from app.config import settings
from app.database import KnowledgeEntry
from app.logger import get_logger

logger = get_logger(__name__)


def seed_knowledge_base(db: Session) -> None:
    existing = db.query(KnowledgeEntry).count()
    if existing > 0:
        logger.info("Knowledge base already has %d entries — skipping seed.", existing)
        return

    if not settings.KNOWLEDGE_BASE_SEED.exists():
        logger.warning("Seed file not found at %s", settings.KNOWLEDGE_BASE_SEED)
        return

    with open(settings.KNOWLEDGE_BASE_SEED, "r", encoding="utf-8") as f:
        raw = json.load(f)

    for item in raw:
        db.add(KnowledgeEntry(
            question=item["question"],
            answer=item["answer"],
            category=item.get("category", "general"),
        ))
    db.commit()
    logger.info("Seeded %d knowledge base entries.", len(raw))
