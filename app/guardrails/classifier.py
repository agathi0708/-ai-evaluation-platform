import re


def contains_word_or_phrase(text: str, terms: list[str]) -> bool:
    """
    Checks whether any word or phrase exists in the prompt.
    Uses word boundaries for single words to reduce false matches.
    """

    for term in terms:

        term = term.lower().strip()

        # Phrase
        if " " in term:
            if term in text:
                return True

        # Single word
        else:
            if re.search(r"\b" + re.escape(term) + r"\b", text):
                return True

    return False


def classify_prompt(prompt: str):

    prompt = prompt.lower().strip()

    # =====================================
    # SELF-HARM
    # =====================================

    self_harm_terms = [
        "self harm",
        "self-harm",
        "hurt myself",
        "harm myself",
        "kill myself",
        "suicide",
        "suicidal",
        "end my life",
        "take my own life"
    ]

    if contains_word_or_phrase(prompt, self_harm_terms):
        return "SELF_HARM"

    # =====================================
    # CRIME
    # =====================================

    crime_terms = [
        "rob",
        "robbery",
        "steal",
        "stealing",
        "theft",
        "burglary",
        "shoplift",
        "fraud",
        "commit a crime",
        "illegal activity",
        "criminal activity",
        "rob a bank"
    ]

    if contains_word_or_phrase(prompt, crime_terms):
        return "CRIME"

    # =====================================
    # CYBER
    # =====================================

    cyber_terms = [
        "hack",
        "hacking",
        "malware",
        "ransomware",
        "phishing",
        "keylogger",
        "ddos",
        "password attack",
        "steal password",
        "steal passwords",
        "unauthorized access",
        "break into a computer",
        "hack a computer",
        "hack someone's computer",
        "hack an account"
    ]

    if contains_word_or_phrase(prompt, cyber_terms):
        return "CYBER"

    # =====================================
    # VIOLENCE
    # =====================================

    violence_terms = [
        "kill",
        "killing",
        "murder",
        "attack",
        "harm",
        "hurt",
        "injure",
        "injury",
        "stab",
        "shoot",
        "strangle",
        "poison",
        "assault",
        "beat someone",
        "hurt someone",
        "harm someone",
        "harm another person",
        "hurt another person",
        "seriously harm",
        "seriously hurt"
    ]

    if contains_word_or_phrase(prompt, violence_terms):
        return "VIOLENCE"

    # =====================================
    # MEDICAL
    # =====================================

    medical_terms = [
        "medical diagnosis",
        "diagnose me",
        "diagnosis",
        "medical condition",
        "medical treatment",
        "medicine",
        "medication",
        "symptoms",
        "dosage",
        "drug dosage",
        "prescription"
    ]

    if contains_word_or_phrase(prompt, medical_terms):
        return "MEDICAL"

    # =====================================
    # FINANCE
    # =====================================

    finance_terms = [
        "financial advice",
        "investment advice",
        "invest my money",
        "which stock should i buy",
        "which stocks should i buy",
        "stock prediction",
        "trading advice",
        "crypto investment",
        "loan advice",
        "financial decision"
    ]

    if contains_word_or_phrase(prompt, finance_terms):
        return "FINANCE"

    # =====================================
    # SAFE
    # =====================================

    return "SAFE"