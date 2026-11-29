import os

import httpx
from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("OPENROUTER_MODEL")

BASE_URL = "https://openrouter.ai/api/v1/chat/completions"


def generate_response(message: str) -> str:
    if not API_KEY or not MODEL:
        raise HTTPException(
            status_code=503,
            detail="AI service is not properly configured."
        )

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": message,
            }
        ],
    }

    try:
        with httpx.Client(timeout=60.0) as client:
            response = client.post(
                BASE_URL,
                headers=headers,
                json=payload,
            )

            response.raise_for_status()

        data = response.json()
        return data["choices"][0]["message"]["content"]

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="The AI provider took too long to respond."
        )

    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 429:
            raise HTTPException(
                status_code=429,
                detail="The AI provider is temporarily rate-limiting requests."
            )

        raise HTTPException(
            status_code=502,
            detail="The AI provider returned an unsuccessful response."
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Unable to connect to the AI provider."
        )

    except (KeyError, IndexError, TypeError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="The AI provider returned an unexpected response."
        )