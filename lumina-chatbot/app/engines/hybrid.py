"""
Hybrid orchestrator.

Dispatch order:
  1. Rule engine   — fast, deterministic, high-confidence intents
  2. Retrieval engine — TF-IDF/cosine similarity search over the knowledge base
  3. Fallback       — friendly "I don't know" response

This mirrors how many production conversational systems layer a cheap,
certain matcher in front of a more expensive, probabilistic one.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from app.engines.retrieval import RetrievalEngine
from app.engines.rules import RuleEngine
from app.logger import get_logger

logger = get_logger(__name__)

FALLBACK_RESPONSES = [
    "I'm not sure I understand yet. Could you rephrase that, or teach me via the /knowledge API?",
    "Hmm, I don't have an answer for that one yet.",
    "I don't know that yet — feel free to add it to my knowledge base.",
]


@dataclass
class HybridResult:
    reply: str
    engine: str  # "rule" | "retrieval" | "fallback"
    confidence: float | None


class HybridChatEngine:
    def __init__(self, rule_engine: RuleEngine, retrieval_engine: RetrievalEngine):
        self.rules = rule_engine
        self.retrieval = retrieval_engine

    def respond(self, text: str) -> HybridResult:
        text = text.strip()

        rule_match = self.rules.match(text)
        if rule_match:
            logger.debug("Rule engine matched intent=%s", rule_match.intent)
            return HybridResult(reply=rule_match.response, engine="rule", confidence=rule_match.confidence)

        retrieval_match = self.retrieval.query(text)
        if retrieval_match:
            logger.debug(
                "Retrieval engine matched %r (confidence=%.3f)",
                retrieval_match.matched_question,
                retrieval_match.confidence,
            )
            return HybridResult(
                reply=retrieval_match.answer, engine="retrieval", confidence=retrieval_match.confidence
            )

        logger.debug("No engine matched — falling back")
        return HybridResult(reply=random.choice(FALLBACK_RESPONSES), engine="fallback", confidence=0.0)
