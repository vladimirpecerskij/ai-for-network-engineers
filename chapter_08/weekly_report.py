import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

# Сырые события за неделю
WEEKLY_EVENTS = [
    {"type": "incident", "severity": "major", "device": "core-rtr-01", "downtime_min": 4},
    {"type": "incident", "severity": "minor", "device": "access-sw-01", "downtime_min": 0},
    {"type": "change",   "status": "success", "device": "dist-sw-01", "downtime_min": 0},
    {"type": "change",   "status": "success", "device": "dist-sw-02", "downtime_min": 0},
]

def calculate_kpis(events: list[dict]) -> dict:
    """Детерминированный расчёт показателей в Python (модель не считает математику)."""
    total_minutes = 7 * 24 * 60
    downtime = sum(e["downtime_min"] for e in events)
    availability = round(((total_minutes - downtime) / total_minutes) * 100, 4)
    return {
        "total_incidents": sum(1 for e in events if e["type"] == "incident"),
        "major_incidents": sum(1 for e in events if e.get("severity") == "major"),
        "completed_changes": sum(1 for e in events if e["type"] == "change" and e["status"] == "success"),
        "total_downtime_min": downtime,
        "availability_pct": availability,
    }

if __name__ == "__main__":
    kpis = calculate_kpis(WEEKLY_EVENTS)
    print("=== Calculated KPIs (Deterministic) ===")
    print(kpis)

    prompt = (
        "Write a 3-sentence executive summary for IT management using ONLY these exact numbers:\n"
        f"{kpis}\n"
        "Do not invent any extra numbers or device names."
    )
    print("\n=== Executive Summary (AI) ===")
    print(chat(prompt, temperature=0.0, max_tokens=200))
