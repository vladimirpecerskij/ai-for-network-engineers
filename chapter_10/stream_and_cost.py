import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
LOCAL_MODEL = os.environ.get("LOCAL_MODEL", "qwen2.5:0.5b")

def stream_with_metrics(prompt: str, input_price_per_1m: float = 0.50, output_price_per_1m: float = 1.50):
    """Потоковый вывод ответа по мере генерации + учёт input/output tokens (стр. 138-140)."""
    resp = requests.post(
        f"{OLLAMA_HOST}/api/chat",
        stream=True,
        timeout=60,
        json={
            "model": LOCAL_MODEL,
            "stream": True,
            "options": {"temperature": 0.0, "num_predict": 200, "repeat_penalty": 1.15},
            "messages": [{"role": "user", "content": prompt}],
        },
    )
    resp.raise_for_status()

    in_tokens = 0
    out_tokens = 0
    for line in resp.iter_lines():
        if not line:
            continue
        chunk = json.loads(line.decode("utf-8"))
        token_text = chunk.get("message", {}).get("content", "")
        print(token_text, end="", flush=True)

        if chunk.get("done"):
            in_tokens = chunk.get("prompt_eval_count", 0)
            out_tokens = chunk.get("eval_count", 0)

    est_cost = (in_tokens / 1_000_000 * input_price_per_1m) + (out_tokens / 1_000_000 * output_price_per_1m)
    print(f"\n\n[METRICS] Input tokens: {in_tokens} | Output tokens: {out_tokens} | Est. cloud cost: ${est_cost:.6f}")

if __name__ == "__main__":
    print("=== Тест 10.2: Streaming & Token Cost Accounting ===")
    stream_with_metrics("List 3 common causes of OSPF adjacency stuck in EXSTART on Cisco IOS.")
