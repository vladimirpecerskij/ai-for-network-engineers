import os
import requests
from dotenv import load_dotenv

load_dotenv()

BACKEND = os.environ.get("LLM_BACKEND", "local")
LOCAL_MODEL = os.environ.get("LOCAL_MODEL", "qwen2.5:0.5b")
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
LOCAL_CTX = int(os.environ.get("LOCAL_CTX", "8192"))

def chat(
    prompt: str,
    system: str = "You are a helpful senior Cisco network engineer. Be concise and precise.",
    temperature: float = 0.0,
    max_tokens: int = 1000,
    json_schema: dict | None = None,
) -> str:
    """Отправляет prompt в локальную модель Ollama с опциональной JSON Schema."""
    if BACKEND == "local":
        return _local(prompt, system, temperature, max_tokens, json_schema)
    raise ValueError(f"Unsupported backend: {BACKEND}")

def _local(
    prompt: str,
    system: str,
    temperature: float,
    max_tokens: int,
    json_schema: dict | None,
) -> str:
    payload = {
        "model": LOCAL_MODEL,
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
            "num_ctx": LOCAL_CTX,
            "repeat_penalty": 1.15,
        },
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    }
    if json_schema is not None:
        payload["format"] = json_schema

    resp = requests.post(f"{OLLAMA_HOST}/api/chat", timeout=300, json=payload)
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()

def chat_history(
    messages: list[dict],
    temperature: float = 0.0,
    max_tokens: int = 800,
) -> str:
    """Отправляет полный список сообщений (system + история user/assistant) в Ollama."""
    if BACKEND != "local":
        raise ValueError(f"Unsupported backend: {BACKEND}")

    payload = {
        "model": LOCAL_MODEL,
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
            "num_ctx": LOCAL_CTX,
            "repeat_penalty": 1.15,
        },
        "messages": messages,
    }
    resp = requests.post(f"{OLLAMA_HOST}/api/chat", timeout=300, json=payload)
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()
