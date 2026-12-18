import re
from collections import OrderedDict
from pathlib import Path

TS_RE = re.compile(r"^(\w{3}\s+\d+\s[\d:]+)\s+")
SEV_RE = re.compile(r"%[A-Z0-9_]+-([0-3])-")
KEYWORDS = ("BGP", "OSPF", "LINK-3", "MALLOCFAIL")

def prefilter(lines: list[str]) -> list[str]:
    """Оставляет только критичные severity (0-3) или важные routing-события."""
    kept = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if SEV_RE.search(line) or any(kw in line for kw in KEYWORDS):
            kept.append(line)
    return kept

def dedupe(lines: list[str]) -> list[str]:
    """Схлопывает повторяющиеся сообщения с сохранением счётчика и интервала времени."""
    groups: OrderedDict[str, dict] = OrderedDict()
    for line in lines:
        m = TS_RE.match(line)
        ts, body = (m.group(1), line[m.end():]) if m else ("", line)
        g = groups.setdefault(body, {"first": ts, "last": ts, "n": 0, "sample": body})
        g["last"] = ts
        g["n"] += 1

    result = []
    for g in groups.values():
        if g["n"] > 1:
            result.append(f"[x{g['n']} {g['first']} .. {g['last']}] {g['sample']}")
        else:
            result.append(f"{g['first']} {g['sample']}".strip())
    return result

if __name__ == "__main__":
    log_path = Path(__file__).resolve().parent.parent / "data" / "cisco_core.log"
    raw_lines = log_path.read_text(encoding="utf-8").splitlines()
    filtered = prefilter(raw_lines)
    compact = dedupe(filtered)

    print(f"Raw lines: {len(raw_lines)} -> Filtered: {len(filtered)} -> Deduplicated: {len(compact)}\n")
    for item in compact:
        print(" -", item)
