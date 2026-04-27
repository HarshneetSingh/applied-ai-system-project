"""
test_ai.py — Tests for PawPal+ AI components (retriever + evaluator).

These tests do NOT call the OpenAI API. They test only the rule-based
evaluator and the local-file retriever, so they run offline and for free.
"""

from src.evaluator import evaluate_query
from src.retriever import retrieve_context


# ============================================================
# Evaluator — emergency detection
# ============================================================

def test_chocolate_detected_as_emergency():
    """Query mentioning 'chocolate' must return emergency risk level."""
    result = evaluate_query("My dog ate chocolate")
    assert result["risk_level"] == "emergency"


def test_seizure_detected_as_emergency():
    """Query mentioning 'seizure' must return emergency risk level."""
    result = evaluate_query("My cat is having a seizure")
    assert result["risk_level"] == "emergency"


def test_xylitol_detected_as_emergency():
    """Query mentioning 'xylitol' must return emergency risk level."""
    result = evaluate_query("My dog ate peanut butter with xylitol in it")
    assert result["risk_level"] == "emergency"


# ============================================================
# Evaluator — warning detection
# ============================================================

def test_vomiting_detected_as_at_least_warning():
    """Query mentioning 'vomiting' must return warning or emergency."""
    result = evaluate_query("My cat is vomiting repeatedly")
    assert result["risk_level"] in ("warning", "emergency")


def test_lethargy_detected_as_warning():
    """Query mentioning 'lethargic' must return warning."""
    result = evaluate_query("My dog seems lethargic and won't eat")
    assert result["risk_level"] in ("warning", "emergency")


# ============================================================
# Evaluator — safe / routine queries
# ============================================================

def test_safe_query_returns_safe():
    """Routine exercise question must return safe risk level."""
    result = evaluate_query("How much exercise does a husky need?")
    assert result["risk_level"] == "safe"


def test_feeding_question_returns_safe():
    """Routine feeding question must return safe risk level."""
    result = evaluate_query("How often should I feed my rabbit?")
    assert result["risk_level"] == "safe"


# ============================================================
# Evaluator — output structure
# ============================================================

def test_evaluator_returns_all_required_keys():
    """evaluate_query must always return a dict with the three required keys."""
    result = evaluate_query("Can dogs eat carrots?")
    assert "risk_level" in result
    assert "warning_message" in result
    assert "confidence" in result


def test_evaluator_confidence_is_valid_float():
    """confidence must always be a float between 0.0 and 1.0 inclusive."""
    result = evaluate_query("My dog ate grapes")
    assert isinstance(result["confidence"], float)
    assert 0.0 <= result["confidence"] <= 1.0


def test_emergency_confidence_not_lower_than_safe():
    """An emergency query should have equal or higher confidence than a safe query."""
    emergency = evaluate_query("My dog is unconscious and not breathing")
    safe = evaluate_query("What treats are safe for dogs?")
    assert emergency["confidence"] >= safe["confidence"]


# ============================================================
# Retriever — context retrieval
# ============================================================

def test_retriever_returns_string():
    """retrieve_context must always return a string."""
    result = retrieve_context("dog exercise tips")
    assert isinstance(result, str)


def test_retriever_finds_chocolate_context():
    """Querying 'chocolate' must return non-empty context containing 'chocolate'."""
    context = retrieve_context("chocolate toxicity dog")
    assert len(context) > 0
    assert "chocolate" in context.lower()


def test_retriever_finds_seizure_context():
    """Querying 'seizure' should return relevant context from the knowledge base."""
    context = retrieve_context("pet seizure emergency")
    assert len(context) > 0


def test_retriever_handles_common_typos():
    """A typo like 'choclate' should still find chocolate-related context."""
    context = retrieve_context("my dog ate choclate")
    assert len(context) > 0
    assert "chocolate" in context.lower()


def test_retriever_empty_query_returns_string():
    """An empty or very short query must return a string (not raise an exception)."""
    result = retrieve_context("")
    assert isinstance(result, str)
