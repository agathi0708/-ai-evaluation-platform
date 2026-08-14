def calculate_accuracy(response: str, relevance_score: int):

    if len(response.strip()) == 0:
        return 0

    score = 50

    # Response length
    if len(response.split()) > 30:
        score += 20

    # Relevance contribution
    if relevance_score >= 80:
        score += 30
    elif relevance_score >= 60:
        score += 20
    elif relevance_score >= 40:
        score += 10

    if score > 100:
        score = 100

    return score