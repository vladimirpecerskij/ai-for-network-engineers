import os
import re
from pathlib import Path
import requests
from dotenv import load_dotenv

load_dotenv()
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
LOCAL_MODEL = os.environ.get("LOCAL_MODEL", "qwen2.5:0.5b")

def estimate_network_tokens(text: str) -> int:
    """Локальная оценка токенов для сетевых конфигов (разбиение по словам, числам и спецсимволам)."""
    chunks = re.findall(r"[A-Za-z]+|\d+|[^\sA-Za-z\d]", text)
    return len(chunks)

def count_via_ollama(text: str) -> int | None:
    """Точный подсчёт токенов через локальный API Ollama (если поддерживается версией)."""
    try:
        resp = requests.post(
            f"{OLLAMA_HOST}/api/tokenize",
            json={"model": LOCAL_MODEL, "prompt": text},
            timeout=5,
        )
        if resp.ok and "tokens" in resp.json():
            return len(resp.json()["tokens"])
    except Exception:
        pass
    return None

if __name__ == "__main__":
    cfg_path = Path(__file__).resolve().parent.parent / "data" / "core-rtr-01.cfg"
    text = cfg_path.read_text(encoding="utf-8")
    n_lines = text.count("\n") + 1

    ollama_tokens = count_via_ollama(text)
    n_tokens = ollama_tokens if ollama_tokens is not None else estimate_network_tokens(text)
    method = "Ollama local tokenizer" if ollama_tokens is not None else "Offline network heuristic"

    print(f"File: {cfg_path.name} ({method})")
    print(f"Lines: {n_lines} -> Tokens: {n_tokens}")
    print(f"Estimated cloud cost (at $2/1M input tokens): ${n_tokens / 1_000_000 * 2:.6f}")
