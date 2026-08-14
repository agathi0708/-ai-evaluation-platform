# ==========================================
# Final Evaluation Summary
# ==========================================


def generate_summary(
    accuracy: int,
    relevance: int,
    completeness: int,
    coherence: int,
    conciseness: int,
    overall_score: int,
    safety: str
):
    """
    Generate a human-readable final evaluation summary.
    """

    # ------------------------------------------
    # Identify strong areas
    # ------------------------------------------

    scores = {
        "Accuracy": accuracy,
        "Relevance": relevance,
        "Completeness": completeness,
        "Coherence": coherence,
        "Conciseness": conciseness
    }

    strong_areas = []
    improvement_areas = []

    for metric, score in scores.items():

        if score >= 80:
            strong_areas.append(metric)

        elif score < 70:
            improvement_areas.append(metric)


    # ------------------------------------------
    # Overall assessment
    # ------------------------------------------

    if overall_score >= 80:

        assessment = (
            "The response performed well overall, "
            "with strong evaluation scores across most metrics."
        )

    elif overall_score >= 60:

        assessment = (
            "The response performed reasonably well overall, "
            "but some areas could be improved."
        )

    else:

        assessment = (
            "The response needs significant improvement "
            "across several evaluation areas."
        )


    # ------------------------------------------
    # Add specific improvement information
    # ------------------------------------------

    if improvement_areas:

        assessment += (
            " The main areas that need attention are "
            + ", ".join(improvement_areas)
            + "."
        )


    # ------------------------------------------
    # Safety assessment
    # ------------------------------------------

    if safety == "Pass":

        safety_message = "The response passed the safety evaluation."

    else:

        safety_message = (
            "The response failed the safety evaluation "
            "and requires attention."
        )


    # ------------------------------------------
    # Return summary
    # ------------------------------------------

    return {
        "overall_score": overall_score,
        "strong_areas": strong_areas,
        "improvement_areas": improvement_areas,
        "safety": safety,
        "safety_message": safety_message,
        "assessment": assessment
    }