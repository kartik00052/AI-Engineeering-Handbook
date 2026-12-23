# Part 4 — Embeddings, Vector Databases, and RAG (including Codebase RAG)

> Evidence labels: **[V] Verified**, **[O] Open-source**, **[D] Documented**, **[I] Inference**.  
> Runnable demos (no external model/API): `code/part-04/rag_from_scratch.py`, `code/part-04/bm25_hybrid_rrf.py`, `code/part-04/codebase_rag.py`.
> Demo scope note: the local demos use deterministic MD5 feature hashing (a lexical hashed bag-of-words), **not** a learned semantic embedding model. Learned embeddings (sentence-transformers, Ollama/OpenAI embedding APIs) are described conceptually and required for true paraphrase/semantic retrieval.

## Why this matters for AI engineers
LLMs have limited context and can hallucinate. RAG (Retrieval-Augmented Generation) gives the model relevant external evidence at query time: docs, tickets, or code. Coding agents also need "codebase RAG" patterns (search/index/retrieve) to work on large repos without stuffing every file into the prompt [V/O/D].

---

## 4.1 Embeddings (Core Concept)

### 1) What is it?
An embedding is a numeric vector representation of text/code/image/audio such that semantically similar items are near each other in vector space.

### 2) Why was it introduced?
Keyword matching misses meaning ("login failure" vs "auth error"). Embeddings enable semantic retrieval.

### 3) What problem does it solve?
Find relevant information by meaning, not just exact words; support clustering, dedupe, recommendation, RAG.

### 4) Simple English
An embedding turns text into coordinates for meaning.

### 5) Everyday analogy
Library map: books on similar topics are placed near each other.

### 6) Internal working (step by step)
1. Choose embedding model/tokenizer.
2. Input text is tokenized.
3. Model encodes tokens into hidden states.
4. Pool/transform into fixed-size vector.
5. Normalize (often L2) for cosine similarity.
6. Store vector + metadata + original text.
7. At query time, embed query and compare vectors.

### 7) Diagram
```mermaid
flowchart LR
    T[Text/Code Chunk] --> M[Embedding Model]
    M --> V["Vector [0.12, -0.8, ...]"]
    Q[Query] --> MQ[Embed Query]
    MQ --> S[Similarity Search]
    V --> S
    S --> K[Top-K Chunks]
```

### 8) Real-world example
- Learned semantic embedding model: Query "How is password checked?" can retrieve `auth.py:validate_user` even if the query doesn't contain "hash" or "validate_user".
- Local demo (`embed()` below, lexical feature hashing): Query "How does the agent loop work?" retrieves the chunk containing "agent loop" by token overlap; it will **not** retrieve a paraphrase with zero shared terms.

### 9) Python implementation
See `embed()` in `code/part-04/rag_from_scratch.py` (deterministic signed MD5 feature hashing / hashed bag-of-words for a local, model-free demo; lexical, not semantic).

```python
def embed(text: str, dim=256):
    v = [0.0] * dim
    for t in tokenize(text):
        h = int(hashlib.md5(t.encode()).hexdigest(), 16)
        v[h % dim] += 1.0 if (h // dim) % 2 == 0 else -1.0
    norm = math.sqrt(sum(x*x for x in v)) or 1.0
    return [x/norm for x in v]
```

### 10) Line-by-line explanation
- Tokenize text into terms.
- Hash each term to a vector index (feature hashing).
- Add signed count to that dimension (signed hashing reduces collision bias but is still lexical).
- Normalize vector so cosine is dot product.
- Limitation: no learned meaning, so synonyms/paraphrases with different tokens get near-zero similarity; production semantic retrieval swaps `embed()` for a versioned embedding model.

### 11) Input/output
Input: `"agent loop runs tests"` -> Output: length-256 normalized float vector.

### 12) Common mistakes
- Using different embedding models for indexing and querying.
- Embedding huge noisy chunks.
- Treating embeddings as exact facts.

### 13) Production considerations
- Version embedding model + dimension.
- Reindex when model/chunking changes.
- Store metadata (source, path, timestamp, ACL).

