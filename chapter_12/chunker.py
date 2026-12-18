from pathlib import Path

def chunk_cisco_config(path: Path) -> list[dict]:
    """Делит конфиг Cisco IOS на логические блоки (stanzas) по разделителю '!'."""
    text = path.read_text(encoding="utf-8")
    blocks = [b.strip() for b in text.split("!") if b.strip()]
    chunks = []
    for idx, block in enumerate(blocks, start=1):
        chunks.append({
            "id": f"{path.name}#stanza-{idx}",
            "source": path.name,
            "text": block,
        })
    return chunks

def chunk_markdown(path: Path) -> list[dict]:
    """Делит Markdown-документ по строкам/абзацам."""
    text = path.read_text(encoding="utf-8")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    chunks = []
    for idx, line in enumerate(lines, start=1):
        chunks.append({
            "id": f"{path.name}#line-{idx}",
            "source": path.name,
            "text": line,
        })
    return chunks

def build_corpus(data_dir: Path) -> list[dict]:
    corpus = []
    for cfg in sorted(data_dir.glob("*.cfg")):
        corpus.extend(chunk_cisco_config(cfg))
    for md in sorted(data_dir.glob("*.md")):
        corpus.extend(chunk_markdown(md))
    return corpus

if __name__ == "__main__":
    data_path = Path(__file__).resolve().parent.parent / "data"
    chunks = build_corpus(data_path)
    print(f"Indexed {len(chunks)} chunks from {data_path}:")
    for c in chunks[:6]:
        print(f" - [{c['id']}] {c['text'].splitlines()[0]}")
