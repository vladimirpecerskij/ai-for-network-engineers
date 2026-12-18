import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat_history
from chapter_07.allowlist_copilot import safe_run_show

AUDIT_FILE = Path(__file__).resolve().parent / "cli_audit.log"

def log_audit(host: str, command: str, allowed: bool):
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "host": host,
        "command": command,
        "allowed": allowed,
    }
    with AUDIT_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

def run_diagnostic_session(host: str, symptom: str, planned_checks: list[str]):
    """Проводит диагностическую сессию с видимыми шагами, allow-list и audit log (стр. 273-276)."""
    messages = [
        {
            "role": "system",
            "content": (
                "You are a senior Cisco troubleshooting assistant. Analyze only the verified "
                "read-only command outputs provided. Never invent outputs. Propose safe fixes for human approval."
            ),
        },
        {"role": "user", "content": f"Host: {host}. Symptom: {symptom}"},
    ]

    print(f"=== Troubleshooting Session for {host} ===")
    print(f"Symptom: {symptom}\n")

    for cmd in planned_checks:
        try:
            output = safe_run_show(cmd)
            log_audit(host, cmd, allowed=True)
            print(f"[EXEC ALLOWED] {host}# {cmd}")
            messages.append({"role": "user", "content": f"Verified output of '{cmd}':\n{output}"})
        except PermissionError as err:
            log_audit(host, cmd, allowed=False)
            print(f"[EXEC BLOCKED] {err}")

    print("\n[AI Assistant Synthesis]:")
    final_answer = chat_history(messages, temperature=0.0, max_tokens=250)
    print(final_answer)

if __name__ == "__main__":
    checks = [
        "show ip ospf neighbor",
        "show interfaces GigabitEthernet0/1",
        "reload",  # Заблокируется политикой безопасности
    ]
    run_diagnostic_session(
        host="core-rtr-01",
        symptom="OSPF neighbor 10.255.0.2 is stuck in EXSTART on GigabitEthernet0/1",
        planned_checks=checks,
    )