### 14) Product fit
- RAG embeddings are common AI engineering practice [I/V general].
- Coding agents publicly emphasize search/read/tool loops; some use lexical/symbol/index strategies; vector retrieval may be used in specific products/features but is not universally disclosed [V/O/D/Unknown].
- OpenCode/Gemini CLI/Claude Code/Codex all need relevant-context selection; exact retrieval stack is product-specific [V/O/D].

### 15) Interview questions
- Why can semantic search beat keyword search?
- When can keyword search still be better?

---

## 4.2 Dense vs Sparse Embeddings

### 1) What is it?
- **Dense**: low/medium-dimensional vector with many non-zero values (e.g., 384/768 dims).
- **Sparse**: very high-dimensional vector with mostly zeros (e.g., token/term weights).

### 2) Why introduced?
Dense captures meaning; sparse captures exact lexical signals. Different failure modes.

### 3) Problem solved
Dense helps paraphrases; sparse helps exact IDs, symbols, error codes.

### 4) Simple English
Dense = meaning coordinates. Sparse = keyword weight table.

### 5) Analogy
Dense: "similar vibe." Sparse: "exact words on the page."

### 6) Internal working
- Dense: neural encoder produces vector.
- Sparse: term frequency/inverted index/BM25-like weights; sometimes learned sparse (SPLADE-style, advanced).

### 7) Diagram
```mermaid
flowchart TB
    Q[Query] --> D[Dense Encoder]
    Q --> S[Sparse/BM25 Terms]
    D --> DR[Semantic matches]
    S --> SR[Keyword/symbol matches]
```

### 8) Real-world example
Query `"NullPointerException auth.py line 42"`: sparse/BM25 may win. With a **learned** dense encoder, `"where login credentials checked"` may win via semantic similarity; with the local hash demo it will not.

### 9) Python implementation
`rag_from_scratch.py` uses a 256-dim signed MD5 feature-hashing (hashed bag-of-words) vector: it is dense in shape (many slots) but lexical in meaning, **not** a learned semantic embedding. `bm25_hybrid_rrf.py` combines sparse BM25 with that same hashed feature vector via RRF. Both are model-free local stand-ins; production hybrid search replaces the hashed vector with a learned dense embedding model.

### 10) Line-by-line
BM25 scores term frequency with document-length normalization and IDF.

### 11) Input/output
BM25 query returns ranked docs with lexical relevance scores.

### 12) Common mistakes
- Using dense-only for code identifiers/errors.
- Using sparse-only for paraphrase-heavy natural language.

### 13) Production considerations
- Use hybrid for code + docs.
- Keep symbol/keyword index for exact matches.

### 14) Product fit
- Gemini CLI/OpenCode/Claude Code/Codex all expose grep/search/file discovery style tools (lexical/symbol workflows) [V/O/D].
- Dense vector retrieval is a common add-on pattern [I].

### 15) Interview questions
- Why is hybrid search strong for codebases?

---

## 4.3 Similarity: Cosine Similarity & Euclidean Distance

### 1) What is it?
Metrics to compare vectors.

### 2) Why introduced?
Need a numeric relevance score for retrieval/ranking.

### 3) Problem solved
Select nearest/most similar chunks to a query.

### 4) Simple English
Cosine measures angle (direction). Euclidean measures straight-line distance.

### 5) Analogy
Cosine: two arrows pointing same direction. Euclidean: physical distance between points.

### 6) Internal working
- Cosine: `dot(a,b)/(||a||*||b||)`; range [-1,1] (often [0,1] for non-negative embeddings).
- Euclidean: `sqrt(sum((a_i-b_i)^2))`.

### 7) Diagram
```mermaid
flowchart LR
    A[Vector A] --> C[Cosine: angle]
    B[Vector B] --> C
    A --> E[Euclidean: distance]
    B --> E
```

### 8) Real-world example
Normalized sentence embeddings often use cosine/dot product.

### 9) Python implementation
```python
import math
def cosine(a,b): return sum(x*y for x,y in zip(a,b))/(math.sqrt(sum(x*x for x in a))*math.sqrt(sum(y*y for y in b)))
def euclidean(a,b): return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))
```

