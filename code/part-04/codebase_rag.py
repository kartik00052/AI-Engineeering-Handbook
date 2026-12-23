# codebase_rag.py
# Minimal codebase RAG: ingest -> AST chunk -> index -> retrieve -> incremental reindex.
from __future__ import annotations
import ast, os, hashlib, math, re, json
from dataclasses import dataclass

@dataclass
class CodeChunk:
    path: str; symbol: str; kind: str; start: int; end: int; text: str; mtime: float

def tokenize(s): return re.findall(r"[A-Za-z_][A-Za-z0-9_]*|\d+", s.lower())

def embed(text, dim=384):
    v=[0.0]*dim
    for t in tokenize(text):
        h=int(hashlib.sha1(t.encode()).hexdigest(),16); v[h%dim]+=1
    n=math.sqrt(sum(x*x for x in v)) or 1.0
    return [x/n for x in v]

def cosine(a,b): return sum(x*y for x,y in zip(a,b))

def extract_chunks(path):
    src = open(path, "r", encoding="utf-8").read()
    mtime = os.path.getmtime(path)
    tree = ast.parse(src)
    lines = src.splitlines()
    chunks = []
    # module-level chunk
    chunks.append(CodeChunk(path, os.path.basename(path), "module", 1, len(lines), src[:800], mtime))
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            start = node.lineno
            end = getattr(node, "end_lineno", start)
            text = "\n".join(lines[start-1:end])
            kind = "class" if isinstance(node, ast.ClassDef) else "function"
            chunks.append(CodeChunk(path, node.name, kind, start, end, text, mtime))
    return chunks

def file_signature(path):
    st = os.stat(path)
    with open(path, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    return (st.st_size, st.st_mtime_ns, digest)

class CodeIndex:
    def __init__(self): self.items=[]; self.file_sig={}
    def ingest(self, root):
        for dirpath, _, files in os.walk(root):
            for fn in files:
                if not fn.endswith('.py'): continue
                path=os.path.join(dirpath, fn)
                self._index_file(path)
    def _index_file(self, path):
        sig=file_signature(path)
        self.items=[it for it in self.items if it[0].path!=path]
        for ch in extract_chunks(path):
            self.items.append((ch, embed(ch.text + " " + ch.symbol + " " + ch.path)))
        self.file_sig[path]=sig
    def incremental_update(self, root):
        seen=set()
        changed=[]
        for dirpath, _, files in os.walk(root):
            for fn in files:
                if not fn.endswith('.py'): continue
                path=os.path.join(dirpath, fn); seen.add(path)
                if self.file_sig.get(path) != file_signature(path):
                    self._index_file(path); changed.append(path)
        # remove deleted
        for old in list(self.file_sig):
            if old not in seen:
                self.items=[it for it in self.items if it[0].path!=old]
                del self.file_sig[old]; changed.append(old+" (deleted)")
        return changed
    def search(self, query, k=3):
        q=embed(query)
        scored=[(cosine(q,v), ch) for ch,v in self.items]
        scored.sort(key=lambda x:x[0], reverse=True)
        return scored[:k]
    def symbol_search(self, name):
        return [ch for ch,_ in self.items if name.lower() in ch.symbol.lower()]

if __name__ == "__main__":
    root = os.path.join(os.path.dirname(__file__), "sample_repo")
    idx = CodeIndex(); idx.ingest(root)
    q = "where is password validated during login?"
    print("QUERY:", q)
    for score, ch in idx.search(q, k=3):
        rel = os.path.relpath(ch.path, root)
        print(f"{score:.3f} {rel}:{ch.start} {ch.kind} {ch.symbol}")
    print("\nSYMBOL SEARCH 'validate_user':")
    for ch in idx.symbol_search("validate_user"):
        print(f" - {os.path.basename(ch.path)}:{ch.start} {ch.kind} {ch.symbol}")
    # incremental demo: touch a file
    p = os.path.join(root, "auth.py")
    os.utime(p, None)
    print("\nINCREMENTAL CHANGED:", idx.incremental_update(root))
