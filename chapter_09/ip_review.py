import ipaddress
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

IP_PLAN = [
    {"site": "Site-A", "role": "users",      "prefix": "10.10.0.0/22"},
    {"site": "Site-A", "role": "servers",    "prefix": "10.10.4.0/24"},
    {"site": "Site-B", "role": "users",      "prefix": "10.10.3.0/24"},  # Пересекается с 10.10.0.0/22!
    {"site": "Site-B", "role": "management", "prefix": "10.99.0.0/24"},
]

def find_overlaps(plan: list[dict]) -> list[str]:
    """Детерминированный расчёт пересечений подсетей через модуль ipaddress."""
    overlaps = []
    networks = [(item, ipaddress.ip_network(item["prefix"])) for item in plan]
    for i in range(len(networks)):
        for j in range(i + 1, len(networks)):
            item_a, net_a = networks[i]
            item_b, net_b = networks[j]
            if net_a.overlaps(net_b):
                overlaps.append(
                    f"OVERLAP: {item_a['site']} ({item_a['role']} {net_a}) overlaps with "
                    f"{item_b['site']} ({item_b['role']} {net_b})"
                )
    return overlaps

if __name__ == "__main__":
    facts = find_overlaps(IP_PLAN)
    print("=== Deterministic IP Overlap Check (ipaddress) ===")
    for f in facts:
        print(" -", f)

    prompt = (
        "You are a senior network architect reviewing an IP addressing plan.\n"
        "Deterministic Python check found these exact facts:\n"
        f"{facts}\n\n"
        f"Full IP plan:\n{IP_PLAN}\n\n"
        "Write 2 concise questions for the design author about these conflicts and subnet sizing."
    )
    print("\n=== Architect Review Questions (AI) ===")
    print(chat(prompt, temperature=0.0, max_tokens=250))