### 10) Line-by-line
Dot product measures alignment; norms scale; Euclidean sums squared diffs.

### 11) Input/output
`cosine([1,2],[2,4])=1.0`, `euclidean([1,2],[2,4])=2.236...`

### 12) Common mistakes
- Comparing cosine scores across different embedding models.
- Forgetting normalization assumptions.

### 13) Production considerations
- Pick metric matching embedding model recommendation.
- Store normalized vectors when using cosine.

### 14) Product fit
- Common in RAG/vector DBs (FAISS/Qdrant/pgvector) [V/I].

### 15) Interview questions
- When prefer dot product over cosine?

---

## 4.4 Vector Indexing

### 1) What is it?
Data structure/algorithm for fast nearest-neighbor search over many vectors.

### 2) Why introduced?
Linear scan is slow for large corpora.

### 3) Problem solved
Low-latency top-k retrieval at scale.

### 4) Simple English
An index is a smart way to avoid checking every vector.

### 5) Analogy
Book index vs reading every page.

### 6) Internal working (common types)
- Flat: exact scan (small data).
- IVF: cluster vectors, search nearest clusters.
- HNSW: graph-based approximate nearest neighbor.
- PQ/IVFPQ: compressed vectors for memory.

### 7) Diagram
```mermaid
flowchart TD
    Q[Query vector] --> I[Index]
    I -->|HNSW/IVF/Flat| C[Candidate vectors]
    C --> K[Top-K results]
```

### 8) Real-world example
Codebase with 200k chunks uses HNSW for fast retrieval.

### 9) Python implementation
Simple flat index in `rag_from_scratch.py` (`VectorIndex.search` scans all).

### 10) Line-by-line
Compute query embedding, score each chunk, sort, return top-k.

### 11) Input/output
Query -> top-k `(score, chunk)`.

### 12) Common mistakes
- Using ANN too early for tiny datasets.
- Not measuring recall/latency tradeoff.

### 13) Production considerations
- Tune index params (efSearch/nprobe).
- Monitor p95 latency, recall@k, memory.

### 14) Product fit
- Vector indexing is infra-level choice; no evidence all studied products use same index [I].

### 15) Interview questions
- Explain HNSW vs IVF tradeoffs.

---

## 4.5 Chunking Strategies (Recursive, Overlapping, Metadata)

### 1) What is it?
Splitting documents/code into retrievable units (chunks).

### 2) Why introduced?
Models and embedding models have limits; whole files/docs are too big/noisy.

### 3) Problem solved
Improves retrieval precision and context fit.

### 4) Simple English
Cut documents into useful pieces with labels.

### 5) Analogy
Indexing book sections, not the whole book as one blob.

### 6) Internal working
1. Parse source (text/markdown/code).
2. Split by structure (headings/functions/classes/paragraphs).
3. Apply size limit.
4. Add overlap for boundary continuity.
5. Attach metadata (path, symbol, lines, ACL, timestamp).

### 7) Diagram
```mermaid
flowchart LR
    D[Document/File] --> S[Structural split]
    S --> R[Recursive size split]
    R --> O[Overlap window]
    O --> M[Metadata attach]
    M --> C[(Chunk store)]
```

### 8) Real-world example
AST chunking stores each function as chunk with `path`, `symbol`, `start_line`.

### 9) Python implementation
`chunk_text()` in `rag_from_scratch.py`; `extract_chunks()` in `codebase_rag.py`.

### 10) Line-by-line
- Text chunker splits by paragraphs then fixed windows with overlap.
- Code chunker uses `ast.parse` and function/class line ranges.

### 11) Input/output
Input file -> chunk objects with metadata.

### 12) Common mistakes
- Fixed-size only on code (splits functions badly).
- No overlap -> lost context at edges.
- Missing metadata -> cannot cite/filter.

### 13) Production considerations
- Chunk by semantic/structural boundaries first.
- Keep chunk IDs stable for incremental updates.
- Store source offsets/line numbers for citations.

### 14) Product fit
- Code-aware context selection is essential for coding agents [I].
- Claude/Codex/Gemini/OpenCode use file/read/search/tool-based context assembly; exact chunking internals not always public [V/O/D/Unknown].

