from app.engines.hybrid import HybridChatEngine
from app.engines.retrieval import RetrievalEngine
from app.engines.rules import RuleEngine


def build_engine():
    rules = RuleEngine()
    retrieval = RetrievalEngine(threshold=0.25)
    retrieval.index([
        {"question": "What is a hybrid chatbot", "answer": "Rules plus retrieval."},
    ])
    return HybridChatEngine(rules, retrieval)


def test_rule_takes_priority_over_retrieval():
    engine = build_engine()
    result = engine.respond("hello")
    assert result.engine == "rule"


def test_retrieval_used_when_no_rule_matches():
    engine = build_engine()
    result = engine.respond("What is a hybrid chatbot")
    assert result.engine == "retrieval"
    assert "Rules plus retrieval" in result.reply


def test_fallback_used_when_nothing_matches():
    engine = build_engine()
    result = engine.respond("qzx unrelated nonsense string 999")
    assert result.engine == "fallback"
    assert result.confidence == 0.0
