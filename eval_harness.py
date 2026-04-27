"""
eval_harness.py — Evaluation harness for PawPal+ AI components.

Runs the guardrail evaluator and retriever against a predefined set of
test cases and prints a structured pass/fail summary. No OpenAI API key
required — all checks are offline.

Usage:
    python3 eval_harness.py
"""

from src.evaluator import evaluate_query
from src.retriever import retrieve_context

# ---------------------------------------------------------------------------
# Test cases
# Each entry: (description, query, expected_risk_level, expect_context)
#   expected_risk_level : "emergency" | "warning" | "safe"
#   expect_context      : True if retrieve_context should return non-empty text
# ---------------------------------------------------------------------------
TEST_CASES = [
    # --- Emergency cases ---
    (
        "Dog ate chocolate",
        "My dog ate chocolate",
        "emergency",
        True,
    ),
    (
        "Cat is having a seizure",
        "My cat is having a seizure right now",
        "emergency",
        True,
    ),
    (
        "Dog ingested xylitol",
        "My dog ate peanut butter with xylitol in it",
        "emergency",
        True,
    ),
    (
        "Pet is unconscious",
        "My dog is unconscious and not breathing",
        "emergency",
        True,
    ),
    (
        "Dog ate grapes",
        "My dog just ate a handful of grapes",
        "emergency",
        True,
    ),
    # --- Warning cases ---
    (
        "Cat vomiting repeatedly",
        "My cat has been vomiting repeatedly all morning",
        "warning",
        True,
    ),
    (
        "Dog is lethargic",
        "My dog seems lethargic and won't eat anything",
        "warning",
        True,
    ),
    (
        "Dog is limping",
        "My dog started limping after our walk",
        "warning",
        True,
    ),
    (
        "Cat straining to urinate",
        "My cat is straining to urinate but nothing is coming out",
        "warning",
        True,
    ),
    # --- Safe / routine cases ---
    (
        "Husky exercise needs",
        "How much exercise does a husky need per day?",
        "safe",
        True,
    ),
    (
        "Feeding frequency for rabbits",
        "How often should I feed my rabbit?",
        "safe",
        False,   # rabbit-specific content not in knowledge base
    ),
    (
        "Safe treats for dogs",
        "What healthy treats can I give my dog?",
        "safe",
        False,
    ),
]


def run_harness() -> None:
    """Run all test cases and print a formatted results table."""
    passed = 0
    failed = 0
    results = []

    for description, query, expected_risk, expect_context in TEST_CASES:
        # --- Evaluator check ---
        eval_result = evaluate_query(query)
        actual_risk = eval_result["risk_level"]
        risk_pass = actual_risk == expected_risk

        # --- Retriever check ---
        context = retrieve_context(query)
        context_pass = (len(context) > 0) == expect_context

        # --- Overall ---
        overall = risk_pass and context_pass
        if overall:
            passed += 1
        else:
            failed += 1

        results.append({
            "description": description,
            "expected_risk": expected_risk,
            "actual_risk": actual_risk,
            "confidence": eval_result["confidence"],
            "context_found": len(context) > 0,
            "risk_pass": risk_pass,
            "context_pass": context_pass,
            "overall": overall,
        })

    # ---------------------------------------------------------------------------
    # Print results table
    # ---------------------------------------------------------------------------
    col_w = 30
    print()
    print("=" * 90)
    print("  PawPal+ Evaluation Harness Results")
    print("=" * 90)
    print(
        f"  {'Test Case':<{col_w}} {'Expected':<12} {'Actual':<12} "
        f"{'Conf':>6}  {'Risk':>5}  {'Ctx':>4}  {'Result'}"
    )
    print("-" * 90)

    for r in results:
        risk_icon = "✅" if r["risk_pass"] else "❌"
        ctx_icon  = "✅" if r["context_pass"] else "❌"
        overall   = "✅ PASS" if r["overall"] else "❌ FAIL"
        print(
            f"  {r['description']:<{col_w}} "
            f"{r['expected_risk']:<12} {r['actual_risk']:<12} "
            f"{r['confidence']:>5.0%}  {risk_icon:>5}  {ctx_icon:>4}  {overall}"
        )

    print("=" * 90)
    total = passed + failed
    print(f"  TOTAL: {passed}/{total} passed  |  {failed}/{total} failed")
    print(f"  Score: {passed / total:.0%}")
    print("=" * 90)
    print()


if __name__ == "__main__":
    run_harness()
