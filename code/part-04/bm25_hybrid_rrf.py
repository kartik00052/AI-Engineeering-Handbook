# bm25_hybrid_rrf.py
# BM25 + dense(hash) retrieval + Reciprocal Rank Fusion + tiny evaluation.
from __future__ import annotations
import math, re, hashlib
from collections import Counter

DOCS = [
    {"id":"d1","text":"Python agent uses tool calls and a loop to run tests.","meta":{"lang":"py"}},
    {"id":"d2","text":"PostgreSQL with pgvector stores embeddings for semantic search.","meta":{"lang":"sql"}},
    {"id":"d3","text":"BM25 is a sparse keyword ranking function used in search engines.","meta":{"lang":"ir"}},
    {"id":"d4","text":"Hybrid search combines BM25 and vector similarity using RRF.","meta":{"lang":"ir"}},
    {"id":"d5","text":"Redis cache stores session data and rate limit counters.","meta":{"lang":"infra"}},
]

def toks(s): return re.findall(r"[a-zA-Z0-9_]+", s.lower())

def embed(text, dim=256):
    v=[0.0]*dim
    for t in toks(text):
        h=int(hashlib.md5(t.encode()).hexdigest(),16); v[h%dim]+=1
    n=math.sqrt(sum(x*x for x in v)) or 1.0
    return [x/n for x in v]

def cosine(a,b): return sum(x*y for x,y in zip(a,b))

class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.docs=docs; self.k1=k1; self.b=b
        self.doc_toks=[toks(d["text"]) for d in docs]
        self.lens=[len(t) for t in self.doc_toks]
        self.avg=sum(self.lens)/len(self.lens)
        self.df=Counter()
        for tks in self.doc_toks: self.df.update(set(tks))
        self.N=len(docs)
    def idf(self, term):
        df=self.df.get(term,0)
        return math.log(1 + (self.N - df + 0.5) / (df + 0.5))
    def score(self, query, idx):
        tks=self.doc_toks[idx]; tf=Counter(tks); dl=self.lens[idx]; s=0.0
        for q in toks(query):
            f=tf.get(q,0)
            if f==0: continue
            denom=f + self.k1*(1-self.b+self.b*dl/self.avg)
            s += self.idf(q) * (f*(self.k1+1)/denom)
        return s
    def search(self, query, k=3):
        scored=[(self.score(query,i), self.docs[i]) for i in range(self.N)]
        scored.sort(key=lambda x:x[0], reverse=True)
        return scored[:k]

def dense_search(query, k=3):
    q=embed(query)
    scored=[(cosine(q, embed(d["text"])), d) for d in DOCS]
    scored.sort(key=lambda x:x[0], reverse=True)
    return scored[:k]

def rrf(ranked_lists, k=3, c=60):
    # ranked_lists: list of lists of doc dicts (best first)
    scores={}
    for lst in ranked_lists:
        for rank, doc in enumerate(lst, start=1):
            scores[doc["id"]] = scores.get(doc["id"], 0.0) + 1.0/(c+rank)
    by_id={d["id"]:d for d in DOCS}
    ranked=sorted(scores.items(), key=lambda x:x[1], reverse=True)
    return [(s, by_id[i]) for i,s in ranked[:k]]

def precision_at_k(retrieved_ids, relevant_ids, k):
    got=retrieved_ids[:k]
    return sum(1 for x in got if x in relevant_ids)/k

def recall_at_k(retrieved_ids, relevant_ids, k):
    got=retrieved_ids[:k]
    return sum(1 for x in got if x in relevant_ids)/max(1,len(relevant_ids))

if __name__ == "__main__":
    bm25=BM25(DOCS)
    q="hybrid search bm25 vector rrf"
    b=bm25.search(q, k=3)
    d=dense_search(q, k=3)
    h=rrf([[x[1] for x in b],[x[1] for x in d]], k=3)
    print("BM25:  ", [(round(s,3),x["id"]) for s,x in b])
    print("Dense: ", [(round(s,3),x["id"]) for s,x in d])
    print("RRF:   ", [(round(s,4),x["id"]) for s,x in h])
    # tiny eval
    relevant={"d3","d4"}
    for name, ids in [("bm25",[x["id"] for _,x in b]),("dense",[x["id"] for _,x in d]),("rrf",[x["id"] for _,x in h])]:
        print(name, "P@2=", precision_at_k(ids,relevant,2), "R@3=", recall_at_k(ids,relevant,3))
