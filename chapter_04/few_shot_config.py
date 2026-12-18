import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

PROMPT = """Generate Cisco IOS interface config in OUR house style.
Follow the exact pattern shown in the examples. Output ONLY the configuration commands.

Example 1
Intent: access port for VLAN 20, user-facing, on Gi1/0/5
Config:
interface GigabitEthernet1/0/5
 description ACC::USER::VLAN20
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast

Example 2
Intent: access port for VLAN 30, printer, on Gi1/0/9
Config:
interface GigabitEthernet1/0/9
 description ACC::PRINTER::VLAN30
 switchport mode access
 switchport access vlan 30
 spanning-tree portfast

Now generate for:
Intent: access port for VLAN 40, IP phone, on Gi1/0/12
Config:"""

if __name__ == "__main__":
    print(chat(PROMPT, temperature=0.0))
