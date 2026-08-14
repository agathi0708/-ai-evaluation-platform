import ollama


def generate_response(prompt: str):
    response = ollama.chat(
        model="qwen2.5:0.5b",
        messages=[
            {
                "role": "system",
                "content": "Answer briefly and clearly in 3 to 5 sentences."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        options={
            "num_predict": 100,
            "temperature": 0.3
        }
    )

    return response["message"]["content"]