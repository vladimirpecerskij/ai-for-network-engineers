import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

CISCO_SYSLOG_BGP = "%BGP-5-NBRCHANGE: neighbor 10.0.0.2 Down BGP Notification sent"
CISCO_OSPF_ERROR = "%OSPF-4-ERRRCV: Received invalid packet: mismatched area ID from backbone area from 10.0.0.2, GigabitEthernet0/0/1"


def analyze_cisco_issue(raw_output: str) -> str:
    prompt = (
        "You are a senior Cisco IOS network engineer. A junior engineer encountered "
        "the following syslog message. Explain in plain English:\n"
        "1. What it means\n"
        "2. The most likely root cause\n"
        "3. Up to 3 exact Cisco IOS 'show' commands to verify it.\n"
        "Constraint: Do not invent commands you are unsure of. If unsure, say so.\n\n"
        f"Device output:\n{raw_output}"
    )
    return chat(prompt, temperature=0.0)


if __name__ == "__main__":
    print("=== 1. Cisco IOS BGP Notification ===")
    print(analyze_cisco_issue(CISCO_SYSLOG_BGP))
    print("\n=== 2. Cisco IOS OSPF Area Mismatch ===")
    print(analyze_cisco_issue(CISCO_OSPF_ERROR))
