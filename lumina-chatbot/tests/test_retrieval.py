from app.engines.retrieval import RetrievalEngine

SAMPLE_ENTRIES = [
    {"question": "What is a hybrid chatbot", "answer": "It combines rules and retrieval."},
    {"question": "What is Python", "answer": "A programming language."},
    {"question": "How do I add new knowledge", "answer": "Use the knowledge API."},
]


def test_empty_index_returns_none():
    engine = RetrievalEngine(threshold=0.3)
    result = engine.query("anything")
    assert result is None


def test_exact_question_match():
    engine = RetrievalEngine(threshold=0.3)
    engine.index(SAMPLE_ENTRIES)
    result = engine.query("What is a hybrid chatbot")
    assert result is not None
    assert result.answer == "It combines rules and retrieval."


def test_close_paraphrase_still_matches():
    engine = RetrievalEngine(threshold=0.2)
    engine.index(SAMPLE_ENTRIES)
    result = engine.query("Tell me what a hybrid chatbot is")
    assert result is not None
    assert "combines rules" in result.answer


def test_unrelated_query_below_threshold_returns_none():
    engine = RetrievalEngine(threshold=0.6)
    engine.index(SAMPLE_ENTRIES)
    result = engine.query("completely unrelated topic about giraffes migrating")
    assert result is None