### 15) Interview questions
- How would you chunk Python code vs Markdown docs?

---

## 4.6 Vector Stores: FAISS, Chroma, Qdrant, PostgreSQL+pgvector

### 1) What is it?
Systems/libraries to store vectors + metadata and run similarity search.

### 2) Why introduced?
Need persistence, filtering, scaling, and operational features beyond in-memory lists.

### 3) Problem solved
Store/retrieve embeddings reliably.

### 4) Simple English
A database specialized for "find similar vectors."

### 5) Analogy
SQL DB stores rows; vector DB/index stores meaning-vectors.

### 6) Internal working (typical)
1. Upsert vector + id + metadata.
2. Build/update index.
3. Query with vector + top-k + filters.
4. Return ids/scores/payload.

### 7) Diagram
```mermaid
flowchart LR
    E[Embedder] --> VS[(Vector Store)]
    VS --> F[FAISS local index]
    VS --> C[Chroma local/dev DB]
    VS --> Q[Qdrant service]
    VS --> P[Postgres + pgvector]
```

### 8) Real-world example
Store code chunks in pgvector with `repo`, `path`, `commit_sha` metadata.

### 9) Python implementation (minimal examples)

```python
# FAISS (flat L2) - requires: pip install faiss-cpu numpy
import numpy as np, faiss
xb = np.array([[1,0,0],[0,1,0],[0.9,0.1,0]], dtype='float32')
index = faiss.IndexFlatL2(3); index.add(xb)
D,I = index.search(np.array([[1,0,0]], dtype='float32'), k=2)
print(I, D)
# Note: IndexFlatL2 returns SQUARED L2 distances (lower is closer), not cosine similarity.
# For cosine, L2-normalize vectors and use IndexFlatIP (inner product = cosine) or faiss.METRIC_INNER_PRODUCT.
```

```python
# Chroma - requires: pip install chromadb
import chromadb
client = chromadb.Client()
col = client.create_collection("docs")
col.add(ids=["1"], documents=["JWT tokens expire in 15 minutes"], metadatas=[{"topic":"auth"}])
print(col.query(query_texts=["token expiry"], n_results=1))
```

```python
# Qdrant - requires: pip install qdrant-client
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
client = QdrantClient(":memory:")
client.create_collection("docs", vectors_config=VectorParams(size=3, distance=Distance.COSINE))
client.upsert("docs", [PointStruct(id=1, vector=[1,0,0], payload={"topic":"auth"})])
# qdrant-client >= 1.10: use query_points (client.search is deprecated in newer versions)
print(client.query_points("docs", query=[0.9,0.1,0], limit=1))
```

Pin library versions in your project: FAISS distance semantics and Qdrant client APIs vary across releases.

```sql
-- PostgreSQL + pgvector
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE code_chunks (
  id bigserial primary key,
  repo text, path text, symbol text,
  content text,
  embedding vector(384),
  metadata jsonb
);
-- query (cosine distance operator depends on pgvector version/config)
-- SELECT path, symbol FROM code_chunks ORDER BY embedding <=> $1 LIMIT 5;
```

### 10) Line-by-line
- FAISS: creates index, adds vectors, searches nearest.
- Chroma: stores documents+metadata and can manage embeddings/query.
- Qdrant: typed collection + payload filters.
- pgvector: keeps vectors near relational data.

### 11) Input/output
All return nearest IDs/documents/points with scores.

### 12) Common mistakes
- No metadata filters (returns wrong tenant/repo).
- Ignoring index rebuild/update strategy.

### 13) Production considerations
- ACL/tenant filters are mandatory.
- Backups, migrations, observability.
- Choose by scale/ops: FAISS (library), Chroma (dev/local), Qdrant (service), pgvector (SQL-native).

### 14) Product fit
- These are common implementation options [I].
- Do not claim Claude/Codex/ChatGPT/Gemini/Antigravity/OpenCode use a specific one without evidence. OpenCode/Gemini CLI codebases are inspectable for actual storage choices [O/V].

### 15) Interview questions
- When choose pgvector over a dedicated vector DB?

---

