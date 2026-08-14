# =====================================
# Conciseness Evaluation
# =====================================


def calculate_conciseness(response: str) -> int:

    if not response:
        return 0

    text = response.strip()

    if not text:
        return 0

    words = text.split()

    word_count = len(words)

    score = 0

    # ---------------------------------
    # Response Length
    # ---------------------------------
    #
    # A concise answer should contain
    # enough information without being
    # unnecessarily long.
    # ---------------------------------

    if word_count <= 80:
        score += 40

    elif word_count <= 150:
        score += 35

    elif word_count <= 250:
        score += 25

    elif word_count <= 400:
        score += 15

    else:
        score += 5


    # ---------------------------------
    # Repetition Check
    # ---------------------------------

    lower_words = [
        word.lower().strip(".,!?;:()[]{}\"'")
        for word in words
    ]

    meaningful_words = [
        word
        for word in lower_words
        if len(word) > 3
    ]

    if meaningful_words:

        unique_words = set(
            meaningful_words
        )

        uniqueness_ratio = (
            len(unique_words) /
            len(meaningful_words)
        )

        if uniqueness_ratio >= 0.80:
            score += 30

        elif uniqueness_ratio >= 0.65:
            score += 22

        elif uniqueness_ratio >= 0.50:
            score += 12

        else:
            score += 5

    else:

        score += 10


    # ---------------------------------
    # Sentence Length
    # ---------------------------------

    sentences = [
        sentence.strip()
        for sentence in text.replace(
            "!",
            "."
        ).replace(
            "?",
            "."
        ).split(".")
        if sentence.strip()
    ]

    if sentences:

        average_sentence_length = (
            word_count /
            len(sentences)
        )

        if average_sentence_length <= 18:
            score += 20

        elif average_sentence_length <= 25:
            score += 15

        elif average_sentence_length <= 35:
            score += 10

        else:
            score += 5

    else:

        score += 5


    # ---------------------------------
    # Excessive Filler Words
    # ---------------------------------

    filler_words = [
        "basically",
        "actually",
        "very",
        "really",
        "generally",
        "obviously",
        "simply",
        "just",
        "quite",
        "perhaps"
    ]

    filler_count = sum(
        1
        for word in lower_words
        if word in filler_words
    )

    if filler_count == 0:
        score += 10

    elif filler_count <= 2:
        score += 7

    elif filler_count <= 4:
        score += 4

    else:
        score += 1


    # ---------------------------------
    # Final Score
    # ---------------------------------

    return min(
        score,
        100
    )