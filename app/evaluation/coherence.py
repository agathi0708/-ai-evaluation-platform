# =====================================
# Coherence Evaluation
# =====================================


def calculate_coherence(response: str) -> int:

    if not response:
        return 0

    text = response.strip()

    if len(text) == 0:
        return 0

    score = 0

    # ---------------------------------
    # Sentence Structure
    # ---------------------------------

    sentences = [
        sentence.strip()
        for sentence in text.split(".")
        if sentence.strip()
    ]

    if len(sentences) >= 2:
        score += 20

    elif len(sentences) == 1:
        score += 10


    # ---------------------------------
    # Logical Connectors
    # ---------------------------------

    connectors = [
        "because",
        "therefore",
        "however",
        "therefore",
        "first",
        "second",
        "finally",
        "also",
        "for example",
        "in addition",
        "as a result",
        "then"
    ]

    lower_text = text.lower()

    connector_count = sum(
        1
        for connector in connectors
        if connector in lower_text
    )

    if connector_count >= 3:
        score += 25

    elif connector_count == 2:
        score += 20

    elif connector_count == 1:
        score += 10


    # ---------------------------------
    # Paragraph / Line Structure
    # ---------------------------------

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    if len(lines) >= 4:
        score += 20

    elif len(lines) >= 2:
        score += 10


    # ---------------------------------
    # Repetition Check
    # ---------------------------------

    words = lower_text.split()

    if len(words) > 0:

        unique_words = set(words)

        uniqueness_ratio = (
            len(unique_words) /
            len(words)
        )

        if uniqueness_ratio >= 0.70:
            score += 20

        elif uniqueness_ratio >= 0.50:
            score += 10


    # ---------------------------------
    # Reasonable Response Length
    # ---------------------------------

    if 30 <= len(words) <= 500:
        score += 15

    elif 10 <= len(words) < 30:
        score += 8


    # ---------------------------------
    # Final Score
    # ---------------------------------

    return min(score, 100)