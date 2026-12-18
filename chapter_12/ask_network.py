import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat
from chapter_12.chunker import build_corpus

# Токенизатор, сохраняющий IP-адреса и имена интерфейсов целиком (стр. 168)
NET_TOKEN_RE = re.compile(r"[A-Za-z0-9_./:-]+")

def tokenize_net(text: str) -> list[str]:
    return [t.lower() for t in NET_TOKEN_RE.findall(text)]

def bm25_retrieve(query: str, corpus: list[dict], top_k: int = 3) -> list[dict]:
    """Детерминированный поиск по точным сетевым идентификаторам и ключевым словам (BM25)."""
    q_tokens = tokenize_net(query)
    doc_tokens = [tokenize_net(c["text"]) for c in corpus]
    avg_dl = sum(len(d) for d in doc_tokens) / max(len(doc_tokens), 1)
    N = len(corpus)

    df = Counter()
    for tokens in doc_tokens:
        for t in set(tokens):
            df[t] += 1

    scored = []
    k1, b = 1.5, 0.75
    for idx, tokens in enumerate(doc_tokens):
        tf = Counter(tokens)
        dl = len(tokens)
        score = 0.0
        for qt in q_tokens:
            if tf[qt] == 0:
                continue
            idf = math.log((N - df[qt] + 0.5) / (df[qt] + 0.5) + 1.0)
            num = tf[qt] * (k1 + 1.0)
            den = tf[qt] + k1 * (1.0 - b + b * (dl / avg_dl))
            score += idf * (num / den)
        if score > 0:
            scored.append((score, corpus[idx]))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [item for _, item in scored[:top_k]]

def ask_your_network(question: str, corpus: list[dict]) -> str:
    hits = bm25_retrieve(question, corpus, top_k=3)
    if not hits:
        return "Not found in network documentation (0 matching chunks)."

    context_blocks = "\n\n".join(f"[{h['id']}]\n{h['text']}" for h in hits)
    prompt = (
        "Answer the question using ONLY the retrieved network context below.\n"
        "Cite the source ID in brackets (e.g. [core-rtr-01.cfg#stanza-2]).\n"
        "If the answer is not in the context, reply 'Not found in context'.\n\n"
        f"CONTEXT:\n{context_blocks}\n\n"
        f"QUESTION: {question}"
    )
    return chat(prompt, temperature=0.0, max_tokens=200)

if __name__ == "__main__":
    data_path = Path(__file__).resolve().parent.parent / "data"
    corpus = build_corpus(data_path)

    questions = [
        "What is the IP address of the ISP-A uplink on core-rtr-01?",
        "Which syslog server IP is configured on access-sw-01 and what does the standard require?",
        "What is the BGP ASN of Site-C?",  # Вопрос, ответа на который нет в базе (проверка escape hatch)
    ]

    for q in questions:
        print(f"\nQ: {q}")
        print("A:", ask_your_network(q, corpus))
