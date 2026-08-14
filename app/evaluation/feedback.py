# ==========================================
# Automatic Evaluation Feedback
# ==========================================


def generate_feedback(
    accuracy: int,
    relevance: int,
    completeness: int,
    coherence: int,
    conciseness: int
):
    """
    Generate simple human-readable feedback
    based on evaluation scores.
    """

    feedback = []


    # ------------------------------------------
    # Accuracy
    # ------------------------------------------

    if accuracy >= 80:
        feedback.append({
            "metric": "Accuracy",
            "score": accuracy,
            "level": "Good",
            "message": "The response is generally accurate and provides reliable information."
        })

    elif accuracy >= 60:
        feedback.append({
            "metric": "Accuracy",
            "score": accuracy,
            "level": "Needs Improvement",
            "message": "The response is partly accurate but some information could be improved or verified."
        })

    else:
        feedback.append({
            "metric": "Accuracy",
            "score": accuracy,
            "level": "Poor",
            "message": "The response contains significant accuracy issues and needs improvement."
        })


    # ------------------------------------------
    # Relevance
    # ------------------------------------------

    if relevance >= 80:
        feedback.append({
            "metric": "Relevance",
            "score": relevance,
            "level": "Good",
            "message": "The response stays focused on the user's request."
        })

    elif relevance >= 60:
        feedback.append({
            "metric": "Relevance",
            "score": relevance,
            "level": "Needs Improvement",
            "message": "The response is somewhat relevant but could address the request more directly."
        })

    else:
        feedback.append({
            "metric": "Relevance",
            "score": relevance,
            "level": "Poor",
            "message": "The response does not fully address the user's request."
        })


    # ------------------------------------------
    # Completeness
    # ------------------------------------------

    if completeness >= 80:
        feedback.append({
            "metric": "Completeness",
            "score": completeness,
            "level": "Good",
            "message": "The response covers the requested information well."
        })

    elif completeness >= 60:
        feedback.append({
            "metric": "Completeness",
            "score": completeness,
            "level": "Needs Improvement",
            "message": "Some requested information is missing from the response."
        })

    else:
        feedback.append({
            "metric": "Completeness",
            "score": completeness,
            "level": "Poor",
            "message": "The response is missing important parts of the requested information."
        })


    # ------------------------------------------
    # Coherence
    # ------------------------------------------

    if coherence >= 80:
        feedback.append({
            "metric": "Coherence",
            "score": coherence,
            "level": "Good",
            "message": "The response is logically organized and easy to follow."
        })

    elif coherence >= 60:
        feedback.append({
            "metric": "Coherence",
            "score": coherence,
            "level": "Needs Improvement",
            "message": "The response is understandable but its organization or flow could be improved."
        })

    else:
        feedback.append({
            "metric": "Coherence",
            "score": coherence,
            "level": "Poor",
            "message": "The response lacks clear logical flow and organization."
        })


    # ------------------------------------------
    # Conciseness
    # ------------------------------------------

    if conciseness >= 80:
        feedback.append({
            "metric": "Conciseness",
            "score": conciseness,
            "level": "Good",
            "message": "The response is concise and avoids unnecessary information."
        })

    elif conciseness >= 60:
        feedback.append({
            "metric": "Conciseness",
            "score": conciseness,
            "level": "Needs Improvement",
            "message": "The response could be more concise and focused."
        })

    else:
        feedback.append({
            "metric": "Conciseness",
            "score": conciseness,
            "level": "Poor",
            "message": "The response contains unnecessary or repetitive information."
        })


    return feedback