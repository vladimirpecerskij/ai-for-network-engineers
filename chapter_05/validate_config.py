import sys
from pathlib import Path
from typing import Literal, Optional
from pydantic import BaseModel

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

STANDARD = """Our Cisco IOS Security & Style Standard:
1. Every interface MUST have a 'description'.
2. 'ip http server' is strictly forbidden (security risk).
3. VTY lines MUST use 'transport input ssh' only (no telnet).
4. Logging MUST point to syslog server 10.0.0.250."""

class Finding(BaseModel):
    severity: Literal["high", "medium", "low"]
    line: Optional[str]
    issue: str
    fix: str

class AuditReport(BaseModel):
    findings: list[Finding]

def audit_config(config_text: str) -> AuditReport:
    prompt = (
        "You are a Cisco network security auditor. Check the CONFIG against the STANDARD.\n"
        "Report ONLY real violations present in the config.\n\n"
        f"{STANDARD}\n\nCONFIG:\n{config_text}"
    )
    raw = chat(prompt, temperature=0.0, json_schema=AuditReport.model_json_schema())
    return AuditReport.model_validate_json(raw)

if __name__ == "__main__":
    cfg_path = Path(__file__).resolve().parent.parent / "data" / "access-sw-01.cfg"
    report = audit_config(cfg_path.read_text(encoding="utf-8"))

    print(f"=== Compliance Audit for {cfg_path.name} ===")
    for f in report.findings:
        print(f"[{f.severity.upper()}] Line: {f.line!r} -> {f.issue} | Fix: {f.fix}")
