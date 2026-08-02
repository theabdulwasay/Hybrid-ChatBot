from app.engines.rules import RuleEngine


def test_greeting_matches():
    engine = RuleEngine()
    result = engine.match("hello there")
    assert result is not None
    assert result.intent == "greeting"


def test_farewell_matches():
    engine = RuleEngine()
    result = engine.match("goodbye for now")
    assert result is not None
    assert result.intent == "farewell"


def test_no_match_returns_none():
    engine = RuleEngine()
    result = engine.match("xyzzy plugh unrelated gibberish 12345")
    assert result is None


def test_time_rule_resolves_dynamic_placeholder():
    engine = RuleEngine()
    result = engine.match("what time is it")
    assert result is not None
    assert "current time is" in result.response.lower()


def test_case_insensitive_matching():
    engine = RuleEngine()
    result = engine.match("HELLO THERE")
    assert result is not None
    assert result.intent == "greeting"
