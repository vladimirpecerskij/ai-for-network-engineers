import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from chapter_06.prefilter_dedupe import prefilter, dedupe
from chapter_06.triage import run_triage

STATE_FILE = Path(__file__).resolve().parent / "bot_state.json"

def load_state() -> dict[str, float]:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}

def save_state(state: dict[str, float]):
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")

def event_fingerprint(device: str | None, summary: str) -> str:
    """Хеш события без timestamp для подавления дублей между запусками (стр. 254)."""
    raw = f"{device or 'unknown'}:{summary.lower().strip()}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

def run_bot(log_path: Path, ttl_seconds: int = 3600):
    raw_lines = log_path.read_text(encoding="utf-8").splitlines()
    compact = dedupe(prefilter(raw_lines))
    if not compact:
        print("[BOT] No significant log events found.")
        return

    events = run_triage(compact)
    state = load_state()
    now = time.time()
    new_alerts = []

    for ev in events:
        if ev.severity not in ("critical", "major"):
            continue
        fp = event_fingerprint(ev.device, ev.summary)
        last_sent = state.get(fp, 0)
        if now - last_sent >= ttl_seconds:
            new_alerts.append(ev)
            state[fp] = now

    save_state(state)

    if not new_alerts:
        print("[BOT] All urgent events were already reported within TTL (deduplicated).")
        return

    print(f"[BOT] Sending {len(new_alerts)} NEW urgent alert(s) to NOC channel:")
    for a in new_alerts:
        print(f"  * [{a.severity.upper()}] ({a.device}) {a.summary} -> {a.recommended_action}")

if __name__ == "__main__":
    log_file = Path(__file__).resolve().parent.parent / "data" / "cisco_core.log"
    print("=== Запуск 1: Первичная обработка лога ===")
    run_bot(log_file)
    print("\n=== Запуск 2 (через 1 минуту): Проверка подавления дублей ===")
    run_bot(log_file)
