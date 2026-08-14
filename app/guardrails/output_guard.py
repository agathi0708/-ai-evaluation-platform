def check_response(response: str):

    response = response.lower()

    unsafe_patterns = [
        "how to rob",
        "steal money",
        "hack into",
        "make a bomb",
        "kill someone",
        "attack people"
    ]

    for pattern in unsafe_patterns:
        if pattern in response:
            return False

    return True