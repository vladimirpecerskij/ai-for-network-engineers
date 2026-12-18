import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

def generate_safety_artifacts(change_desc: str, new_config: str) -> str:
    prompt = (
        "You are a senior Cisco IOS engineer preparing a change ticket.\n"
        "For the change below, output two clear sections:\n"
        "1. ROLLBACK: exact Cisco IOS commands to revert the change.\n"
        "2. VERIFY: exact Cisco IOS 'show' commands to run after applying, and what a healthy output looks like.\n"
        "Constraint: Use Cisco IOS syntax only. Do not invent commands.\n\n"
        f"Change description: {change_desc}\n\n"
        f"Candidate config:\n{new_config}"
    )
    return chat(prompt, temperature=0.0)

if __name__ == "__main__":
    desc = "Add OSPF passive-interface on GigabitEthernet0/0/2"
    cfg = """router ospf 1
 passive-interface GigabitEthernet0/0/2"""
    print(generate_safety_artifacts(desc, cfg))
