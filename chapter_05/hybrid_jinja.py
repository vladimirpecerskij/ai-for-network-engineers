import json
import sys
from pathlib import Path
from typing import Literal
from jinja2 import Template
from pydantic import BaseModel

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

# Детерминированный шаблон Cisco IOS — проверен один раз, рендерится одинаково всегда
CISCO_ACCESS_TPL = Template("""interface {{ port }}
 description ACC::{{ role }}::VLAN{{ vlan }}
 switchport mode access
 switchport access vlan {{ vlan }}
 spanning-tree portfast""")

class PortIntent(BaseModel):
    port: str
    vlan: int
    role: Literal["USER", "VOICE", "PRINTER", "AP"]

def normalise_intent(free_text: str) -> PortIntent:
    prompt = (
        "Extract port parameters from the request into JSON.\n"
        "Convert short port names like 'gi1/0/12' to full 'GigabitEthernet1/0/12'.\n"
        "Map role strictly to one of: USER, VOICE, PRINTER, AP.\n\n"
        f"Request: {free_text}"
    )
    raw = chat(prompt, temperature=0.0, json_schema=PortIntent.model_json_schema())
    return PortIntent.model_validate_json(raw)

if __name__ == "__main__":
    request = "please set up gi1/0/12 for the new lobby printer, vlan 30"
    intent = normalise_intent(request)

    # Детерминированная проверка в коде (Deterministic gate)
    assert 2 <= intent.vlan <= 4094, f"Invalid VLAN: {intent.vlan}"
    if intent.port.lower().startswith("gi") and not intent.port.startswith("GigabitEthernet"):
        intent.port = "GigabitEthernet" + intent.port[2:]
    assert intent.port.startswith("GigabitEthernet"), f"Unexpected port format: {intent.port}"

    print("=== Extracted & Validated Intent ===")
    print(intent.model_dump())
    print("\n=== Rendered Cisco IOS Config (Jinja2) ===")
    print(CISCO_ACCESS_TPL.render(**intent.model_dump()))
