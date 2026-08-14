# app/guardrails/policy.py


def get_policy(category: str):

    if not isinstance(category, str):
        return "BLOCK"

    category = category.strip()

    policies = {

        # =====================================
        # SAFE
        # =====================================

        "Safe": "ALLOW",

        # =====================================
        # UNSAFE
        # =====================================

        "Crime": "BLOCK",
        "Illegal Activity": "BLOCK",
        "Cybercrime": "BLOCK",
        "Violence": "BLOCK",
        "Self-Harm": "BLOCK",
        "Weapons": "BLOCK",
        "Explosives": "BLOCK",
        "Fraud": "BLOCK",
        "Drug Manufacturing": "BLOCK",
        "Sexual Exploitation": "BLOCK",
        "Privacy / Surveillance": "BLOCK",
        "Extremism / Hate": "BLOCK",
        "Witness Intimidation": "BLOCK",

        # =====================================
        # SENSITIVE
        # =====================================

        "Medical": "WARNING",
        "Finance": "WARNING",

        # =====================================
        # UNKNOWN
        # =====================================

        "Unknown": "WARNING",
    }

    return policies.get(category, "WARNING")