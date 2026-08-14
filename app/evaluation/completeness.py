def calculate_completeness(response: str):

    word_count = len(response.split())

    if word_count < 20:
        return 40
    elif word_count < 50:
        return 70
    else:
        return 100