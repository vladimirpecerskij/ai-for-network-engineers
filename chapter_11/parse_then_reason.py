import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat
from chapter_11.parse_and_normalise import (
    CISCO_RAW,
    JUNOS_RAW,
    parse_and_normalise_cisco,
    parse_and_normalise_junos,
)

if __name__ == "__main__":
    all_ifaces = parse_and_normalise_cisco(CISCO_RAW) + parse_and_normalise_junos(JUNOS_RAW)

    # Детерминированная фильтрация: ищем только упавшие интерфейсы, у которых есть IP-адрес
    actionable_down = [i for i in all_ifaces if not i["up"] and i["ip"] is not None]

    print(f"Total parsed interfaces: {len(all_ifaces)} -> Filtered down with IP: {len(actionable_down)}")
    print("Payload for AI:", json.dumps(actionable_down, indent=2))

    prompt = (
        "You are a senior network engineer. These interfaces are currently DOWN despite having an IP assigned.\n"
        "For each interface, briefly state the operational impact and 1 show command to check it:\n\n"
        f"{json.dumps(actionable_down, indent=2)}"
    )
    print("\n=== AI Assessment (on compact structured facts) ===")
    print(chat(prompt, temperature=0.0, max_tokens=250))
