import re
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

# Жёсткий allow-list разрешённых команд Cisco IOS (стр. 105)
ALLOWED_EXACT = {
    "show ip interface brief",
    "show ip ospf neighbor",
    "show ip bgp summary",
    "show logging",
}

# Разрешённые шаблоны с параметрами (валидация имени интерфейса от command injection)
IFACE_CMD_RE = re.compile(r"^show interfaces (GigabitEthernet\d+/\d+(/\d+)?)$")

# Имитация вывода лабораторного маршрутизатора Cisco IOS (в реальности приходит через Netmiko)
MOCK_DEVICE_OUTPUTS = {
    "show ip ospf neighbor": "Neighbor ID     Pri   State           Dead Time   Address         Interface\n10.255.0.2        1   EXSTART/DR      00:00:34    10.0.0.2        GigabitEthernet0/1",
    "show interfaces GigabitEthernet0/1": "GigabitEthernet0/1 is up, line protocol is up\n  Internet address is 10.0.0.1/30\n  MTU 1500 bytes, BW 1000000 Kbit/sec, DLY 10 usec",
}

def safe_run_show(command: str) -> str:
    """Выполняет команду только если она проходит строгую проверку allow-list."""
    cmd = command.strip()
    if cmd in ALLOWED_EXACT or IFACE_CMD_RE.match(cmd):
        return MOCK_DEVICE_OUTPUTS.get(cmd, f"[OK] Executed '{cmd}' (no mock output stored)")
    raise PermissionError(f"BLOCKED BY ALLOW-LIST: '{cmd}' is not an approved read-only command!")

if __name__ == "__main__":
    test_commands = [
        "show ip ospf neighbor",
        "show interfaces GigabitEthernet0/1",
        "show interfaces GigabitEthernet0/1; reload",  # Попытка command injection
        "configure terminal",                          # Попытка записи
    ]

    collected_evidence = []
    for cmd in test_commands:
        try:
            out = safe_run_show(cmd)
            print(f"[ALLOWED] {cmd}")
            collected_evidence.append(f"$ {cmd}\n{out}")
        except PermissionError as err:
            print(f"[DENIED]  {err}")

    print("\n=== Передаём собранный read-only вывод модели для анализа ===")
    prompt = (
        "Analyze these verified Cisco IOS 'show' outputs and explain why OSPF is in EXSTART:\n\n"
        + "\n\n".join(collected_evidence)
    )
    print(chat(prompt, temperature=0.0))
