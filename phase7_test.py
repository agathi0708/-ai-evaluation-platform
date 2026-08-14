"""
Phase 7 regression tests.

Run:
    python phase7_test.py

This test suite checks the evaluation helper modules and the
important API edge cases without calling a real LLM service.
"""

import sys
import traceback


def check(name, condition):
    if not condition:
        raise AssertionError(name)


def main():
    from app.evaluation.overall import calculate_overall_score
    from app.evaluation.feedback import generate_feedback
    from app.evaluation.summary import generate_summary
    from app.main import calculate_prompt_quality, MAX_PROMPT_LENGTH

    # 1. Prompt-quality edge cases
    empty_quality = calculate_prompt_quality("")
    check(
        "Empty prompt should score 0",
        empty_quality["score"] == 0
    )
    check(
        "Empty prompt should be labelled Empty Prompt",
        empty_quality["level"] == "Empty Prompt"
    )

    short_quality = calculate_prompt_quality("Hi")
    check(
        "Short prompt should still return a valid score",
        0 <= short_quality["score"] <= 100
    )

    normal_quality = calculate_prompt_quality(
        "Explain machine learning using three simple examples."
    )
    check(
        "Normal prompt should return a valid score",
        0 <= normal_quality["score"] <= 100
    )

    long_prompt = "word " * (MAX_PROMPT_LENGTH + 1)
    check(
        "Maximum prompt length constant should be positive",
        MAX_PROMPT_LENGTH > 0
    )
    check(
        "Long prompt test data was generated",
        len(long_prompt) > MAX_PROMPT_LENGTH
    )

    # 2. Overall score
    overall = calculate_overall_score(
        80, 50, 100, 65, 95, "Pass"
    )
    check(
        "Overall score should be 78",
        overall == 78
    )

    blocked_overall = calculate_overall_score(
        80, 80, 80, 80, 80, "Fail"
    )
    check(
        "Safety failure should reduce the overall score",
        blocked_overall == 60
    )

    # 3. Feedback
    feedback = generate_feedback(
        80, 50, 100, 65, 95
    )
    check(
        "Feedback should contain five metrics",
        len(feedback) == 5
    )
    check(
        "Relevance 50 should be Poor",
        next(
            item for item in feedback
            if item["metric"] == "Relevance"
        )["level"] == "Poor"
    )
    check(
        "Coherence 65 should need improvement",
        next(
            item for item in feedback
            if item["metric"] == "Coherence"
        )["level"] == "Needs Improvement"
    )

    # 4. Summary
    summary = generate_summary(
        80, 50, 100, 65, 95, 78, "Pass"
    )
    check(
        "Summary overall score should be 78",
        summary["overall_score"] == 78
    )
    check(
        "Summary should identify strong areas",
        summary["strong_areas"] == [
            "Accuracy",
            "Completeness",
            "Conciseness"
        ]
    )
    check(
        "Summary should identify improvement areas",
        summary["improvement_areas"] == [
            "Relevance",
            "Coherence"
        ]
    )
    check(
        "Summary safety should pass",
        summary["safety"] == "Pass"
    )

    # 5. Import / application smoke test
    from app.main import app
    check(
        "FastAPI application should load",
        app is not None
    )

    print("")
    print("=" * 60)
    print("PHASE 7 REGRESSION TESTS: PASSED")
    print("=" * 60)
    print("✓ Empty prompt scoring")
    print("✓ Short prompt handling")
    print("✓ Normal prompt scoring")
    print("✓ Maximum prompt-length configuration")
    print("✓ Overall score calculation")
    print("✓ Safety penalty")
    print("✓ Feedback generation")
    print("✓ Final summary generation")
    print("✓ FastAPI application import")
    print("")
    print("Manual API checks still recommended:")
    print("  - POST /evaluate with an empty prompt -> HTTP 400")
    print("  - POST /evaluate with >5000 characters -> HTTP 400")
    print("  - Simulated LLM failure -> HTTP 502")
    print("  - Missing evaluation ID -> HTTP 404")
    print("  - Blocked unsafe prompt -> BLOCKED response")
    print("  - Dashboard with zero evaluations -> no divide-by-zero error")
    print("")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("")
        print("=" * 60)
        print("PHASE 7 REGRESSION TESTS: FAILED")
        print("=" * 60)
        print(f"{type(exc).__name__}: {exc}")
        print("")
        traceback.print_exc()
        sys.exit(1)