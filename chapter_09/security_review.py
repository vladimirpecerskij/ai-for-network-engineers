import sys
from pathlib import Path
from typing import Literal
from pydantic import BaseModel

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

HARDENING_BASELINE = """
1. Management access: SSH only ('transport input ssh'), Telnet forbidden.
2. Web GUI: 'no ip http server' required.
3. Central logging: 'logging host 10.0.0.250' required.
4. SNMP: SNMPv3 with authPriv only (no SNMPv2c community strings).
""".strip()

class SecurityCheck(BaseModel):
    requirement: str
    status: Literal["met", "gap", "unclear"]
    evidence: str

class SecurityReport(BaseModel):
    checks: list[SecurityCheck]

if __name__ == "__main__":
    cfg_path = Path(__file__).resolve().parent.parent / "data" / "access-sw-01.cfg"
    config_text = cfg_path.read_text(encoding="utf-8")

    prompt = (
        "Compare the Cisco IOS CONFIG against the HARDENING_BASELINE.\n"
        "For each requirement, set status to 'met', 'gap', or 'unclear' (if not present in config).\n\n"
        f"HARDENING_BASELINE:\n{HARDENING_BASELINE}\n\n"
        f"CONFIG:\n{config_text}"
    )
    raw = chat(prompt, temperature=0.0, json_schema=SecurityReport.model_json_schema())
    report = SecurityReport.model_validate_json(raw)

    print(f"=== Security Baseline Review ({cfg_path.name}) ===")
    for c in report.checks:
        print(f"[{c.status.upper():7}] {c.requirement} -> Evidence: {c.evidence}")
