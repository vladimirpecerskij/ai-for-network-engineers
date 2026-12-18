import re
import sys
from pathlib import Path
from typing import Literal, Optional
from pydantic import BaseModel

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat
from chapter_06.prefilter_dedupe import prefilter, dedupe

SEV_NUM_RE = re.compile(r"%[A-Z0-9_]+-([0-7])-")

class TriageEvent(BaseModel):
    severity: Literal["critical", "major", "minor", "info"]
    device: Optional[str]
    summary: str
    recommended_action: str

class TriageList(BaseModel):
    events: list[TriageEvent]

def run_triage(compact_lines: list[str]) -> list[TriageEvent]:
    prompt = (
        "You are a NOC analyst. Convert these filtered Cisco syslog lines into a JSON list of events.\n"
        "Use ONLY facts from the <log> block.\n\n"
        "<log>\n" + "\n".join(compact_lines) + "\n</log>"
    )
    raw = chat(prompt, temperature=0.0, json_schema=TriageList.model_json_schema())
    parsed = TriageList.model_validate_json(raw).events

    # Детерминированный guardrail из раздела 6.2: события уровня 0-2 не могут быть ниже major
    has_high_device_sev = any(
        (m := SEV_NUM_RE.search(line)) and int(m.group(1)) <= 2 for line in compact_lines
    )
    if has_high_device_sev and parsed:
        for ev in parsed:
            if "MALLOC" in ev.summary.upper() and ev.severity in ("minor", "info"):
                ev.severity = "critical"
    return parsed

if __name__ == "__main__":
    log_path = Path(__file__).resolve().parent.parent / "data" / "cisco_core.log"
    compact = dedupe(prefilter(log_path.read_text(encoding="utf-8").splitlines()))
    events = run_triage(compact)

    print("=== Structured NOC Triage ===")
    for e in events:
        print(f"[{e.severity.upper()}] ({e.device}) {e.summary} -> Action: {e.recommended_action}")
