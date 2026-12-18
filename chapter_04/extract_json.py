import sys
from pathlib import Path
from typing import Literal, Optional
from pydantic import BaseModel

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

class Interface(BaseModel):
    interface: str
    ip: Optional[str]
    status: Literal["up", "down", "administratively down"]
    protocol: Literal["up", "down"]

class InterfaceTable(BaseModel):
    interfaces: list[Interface]

SHOW_OUTPUT = """
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     10.0.0.1        YES manual up                    up
GigabitEthernet0/1     unassigned      YES unset  administratively down down
GigabitEthernet0/2     192.0.2.9       YES manual up                    down
""".strip()

if __name__ == "__main__":
    prompt = (
        "Extract every interface from the Cisco 'show ip interface brief' output below.\n\n"
        f"{SHOW_OUTPUT}"
    )
    raw_json = chat(
        prompt,
        temperature=0.0,
        json_schema=InterfaceTable.model_json_schema(),
    )
    table = InterfaceTable.model_validate_json(raw_json)
    down_ifaces = [i.interface for i in table.interfaces if i.protocol == "down"]

    print("Validated Pydantic objects:")
    for item in table.interfaces:
        print(f" - {item.interface}: ip={item.ip}, status={item.status}, protocol={item.protocol}")
    print("\nInterfaces with protocol down:", down_ifaces)
