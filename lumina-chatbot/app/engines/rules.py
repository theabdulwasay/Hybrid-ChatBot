"""
Rule-based engine: fast, deterministic replies for common intents
(greetings, farewells, small talk, time/date, jokes) via regex matching.

Rules are loaded from data/rules.json so they can be edited or extended
without touching code.
"""
from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass
from datetime import datetime

from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)


@dataclass
class RuleMatch:
    intent: str
    response: str
    confidence: float = 1.0  # rule matches are treated as fully confident


class RuleEngine:
    def __init__(self, rules_path=None):
        self.rules_path = rules_path or settings.RULES_FILE
        self._rules: list[dict] = []
        self.reload()

    def reload(self) -> None:
        try:
            with open(self.rules_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except FileNotFoundError:
            logger.warning("Rules file not found at %s — rule engine will be empty.", self.rules_path)
            raw = []

        compiled = []
        for entry in raw:
            patterns = [re.compile(p, re.IGNORECASE) for p in entry.get("patterns", [])]
            compiled.append({
                "intent": entry.get("intent", "unknown"),
                "patterns": patterns,
                "responses": entry.get("responses", []),
            })
        self._rules = compiled
        logger.info("Loaded %d rule groups from %s", len(self._rules), self.rules_path)

    def match(self, text: str) -> RuleMatch | None:
        for rule in self._rules:
            for pattern in rule["patterns"]:
                if pattern.search(text):
                    response = random.choice(rule["responses"])
                    response = self._resolve_dynamic(response)
                    return RuleMatch(intent=rule["intent"], response=response)
        return None

    @staticmethod
    def _resolve_dynamic(response: str) -> str:
        if response == "__TIME__":
            return f"The current time is {datetime.now().strftime('%H:%M:%S')}."
        if response == "__DATE__":
            return f"Today's date is {datetime.now().strftime('%Y-%m-%d')}."
        return response
