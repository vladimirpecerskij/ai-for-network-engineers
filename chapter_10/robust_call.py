import os
import random
import time
import requests
from dotenv import load_dotenv

load_dotenv()
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
LOCAL_MODEL = os.environ.get("LOCAL_MODEL", "qwen2.5:0.5b")

def robust_ollama_chat(prompt: str, max_retries: int = 3, timeout: float = 30.0) -> str:
    """Вызов API с exponential backoff, случайным jitter и таймаутом (стр. 136)."""
    for attempt in range(max_retries):
        try:
            resp = requests.post(
                f"{OLLAMA_HOST}/api/chat",
                timeout=timeout,
                json={
                    "model": LOCAL_MODEL,
                    "stream": False,
                    "options": {"temperature": 0.0, "num_predict": 150, "repeat_penalty": 1.15},
                    "messages": [{"role": "user", "content": prompt}],
                },
            )
            # Повторяем только временные ошибки (429 Rate Limit и 5xx Server Error)
            if resp.status_code in (429, 500, 502, 503, 504):
                raise requests.HTTPError(f"Transient HTTP {resp.status_code}", response=resp)
            resp.raise_for_status()
            return resp.json()["message"]["content"].strip()

        except (requests.ConnectionError, requests.Timeout, requests.HTTPError) as exc:
            if attempt == max_retries - 1:
                raise
            # Exponential backoff (1s, 2s, 4s...) + случайный jitter (0..0.5s) против thundering herd
            delay = (2 ** attempt) + random.uniform(0, 0.5)
            print(f"[RETRY {attempt + 1}/{max_retries}] Error: {exc}. Waiting {delay:.2f}s...")
            time.sleep(delay)

    raise RuntimeError("Unreachable")

if __name__ == "__main__":
    print("=== Тест 10.1: Robust Call с Timeout и Backoff ===")
    reply = robust_ollama_chat("In one sentence, what does Cisco IOS command 'show ip bgp summary' display?")
    print("Response:", reply)