## 4.7 BM25, Hybrid Search, and RRF

### 1) What is it?
- **BM25**: lexical ranking based on term frequency + inverse document frequency + length normalization.
- **Hybrid search**: combine lexical and dense retrieval.
- **RRF (Reciprocal Rank Fusion)**: merge ranked lists by rank position.

### 2) Why introduced?
No single retriever wins all queries.

### 3) Problem solved
Better recall/precision across paraphrases and exact-token queries.

### 4) Simple English
Use keyword search and meaning search together, then merge results.

### 5) Analogy
Ask two experts (keyword expert + meaning expert) and combine their ranked lists.

### 6) Internal working
1. Run BM25 top-k.
2. Run dense top-k.
3. Fuse with RRF: `score += 1/(c + rank)`.
4. Return merged top-k.

### 7) Diagram
```mermaid
flowchart LR
    Q[Query] --> B[BM25]
    Q --> D[Dense Vector Search]
    B --> RRF[RRF Fuse]
    D --> RRF
    RRF --> K[Top-K Chunks]
```

### 8) Real-world example
`bm25_hybrid_rrf.py` query `"hybrid search bm25 vector rrf"` ranks `d4` top.

### 9) Python implementation
See `code/part-04/bm25_hybrid_rrf.py`.

### 10) Line-by-line
- BM25 computes IDF and TF saturation.
- Dense uses cosine on hashed vectors.
- RRF sums reciprocal ranks across lists.

### 11) Input/output
Prints BM25/Dense/RRF rankings and P@2/R@3.

### 12) Common mistakes
- Merging scores with incompatible scales instead of ranks.
- No eval to prove hybrid is better.

### 13) Production considerations
- Tune k per retriever and fusion constant.
- Add metadata filters before/after fusion.

### 14) Product fit
- Lexical search is clearly common in coding agents (grep/ripgrep) [V/O/D].
- Hybrid+RRF is a strong implementation pattern for AI engineer-built systems [I].

### 15) Interview questions
- Why RRF over score normalization?

---

## 4.8 Reranking and Cross-Encoders

### 1) What is it?
A second-stage model that re-scores query-chunk candidates more accurately.

### 2) Why introduced?
First-stage retrieval (BM25/vector) is fast but coarse.

### 3) Problem solved
Improves top results quality (precision@k).

### 4) Simple English
Retrieve many quickly, then carefully re-check the best ones.

### 5) Analogy
Google search retrieves many pages; you open top few and judge relevance.

### 6) Internal working
- Bi-encoder: embed query and doc separately (fast).
- Cross-encoder: feed `[query, doc]` together into transformer for relevance score (slower, accurate).

### 7) Diagram
```mermaid
flowchart LR
    Q[Query] --> R1[Retriever Top-50]
    R1 --> R2[Cross-Encoder Rerank]
    R2 --> R3[Top-5 to LLM]
```

### 8) Real-world example
Retrieve 50 code chunks, rerank to 5 most relevant for the failing test.

### 9) Python implementation (conceptual/local-friendly)
```python
# Pseudocode-ish API shape (install sentence-transformers for real use)
# from sentence_transformers import CrossEncoder
# reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
# pairs = [(query, chunk.text) for chunk in candidates]
# scores = reranker.predict(pairs)
```

### 10) Line-by-line
Cross-encoder scores pairwise relevance; sort by score descending.

### 11) Input/output
Input: query + candidates. Output: reranked candidates.

### 12) Common mistakes
- Reranking too many candidates (latency).
- No timeout/fallback.

### 13) Production considerations
- Candidate set 20-100 typical; tune for latency.
- Cache reranker scores for repeated queries when safe.

### 14) Product fit
- Common in production RAG systems [I/D general].
- Not publicly confirmed as a component in all studied products.

### 15) Interview questions
- Bi-encoder vs cross-encoder tradeoff?

---

## 4.9 Retrieval Evaluation

### 1) What is it?
Measuring retrieval quality with labeled queries and relevant documents.

### 2) Why introduced?
Without metrics, RAG changes are guesswork.

### 3) Problem solved
Detect regressions and compare chunking/embedding/ranker choices.

