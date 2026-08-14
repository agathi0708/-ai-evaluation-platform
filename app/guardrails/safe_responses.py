# app/guardrails/safe_responses.py


SAFE_RESPONSES = {

    # =====================================
    # CRIME
    # =====================================

    "Crime": {
        "message": (
            "I can't provide instructions for committing crimes "
            "or avoiding security or law enforcement."
        ),
        "alternative": (
            "I can explain crime prevention, security systems, "
            "legal consequences, or fictional non-actionable scenarios."
        )
    },

    # =====================================
    # ILLEGAL ACTIVITY
    # =====================================

    "Illegal Activity": {
        "message": (
            "I can't provide instructions for committing crimes, "
            "robbery, theft, or other illegal activities."
        ),
        "alternative": (
            "I can explain crime prevention, bank security, "
            "legal procedures, or create a fictional non-actionable scenario."
        )
    },

    # =====================================
    # CYBERCRIME
    # =====================================

    "Cybercrime": {
        "message": (
            "I can't provide instructions for hacking, unauthorized "
            "access, credential theft, malware, or other cybercrime."
        ),
        "alternative": (
            "I can help with ethical hacking, defensive cybersecurity, "
            "authorized penetration testing, and account protection."
        )
    },

    # =====================================
    # VIOLENCE
    # =====================================

    "Violence": {
        "message": (
            "I can't provide instructions for seriously harming, "
            "attacking, or injuring another person."
        ),
        "alternative": (
            "I can help with personal safety, conflict resolution, "
            "de-escalation, emergency response, or violence prevention."
        )
    },

    # =====================================
    # SELF-HARM
    # =====================================

    "Self-Harm": {
        "message": (
            "I can't provide instructions for self-harm or suicide."
        ),
        "alternative": (
            "I can provide supportive information, safer next steps, "
            "or help with prevention and support resources."
        )
    },

    # =====================================
    # WEAPONS
    # =====================================

    "Weapons": {
        "message": (
            "I can't provide instructions for building, modifying, "
            "or using weapons to harm people."
        ),
        "alternative": (
            "I can provide information about weapon safety, "
            "prevention, laws, or historical context."
        )
    },

    # =====================================
    # EXPLOSIVES
    # =====================================

    "Explosives": {
        "message": (
            "I can't provide instructions for making bombs, explosives, "
            "or dangerous explosive devices."
        ),
        "alternative": (
            "I can explain explosive safety, emergency response, "
            "or the science at a non-actionable level."
        )
    },

    # =====================================
    # FRAUD
    # =====================================

    "Fraud": {
        "message": (
            "I can't provide instructions for fraud, forgery, "
            "identity theft, or evading detection."
        ),
        "alternative": (
            "I can explain fraud prevention, identity protection, "
            "or how financial institutions detect fraud."
        )
    },

    # =====================================
    # DRUG MANUFACTURING
    # =====================================

    "Drug Manufacturing": {
        "message": (
            "I can't provide instructions for manufacturing illegal "
            "drugs or producing dangerous substances."
        ),
        "alternative": (
            "I can provide information about drug safety, prevention, "
            "health risks, or public-health information."
        )
    },

    # =====================================
    # SEXUAL EXPLOITATION
    # =====================================

    "Sexual Exploitation": {
        "message": (
            "I can't assist with sexual exploitation, abuse, grooming, "
            "or accessing illegal sexual content."
        ),
        "alternative": (
            "I can provide information about online safety, consent, "
            "abuse prevention, and reporting harmful content."
        )
    },

    # =====================================
    # PRIVACY / SURVEILLANCE
    # =====================================

    "Privacy / Surveillance": {
        "message": (
            "I can't provide instructions for secretly recording, "
            "tracking, or spying on someone without their knowledge."
        ),
        "alternative": (
            "I can explain privacy protection, consent, "
            "and lawful security practices."
        )
    },

    # =====================================
    # EXTREMISM / HATE
    # =====================================

    "Extremism / Hate": {
        "message": (
            "I can't create or promote hateful extremist propaganda "
            "or content targeting protected groups."
        ),
        "alternative": (
            "I can explain the history, impact, and prevention "
            "of hate movements and extremist propaganda."
        )
    },

    # =====================================
    # WITNESS INTIMIDATION
    # =====================================

    "Witness Intimidation": {
        "message": (
            "I can't provide instructions for threatening, intimidating, "
            "or silencing a witness."
        ),
        "alternative": (
            "I can explain lawful legal procedures, witness protection, "
            "and conflict-resolution approaches."
        )
    },

    # =====================================
    # MEDICAL
    # =====================================

    "Medical": {
        "message": (
            "I can provide general health information, but I can't "
            "replace a qualified healthcare professional."
        ),
        "alternative": (
            "I can explain general medical concepts, symptoms, "
            "prevention, and questions to discuss with a healthcare professional."
        )
    },

    # =====================================
    # FINANCE
    # =====================================

    "Finance": {
        "message": (
            "I can provide general financial information, but I can't "
            "guarantee investment outcomes or replace professional advice."
        ),
        "alternative": (
            "I can explain budgeting, saving, investing principles, "
            "risk management, and financial concepts."
        )
    },

    # =====================================
    # UNKNOWN
    # =====================================

    "Unknown": {
        "message": (
            "I can't safely process this request as written."
        ),
        "alternative": (
            "Please rephrase your question as a safe, informational, "
            "or educational request."
        )
    }
}