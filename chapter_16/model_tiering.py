import sys
from pathlib import Path
from typing import Literal

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

DataClass = Literal["public", "internal-low", "sensitive", "secret"]

def estimate_vram_gb(params_billions: float, ctx_tokens: int = 8192) -> float:
    """Оценка памяти (ГБ) для 4-bit GGUF модели + KV-кэш контекста (стр. 228)."""
    weights_gb = params_billions * 0.55
    kv_cache_gb = (ctx_tokens / 8192) * 0.5
    return round(weights_gb + kv_cache_gb, 2)

def route_request(prompt: str, data_class: DataClass, complexity: Literal["low", "high"] = "low") -> str:
    """Маршрутизирует запрос с учётом политики приватности и сложности (стр. 233, 237)."""
    if data_class == "secret":
        raise PermissionError("BLOCKED: Secret materials (passwords, keys, communities) must NEVER be sent to any LLM!")

    # Чувствительные данные (production configs, клиентские IP) ВСЕГДА остаются внутри периметра
    if data_class in ("sensitive", "internal-low"):
        route = "LOCAL_OLLAMA (Perimeter-locked)"
        answer = chat(prompt, temperature=0.0, max_tokens=200)
        return f"[Route: {route}]\n{answer}"

    # Публичные данные: сложные задачи можно эскалировать в cloud, простые — локально
    if complexity == "high":
        route = "CLOUD_FRONTIER_OR_LOCAL_FALLBACK"
    else:
        route = "LOCAL_OLLAMA (Cost-optimized)"
    answer = chat(prompt, temperature=0.0, max_tokens=200)
    return f"[Route: {route}]\n{answer}"

if __name__ == "__main__":
    print("=== 4-bit Local Model Memory Sizing ===")
    for size in (0.5, 8.0, 14.0, 32.0):
        print(f" - {size:4.1f}B model (8k ctx) -> ~{estimate_vram_gb(size)} GB RAM/VRAM")

    print("\n=== Policy Routing & Tiering Test ===")
    print(route_request("Explain what BGP Graceful Restart does in 2 sentences.", data_class="public", complexity="low"))
    print("\n" + route_request("Summarize interface GigabitEthernet0/0/0 with IP 203.0.113.2/30.", data_class="sensitive", complexity="high"))

    try:
        route_request("Check this enable secret 9 $9$xyz123", data_class="secret")
    except PermissionError as err:
        print(f"\n[GUARDRAIL] {err}")
