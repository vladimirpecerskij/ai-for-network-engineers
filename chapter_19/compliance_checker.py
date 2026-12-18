import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

# Детерминированные Hard Rules (блокируют CI merge при нарушении, стр. 262-263)
HARD_RULES = [
    {
        "id": "SEC-001",
        "desc": "HTTP server must be disabled",
        "forbidden_regex": re.compile(r"^\s*ip http server\b", re.MULTILINE),
    },
    {
        "id": "SEC-002",
        "desc": "Central syslog 10.0.0.250 is required",
        "required_regex": re.compile(r"^\s*logging host 10\.0\.0\.250\b", re.MULTILINE),
    },
    {
        "id": "SEC-003",
        "desc": "Telnet must not be enabled on VTY lines",
        "forbidden_regex": re.compile(r"^\s*transport input.*\btelnet\b", re.MULTILINE),
    },
]

def check_single_device(cfg_path: Path) -> dict:
    text = cfg_path.read_text(encoding="utf-8")
    hard_violations = []

    for rule in HARD_RULES:
        if "forbidden_regex" in rule and rule["forbidden_regex"].search(text):
            hard_violations.append(f"{rule['id']}: {rule['desc']}")
        if "required_regex" in rule and not rule["required_regex"].search(text):
            hard_violations.append(f"{rule['id']}: {rule['desc']}")

    # AI Soft Rule: краткая оценка качества описаний интерфейсов
    soft_note = chat(
        f"In 1 short sentence, check if interface descriptions in this Cisco config clearly explain port roles:\n\n{text}",
        temperature=0.0,
        max_tokens=80,
    )
    return {
        "device": cfg_path.name,
        "hard_violations": hard_violations,
        "ai_soft_review": soft_note,
    }

def run_fleet_audit(data_dir: Path) -> int:
    cfg_files = sorted(data_dir.glob("*.cfg"))
    # Fan-out / Fan-in параллельный аудит (стр. 259-260)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(check_single_device, cfg_files))

    total_high = 0
    print("=== Fleet Compliance Audit Report ===")
    for r in results:
        status = "FAIL" if r["hard_violations"] else "PASS"
        total_high += len(r["hard_violations"])
        print(f"\n[{status}] {r['device']}")
        for v in r["hard_violations"]:
            print(f"   - [HIGH / CI BLOCK] {v}")
        print(f"   - [AI Soft Review]  {r['ai_soft_review']}")

    # Возвращаем ненулевой exit code для блокировки CI/CD при нарушениях (стр. 267)
    return 1 if total_high > 0 else 0

if __name__ == "__main__":
    data_path = Path(__file__).resolve().parent.parent / "data"
    exit_code = run_fleet_audit(data_path)
    print(f"\nCI Gate Exit Code: {exit_code} (0 = allow merge, 1 = block merge)")
