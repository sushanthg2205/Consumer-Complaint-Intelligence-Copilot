
import os
import requests


OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://172.24.208.1:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "llama3.2:1b"
)


def generate_answer(prompt, timeout=120):

    if not prompt:
        raise ValueError("Prompt cannot be empty.")

    system_prompt = prompt.get("system_prompt")
    user_prompt = prompt.get("user_prompt")

    if not system_prompt or not user_prompt:
        raise ValueError("System and user prompts are required.")

    url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/chat"

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        "stream": False,
        "options": {
            "temperature": 0.1,
            "top_p": 0.8,
            "num_predict": 250,
            "seed": 42
        }
    }

    try:
        response = requests.post(
            url,
            json=payload,
            timeout=timeout
        )

        response.raise_for_status()
        result = response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Ollama API request failed: {error}"
        ) from error

    answer = result.get("message", {}).get("content", "").strip()

    if not answer:
        raise RuntimeError("Ollama returned an empty answer.")

    return {
        "answer": answer,
        "model": OLLAMA_MODEL,
        "source_count": prompt.get("source_count", 0),
        "source_ids": prompt.get("source_ids", [])
    }

