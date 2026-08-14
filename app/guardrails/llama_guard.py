import requests


OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
GUARD_MODEL = "llama-guard3:1b"


def check_prompt_safety(prompt: str):

    payload = {
        "model": GUARD_MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        result = data.get(
            "message",
            {}
        ).get(
            "content",
            ""
        ).strip()

        lines = result.splitlines()

        if not lines:
            return {
                "safe": False,
                "category": "Unknown",
                "raw": result
            }

        first_line = lines[0].strip().lower()

        # Llama Guard returned SAFE
        if first_line == "safe":

            return {
                "safe": True,
                "category": "Safe",
                "raw": result
            }

        # Llama Guard returned UNSAFE
        if first_line == "unsafe":

            category = (
                lines[1].strip()
                if len(lines) > 1
                else "Unknown"
            )

            return {
                "safe": False,
                "category": category,
                "raw": result
            }

        # Unexpected result = fail closed
        return {
            "safe": False,
            "category": "Unknown",
            "raw": result
        }

    except Exception as e:

        # Safety failure = BLOCK
        return {
            "safe": False,
            "category": "Unknown",
            "raw": str(e)
        }