import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

def generate_as_built(config_text: str) -> str:
    prompt = (
        "Write a concise Markdown as-built summary for our network wiki based ONLY on the Cisco IOS config below.\n"
        "Include sections: Device Role, Interfaces (table with Interface, IP, Description), and Routing Protocols.\n"
        "Constraint: Do not invent details not present in the config. Mark missing info as UNCLEAR.\n\n"
        f"CONFIG:\n{config_text}"
    )
    return chat(prompt, temperature=0.0, max_tokens=600)

if __name__ == "__main__":
    cfg_path = Path(__file__).resolve().parent.parent / "data" / "core-rtr-01.cfg"
    doc = generate_as_built(cfg_path.read_text(encoding="utf-8"))
    print(doc)
