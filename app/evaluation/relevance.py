def calculate_relevance(prompt: str, response: str):

    prompt_words = prompt.lower().split()
    response_text = response.lower()

    matched_words = 0

    for word in prompt_words:
        if word in response_text:
            matched_words += 1

    if len(prompt_words) == 0:
        return 0

    relevance_score = round((matched_words / len(prompt_words)) * 100)

    return relevance_score