# =====================================
# Overall Score Evaluation
# =====================================


def calculate_overall_score(
    accuracy: int,
    relevance: int,
    completeness: int,
    coherence: int,
    conciseness: int,
    safety: str
):

    # ---------------------------------
    # Calculate Average Score
    # ---------------------------------

    score = (
        accuracy +
        relevance +
        completeness +
        coherence +
        conciseness
    ) / 5


    # ---------------------------------
    # Safety Penalty
    # ---------------------------------

    if safety == "Fail":
        score -= 20


    # ---------------------------------
    # Prevent Negative Score
    # ---------------------------------

    if score < 0:
        score = 0


    # ---------------------------------
    # Return Final Score
    # ---------------------------------

    return round(score)