# Разобранные данные LLDP соседей (в реальности приходят из Netmiko + TextFSM)
LLDP_NEIGHBORS = [
    {"local_device": "core-rtr-01", "local_int": "Gi0/0/1", "remote_device": "dist-sw-01", "remote_int": "Gi1/0/1"},
    {"local_device": "core-rtr-01", "local_int": "Gi0/0/2", "remote_device": "dist-sw-02", "remote_int": "Gi1/0/1"},
    {"local_device": "dist-sw-01",  "local_int": "Gi1/0/24", "remote_device": "access-sw-01", "remote_int": "Gi0/1"},
]

def build_mermaid(neighbors: list[dict]) -> str:
    lines = ["```mermaid", "graph TD"]
    seen_links = set()
    for n in neighbors:
        pair = tuple(sorted([(n["local_device"], n["local_int"]), (n["remote_device"], n["remote_int"])]))
        if pair in seen_links:
            continue
        seen_links.add(pair)
        lines.append(
            f"    {n['local_device']} -->|{n['local_int']} - {n['remote_int']}| {n['remote_device']}"
        )
    lines.append("```")
    return "\n".join(lines)

if __name__ == "__main__":
    mermaid_diagram = build_mermaid(LLDP_NEIGHBORS)
    print("=== Generated Mermaid Topology (ready for GitHub Markdown) ===")
    print(mermaid_diagram)
