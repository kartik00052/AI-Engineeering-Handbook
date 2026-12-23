# rag_from_scratch.py
# Local RAG from scratch: chunk -> embed (hashing BoW) -> cosine search -> grounded answer.
from __future__ import annotations
import math, re, hashlib
from dataclasses import dataclass

@dataclass
class Chunk:
    doc_id: str
    text: str
    meta: dict

def chunk_text(doc_id: str, text: str, size=220, overlap=40, meta=None):
    # simple recursive-ish splitter: paragraphs -> fixed windows
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    units = paras or [text]
    chunks = []
    for u in units:
        start = 0
        while start < len(u):
            end = min(len(u), start + size)
            chunk = u[start:end].strip()
            if chunk:
                chunks.append(Chunk(doc_id, chunk, meta or {}))
            if end == len(u):
                break
            start = max(0, end - overlap)
    return chunks

def tokenize(text: str):
    return re.findall(r"[a-zA-Z0-9_]+", text.lower())

def embed(text: str, dim=256):
    # Feature-hashing embedding (deterministic, no external model). Good for demo.
    v = [0.0] * dim
    toks = tokenize(text)
    for t in toks:
        h = int(hashlib.md5(t.encode()).hexdigest(), 16)
        idx = h % dim
        sign = 1.0 if (h // dim) % 2 == 0 else -1.0
        v[idx] += sign
    # L2 normalize
    norm = math.sqrt(sum(x*x for x in v)) or 1.0
    return [x / norm for x in v]

def cosine(a, b):
    return sum(x*y for x, y in zip(a, b))

class VectorIndex:
    def __init__(self): self.items = []
    def add(self, chunks):
        for c in chunks:
            self.items.append((c, embed(c.text)))
    def search(self, query, k=3, where=None):
        qv = embed(query)
        scored = []
        for c, v in self.items:
            if where and any(c.meta.get(k2) != v2 for k2, v2 in where.items()):
                continue
            scored.append((cosine(qv, v), c))
        scored.sort(key=lambda x: x[0], reverse=True)
        return scored[:k]

def generate_answer(query, results, min_score=0.05):
    # Grounded extractive "generation": abstain on weak evidence, cite retrieved chunks.
    relevant = [(score, c) for score, c in results if score >= min_score]
    if not relevant:
        return "I don't know from the indexed documents (no chunk met the relevance threshold)."
    lines = [f"Answer (grounded): based on retrieved docs for '{query}'."]
    for score, c in relevant:
        lines.append(f"- [{c.doc_id} score={score:.3f}] {c.text}")
    return "\n".join(lines)

if __name__ == "__main__":
    docs = [
        ("doc-auth", "Authentication uses JWT access tokens. Tokens expire in 15 minutes. Refresh tokens are stored in Redis.", {"topic":"auth"}),
        ("doc-db", "PostgreSQL stores users and sessions. Use SQLAlchemy for ORM and Alembic for migrations.", {"topic":"db"}),
        ("doc-agent", "The coding agent loop runs: plan, call tool, observe result, verify tests, then respond.", {"topic":"agent"}),
    ]
    index = VectorIndex()
    for doc_id, text, meta in docs:
        index.add(chunk_text(doc_id, text, size=120, overlap=20, meta=meta))
    query = "How does the agent loop work?"
    results = index.search(query, k=2)
    print(generate_answer(query, results))
    print("\nFiltered search (topic=db):")
    for score, c in index.search("Where are users stored?", k=2, where={"topic":"db"}):
        print(score, c.doc_id, c.text)
