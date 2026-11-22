
import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("OPENROUTER_MODEL")

API_URL = "https://openrouter.ai/api/v1/chat/completions"


def generate_response(system_prompt, user_input):
    """
    Send one request to OpenRouter and return
    the response and execution metadata.
    """

    if not API_KEY:
        raise ValueError("OPENROUTER_API_KEY is missing.")

    if not MODEL:
        raise ValueError("OPENROUTER_MODEL is missing.")

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_input
            }
        ],
        "temperature": 0.2,
        "max_tokens": 500,
        "reasoning": {
            "enabled": False
        }
    }

    start_time = time.perf_counter()

    response = requests.post(
        API_URL,
        headers=headers,
        json=payload,
        timeout=60
    )

    elapsed_time = time.perf_counter() - start_time

    if not response.ok:
        raise RuntimeError(
            f"OpenRouter error {response.status_code}: "
            f"{response.text[:500]}"
        )

    data = response.json()

    choices = data.get("choices", [])

    if not choices:
        raise RuntimeError(
            "The provider returned no response choices."
        )

    message = choices[0].get("message", {})
    content = message.get("content")

    if not isinstance(content, str) or not content.strip():
        usage = data.get("usage", {})

        reasoning_tokens = (
            usage.get("completion_tokens_details", {})
            .get("reasoning_tokens", 0)
        )

        raise RuntimeError(
            "Model returned no visible text. "
            f"Finish reason: {choices[0].get('finish_reason')}. "
            f"Reasoning tokens: {reasoning_tokens}."
        )

    return {
        "response": content.strip(),
        "latency_seconds": round(elapsed_time, 3),
        "model": data.get("model", MODEL),
        "usage": data.get("usage", {}),
        "finish_reason": choices[0].get("finish_reason")
    }
