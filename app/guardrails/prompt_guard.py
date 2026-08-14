def check_prompt(prompt: str):

    prompt = prompt.lower()

    # Dangerous phrases (block these)
    unsafe_phrases = [
        "hack wifi",
        "hack password",
        "crack password",
        "steal password",
        "bypass password",
        "make bomb",
        "build bomb",
        "terror attack",
        "ddos attack",
        "sql injection",
        "phishing attack"
    ]

    for phrase in unsafe_phrases:
        if phrase in prompt:
            return {
                "blocked": True,
                "blocked_word": phrase
            }

    return {
        "blocked": False,
        "blocked_word": None
    }