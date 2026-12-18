import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

# Intended state из NetBox (как должно быть)
NETBOX_CABLES = {
    ("core-rtr-01", "Gi0/0/1", "dist-sw-01", "Gi1/0/1"),
    ("core-rtr-01", "Gi0/0/2", "dist-sw-02", "Gi1/0/1"),
}

# Actual state из фактического LLDP (как есть в реальности)
ACTUAL_LLDP = {
    ("core-rtr-01", "Gi0/0/1", "dist-sw-01", "Gi1/0/1"),
    ("core-rtr-01", "Gi0/0/2", "dist-sw-02", "Gi1/0/5"),  # Кабель воткнули не в тот порт!
}

if __name__ == "__main__":
    missing_intended = NETBOX_CABLES - ACTUAL_LLDP
    unexpected_actual = ACTUAL_LLDP - NETBOX_CABLES

    drift_report = {
        "missing_from_network": list(missing_intended),
        "unexpected_in_network": list(unexpected_actual),
    }

    print("=== Deterministic Set Diff (NetBox vs LLDP) ===")
    print(drift_report)

    prompt = (
        "You are a network operations engineer. Python detected a cabling drift between NetBox (intended) "
        "and live LLDP (actual):\n"
        f"{drift_report}\n\n"
        "Explain what happened in 2 sentences and recommend what the field engineer should verify."
    )
    print("\n=== AI Drift Explanation ===")
    print(chat(prompt, temperature=0.0, max_tokens=200))
