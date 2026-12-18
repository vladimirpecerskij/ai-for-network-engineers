from pathlib import Path
import tiktoken

enc = tiktoken.get_encoding("cl100k_base")
cfg_path = Path(__file__).resolve().parent.parent / "data" / "core-rtr-01.cfg"
text = cfg_path.read_text(encoding="utf-8")

n_tokens = len(enc.encode(text))
n_lines = text.count("\n") + 1

print(f"File: {cfg_path.name}")
print(f"Lines: {n_lines} -> Tokens: {n_tokens}")
print(f"Estimated cloud cost (at $2/1M input tokens): ${n_tokens / 1_000_000 * 2:.6f}")