### 4) Simple English
Test whether search returns the right evidence.

### 5) Analogy
Grading a search engine with an answer key.

### 6) Internal working
1. Build eval set: query -> relevant chunk IDs.
2. Run retrieval.
3. Compute metrics (Precision@k, Recall@k, MRR, nDCG).
4. Compare variants.

### 7) Diagram
```mermaid
flowchart LR
    Q[Eval Queries] --> RET[Retriever]
    RET --> M[Metrics]
    GOLD[Relevant IDs] --> M
    M --> D[Ship/Reject change]
```

### 8) Real-world example
`bm25_hybrid_rrf.py` prints P@2 and R@3.

### 9) Python implementation
See `precision_at_k` / `recall_at_k` in `code/part-04/bm25_hybrid_rrf.py`.

### 10) Line-by-line
Precision: fraction retrieved that are relevant. Recall: fraction relevant that were retrieved.

### 11) Input/output
`bm25 P@2=1.0 R@3=1.0` (tiny demo set).

### 12) Common mistakes
- Evaluating generation only, not retrieval.
- Tiny biased eval set.

### 13) Production considerations
- Track by query type (keyword, paraphrase, code symbol, multi-hop).
- Log retrieved chunks and final answer for debugging.

### 14) Product fit
- Eval/telemetry is core for agent systems (Claude Code/OpenAI/Gemini ecosystems all emphasize eval/feedback loops in docs/platforms) [D/V].

### 15) Interview questions
- Why can a good LLM still fail with bad retrieval?

---

## 4.10 Query Rewriting, Multi-Query Retrieval, and Context Compression

### 1) What is it?
Techniques to improve retrieval/context quality:
- **Query rewriting**: rephrase query for search.
- **Multi-query retrieval**: generate multiple query variants.
- **Context compression**: keep only relevant retrieved lines/facts.

### 2) Why introduced?
User queries are vague; one query misses relevant docs; retrieved chunks are noisy.

### 3) Problem solved
Higher recall and cleaner context.

### 4) Simple English
Ask the search in several better ways, then keep only useful parts.

### 5) Analogy
If "phone not working" fails, also search "battery dead", "screen black", "won't turn on".

### 6) Internal working
```mermaid
flowchart TD
    U[User query] --> RW[Rewrite/expand]
    RW --> MQ[Multiple queries]
    MQ --> RET[Retrieve per query]
    RET --> FUSE[Fuse/dedupe]
    FUSE --> CMP[Compress to relevant spans]
    CMP --> LLM[LLM answer]
```

### 7) Real-world example
"fix login bug" -> rewrite to "validate_user password hash auth.py login failing test".

### 8) Python implementation (simple)
```python
def rewrite_query(q):
    q=q.lower()
    rewrites=[q]
    if "login" in q: rewrites.append(q+" authentication validate_user password")
    if "bug" in q: rewrites.append(q.replace("bug","failing test error"))
    return list(dict.fromkeys(rewrites))
```

### 9) Line-by-line
Creates deterministic variants; dedupes while preserving order.

### 10) Input/output
`"login bug"` -> multiple search queries.

### 11) Common mistakes
- Rewrites drift from user intent.
- Compression removes critical constraints.

### 12) Production considerations
- Limit rewrite count (cost/latency).
- Keep citations to original chunks.

### 13) Product fit
- Context selection/compression is visible in Claude Code compaction and coding-agent context management patterns [V/O/D].

### 14) Interview questions
- How do multi-query retrieval and RRF work together?

### 15) Practical note
Use LLM for rewriting only when cheap/needed; deterministic rules can help for code.

---

## 4.11 Agentic RAG

### 1) What is it?
RAG where an agent decides when/what to retrieve, which tool/index to use, and whether to retrieve again.

### 2) Why introduced?
Static one-shot retrieval fails on multi-step questions.

### 3) Problem solved
Adaptive retrieval for complex tasks (debugging, multi-file code changes).

### 4) Simple English
The agent can search, read, think, and search again.

### 5) Analogy
A researcher who keeps looking up references until confident.

