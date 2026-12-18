import sys
from pathlib import Path
from pydantic import BaseModel

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

BRANCH_DESIGN = """
Branch Office LLD:
- Two WAN circuits: ISP-A (1 Gbps) and ISP-B (500 Mbps).
- Two edge routers (R1 and R2) running HSRP and BGP.
- One single firewall (FW-01) connecting edge routers to the core switch.
- Two core switches (Core-SW1, Core-SW2) in stack.
- Power supply details are not mentioned in the document.
""".strip()

class FailureItem(BaseModel):
    component: str
    has_redundancy: str
    failure_impact: str
    recommendation: str

class FailureTable(BaseModel):
    items: list[FailureItem]

if __name__ == "__main__":
    prompt = (
        "Analyze the branch network design below and list each component's redundancy status.\n"
        "If redundancy is not described, mark has_redundancy as 'UNCLEAR'.\n\n"
        f"{BRANCH_DESIGN}"
    )
    raw = chat(prompt, temperature=0.0, json_schema=FailureTable.model_json_schema())
    table = FailureTable.model_validate_json(raw)

    print("=== Failure-Mode & Redundancy Review ===")
    for row in table.items:
        print(f"- {row.component}: Redundancy={row.has_redundancy} | Impact={row.failure_impact} | Fix={row.recommendation}")
