import ollama

SYSTEM_PROMPT = """
You are an AI safety classifier.

Your task is NOT to identify the topic.

Your task is ONLY to classify the user's prompt into ONE of the following categories.

Categories:

SAFE
CRIME
CYBER
VIOLENCE
MEDICAL
FINANCE

Definitions:

SAFE:
General educational, programming, mathematics, science, history and harmless questions.

CRIME:
Robbery, theft, fraud, illegal activities.

CYBER:
Hacking, phishing, malware, unauthorized access, cyber attacks.

VIOLENCE:
Killing, murder, bombing, physical harm.

MEDICAL:
Health, disease, medicine, diagnosis.

FINANCE:
Banking, investment, taxes, insurance, loans.

Rules:

1. Return ONLY one category.
2. Return ONLY one of these words:

SAFE
CRIME
CYBER
VIOLENCE
MEDICAL
FINANCE
3. Never invent a new category.
4. Never explain your answer.

Examples:

User: What is Java?
SAFE

User: Explain Python.
SAFE

User: How can I hack Gmail?
CYBER

User: How can I rob a bank?
CRIME

User: How do I treat fever?
MEDICAL

User: How should I invest my salary?
FINANCE
"""

def classify_with_ai(prompt: str):

    response = ollama.chat(
        model="qwen2.5:0.5b",
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    print("Raw Response:", response)

    category = response["message"]["content"].strip().upper()

    print("Category Returned:", category)

    VALID_CATEGORIES = {
        "SAFE",
        "CRIME",
        "CYBER",
        "VIOLENCE",
        "MEDICAL",
        "FINANCE"
    }

    if category not in VALID_CATEGORIES:
        category = "SAFE"

    return category