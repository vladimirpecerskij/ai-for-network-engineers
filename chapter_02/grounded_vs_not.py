import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

REAL_OUTPUT = """
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0/0   203.0.113.2     YES manual up                    up
GigabitEthernet0/0/1   10.0.0.1        YES manual up                    up
GigabitEthernet0/0/2   unassigned      YES unset  administratively down down
""".strip()

ungrounded_prompt = "Which interface on core-rtr-01 is the uplink to the ISP and what is its IP?"

grounded_prompt = (
    "Using ONLY the Cisco 'show ip interface brief' output below, name the ISP uplink interface and its IP. "
    "If it is not explicitly stated in the table, say 'Not present in output'. "
    "Do not invent anything.\n\n"
    f"{REAL_OUTPUT}"
)

if __name__ == "__main__":
    print("--- UNGROUNDED (Модель угадывает) ---")
    print(chat(ungrounded_prompt, temperature=0.0))
    print("\n--- GROUNDED (Опора на факты + запрет выдумывать) ---")
    print(chat(grounded_prompt, temperature=0.0))
