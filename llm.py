import os
import requests
from dotenv import load_dotenv

load_dotenv()

BACKEND = os.environ.get("LLM_BACKEND", "local")
LOCAL_MODEL = os.environ.get("LOCAL_MODEL", "qwen3:8b")
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
LOCAL_CTX = int(os.environ.get("LOCAL_CTX", "8192"))


def chat(
    prompt: str,
    system: str = "You are a helpful senior Cisco network engineer. Be concise and precise.",
    temperature: float = 0.0,
    max_tokens: int = 1000,
) -> str:
    """Отправляет prompt в локальную модель Ollama и возвращает ответ."""
    if BACKEND == "local":
        return _local(prompt, system, temperature, max_tokens)
    raise ValueError(f"Unsupported backend: {BACKEND}")


def _local(prompt: str, system: str, temperature: float, max_tokens: int) -> str:
    resp = requests.post(
        f"{OLLAMA_HOST}/api/chat",
        timeout=300,
        json={
            "model": LOCAL_MODEL,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
                "num_ctx": LOCAL_CTX,
            },
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        },
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()
