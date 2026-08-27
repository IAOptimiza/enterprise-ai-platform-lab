import os

import httpx


LITELLM_URL = os.getenv(
    "LITELLM_URL",
    "http://localhost:4000",
)

LITELLM_API_KEY = os.getenv(
    "LITELLM_API_KEY",
)

CHAT_MODEL = "local-llama"
EMBEDDING_MODEL = "local-embedding"


def get_headers() -> dict[str, str]:
    if not LITELLM_API_KEY:
        raise RuntimeError("LITELLM_API_KEY is not configured")

    return {
        "Authorization": f"Bearer {LITELLM_API_KEY}",
    }


async def chat_with_gateway(message: str) -> str:
    payload = {
        "model": CHAT_MODEL,
        "messages": [
            {
                "role": "user",
                "content": message,
            }
        ],
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{LITELLM_URL}/v1/chat/completions",
            headers=get_headers(),
            json=payload,
        )

        response.raise_for_status()

        data = response.json()

        return data["choices"][0]["message"]["content"]


def get_embedding(text: str) -> list[float]:
    response = httpx.post(
        f"{LITELLM_URL}/v1/embeddings",
        headers=get_headers(),
        json={
            "model": EMBEDDING_MODEL,
            "input": text,
        },
        timeout=120.0,
    )

    response.raise_for_status()

    return response.json()["data"][0]["embedding"]