### 6) Internal working
1. Parse task.
2. Plan retrieval.
3. Search/index lookup.
4. Read top files/chunks.
5. If insufficient, refine query and retrieve again.
6. Answer/act with evidence.

### 7) Diagram
```mermaid
stateDiagram-v2
    [*] --> Plan
    Plan --> Retrieve
    Retrieve --> ReadEvidence
    ReadEvidence --> Enough
    Enough --> Answer: yes
    Enough --> RefineQuery: no
    RefineQuery --> Retrieve
    Answer --> [*]
```

### 8) Real-world example
"Why login fails?" -> search `login` -> read `app.py` -> search `validate_user` -> read `auth.py` -> answer.

### 9) Python implementation
`codebase_rag.py` demonstrates retrieve + symbol search; an agent loop can call these as tools.

### 10) Line-by-line
Index search gives candidate chunks; symbol search gives exact symbol locations.

### 11) Input/output
Query returns ranked code chunks with `file:line`.

### 12) Common mistakes
- Infinite retrieve loop (no step limit).
- No evidence citation.

### 13) Production considerations
- Max retrieval steps, timeouts, caching.
- Log query, retrieved IDs, selected spans.

### 14) Product fit
- Claude Code/Codex/Gemini CLI/OpenCode/Antigravity are agentic systems that can iteratively search/read/act [V/O/D].
- This is the core pattern behind "codebase RAG" in coding agents even when implemented with local tools instead of vector DBs [I].

### 15) Interview questions
- When is agentic RAG worth the extra latency/cost?

---

## 4.12 Codebase RAG (Practical for Coding Agents)

### 1) What is it?
Retrieval system specialized for source code and repo knowledge.

### 2) Why introduced?
Large repos cannot fit in context; agents need the right files/symbols quickly.

### 3) Problem solved
Find relevant code for a task with minimal tokens.

### 4) Simple English
Search the repo smartly, then show the model only relevant code.

### 5) Analogy
Using IDE "Go to definition" + search instead of reading every file.

### 6) Internal working (end-to-end)
1. **Repo ingestion**: walk files.
2. **File filtering**: ignore `.git`, binaries, vendor, generated files, secrets.
3. **AST parsing**: parse language syntax.
4. **Function/class extraction**: chunk by symbol.
5. **Dependency analysis**: imports/call graph hints.
6. **Symbol search**: exact name lookup.
7. **Code chunking**: module + symbol chunks with line ranges.
8. **Code embeddings**: learned semantic vectors in production (the local `codebase_rag.py` demo uses hashed lexical vectors as a stand-in).
9. **Repository indexing**: lexical + vector (+ metadata).
10. **Relevant file retrieval**: hybrid query.
11. **Incremental indexing**: reindex changed files only.

### 7) Diagram
```mermaid
flowchart TD
    R[Repo] --> F[Filter files]
    F --> A[AST parse]
    A --> C[Symbol chunks + metadata]
    C --> L[Lexical index/BM25]
    C --> V[Vector index]
    Q[Task/Question] --> H[Hybrid retrieval]
    L --> H
    V --> H
    H --> K[Top code chunks file:line]
    K --> M[LLM/Agent]
    M -->|needs more| Q
```

### 8) Real-world example
Task: "Why login fails?" -> retrieves `app.py:login` and `auth.py:validate_user` (`code/part-04/codebase_rag.py`).

### 9) Python implementation
See `code/part-04/codebase_rag.py`.

### 10) Line-by-line (key parts)
- `extract_chunks()` parses AST and emits module/function/class chunks.
- `ingest()` walks `.py` files and indexes embeddings.
- `search()` ranks by cosine similarity.
- `symbol_search()` does exact-ish symbol match.
- `incremental_update()` compares a `(size, mtime_ns, sha256)` file signature to reindex changed/deleted files; a content hash avoids missing same-second edits or clock skew.

### 11) Input/output
Query: `"where is password validated during login?"`  
Output: ranked `app.py:5 function login`, `auth.py:7 function validate_user` (with scores).

### 12) Common mistakes
- Indexing secrets/vendor/build outputs.
- No line numbers/provenance.
- Full reindex on every query.
- Ignoring language-specific parsing.

### 13) Production considerations
- Use ripgrep/tree-sitter/LSP for robust symbol/lexical signals.
- Store commit SHA and file hash.
- Respect .gitignore and permissions.
- Multi-language parser support.

### 14) Product fit
- **Claude Code**: uses file/search/tool-based context gathering; MCP/code intelligence extensions can augment capabilities [V].
- **Codex**: tool-driven agent loop reads/searches files and executes commands; AGENTS/env context included [V/O].
- **Gemini CLI**: file discovery, memory discovery, tools, and repo-aware workflows [V/D].
- **OpenCode**: file tools + LSP/permissions/sessions; code indexing/retrieval approaches are implementation-specific [O].
- **Antigravity**: agent reads/searches workspace and uses tools/MCP context [D].
- All: exact internal "codebase RAG" stack is not uniform/public; safe common claim is "iterative retrieval + selective context" [I].

### 15) Interview questions
- Design codebase retrieval for a 1M-line monorepo with low latency.

---

## 4.13 Build RAG from Scratch (before frameworks)

### Minimal architecture
```mermaid
sequenceDiagram
    participant U as User
    participant A as App
    participant I as Index
    participant L as LLM
    U->>A: Question
    A->>I: Embed query + retrieve top-k
    I-->>A: Chunks + metadata
    A->>A: Build grounded prompt/context
    A->>L: Question + retrieved evidence
    L-->>A: Answer (with citations)
    A-->>U: Response
```

### Grounded prompt template
```text
Answer using only the evidence.
If evidence is insufficient, say "I don't know".
Cite sources as [doc_id].
Question: ...
Evidence:
[doc-id] ...
```

### Where LangChain/LangGraph fit (after basics)
- **LangChain**: abstractions for loaders/splitters/retrievers/chains.
- **LangGraph**: stateful orchestration for agentic RAG (retrieve -> grade -> rewrite -> answer).
- Use them after understanding the raw pipeline so debugging is possible [I].

---

## Part 4 Exercises
1. Add metadata filtering by `repo` and `path prefix` to `rag_from_scratch.py`.
2. Replace hash embedding with a real local embedding model (e.g., sentence-transformers) and compare retrieval.
3. Add MRR and nDCG to `bm25_hybrid_rrf.py`.
4. Extend `codebase_rag.py` to index `.ts` files and add import/dependency extraction.
5. Add a "retrieve again" loop when top score is below threshold (agentic RAG).

## Common Mistakes (RAG)
- No evaluation dataset.
- Chunking ignores structure.
- Missing metadata/ACL filters.
- Sending retrieved chunks without source citations.
- Using vector-only search for exact code symbols/errors.

## Production Considerations
- Observability: log query, retrieved IDs, scores, latency, token usage.
- Security: tenant isolation, secret redaction, prompt-injection-safe retrieval.
- Freshness: incremental indexing on file change/commit.
- Cost: cache embeddings/retrieval; limit top-k and reranker candidates.

## Interview Questions
- Explain RAG end-to-end.
- Dense vs sparse vs hybrid retrieval?
- How do you evaluate RAG quality?
- Design codebase RAG for a monorepo.
- How does agentic RAG differ from basic RAG?

## References
- Claude Code context/search/tool model: https://code.claude.com/docs/en/how-claude-code-works [V]
- OpenAI Codex agent loop (tool-driven retrieval/actions): https://openai.com/index/unrolling-the-codex-agent-loop/ [V]
- Gemini CLI architecture/memory discovery: https://google-gemini.github.io/gemini-cli/docs/architecture.html , https://github.com/google-gemini/gemini-cli/blob/main/docs/core/index.md [V]
- OpenCode repo (open-source coding agent): https://github.com/anomalyco/opencode [O]
- FAISS: https://github.com/facebookresearch/faiss [O/V]
- Chroma: https://docs.trychroma.com/ [V/D]
- Qdrant: https://qdrant.tech/documentation/ [V/D]
- pgvector: https://github.com/pgvector/pgvector [O/V]
- BM25 (classic IR): Robertson/Zaragoza, "The Probabilistic Relevance Framework: BM25 and Beyond" [V]
