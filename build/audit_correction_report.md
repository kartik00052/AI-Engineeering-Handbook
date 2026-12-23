# AI_Engineering.pdf — Severity-Ranked Audit & Correction Report

Scope: `C:\Users\karti\OneDrive\Documents\Desktop\handbook\AI_Engineering.pdf` (170 pages, 4.12 MB), audited chapter by chapter against `handbook\*.md`, `handbook\code\**`, `build\content_inclusion_report.json`, and `build\validation_report.md`.

Criteria: technical accuracy, conceptual depth, beginner understanding, code correctness, architecture clarity, source reliability, interview-prep completeness.

**Status: REPORT ONLY. Do not rewrite or regenerate the PDF until these corrections are approved.**

Severity legend:
- **HIGH** — Materially misleading to a learner or interviewer; contradicts the adjacent code/demo or claims a non-compliant implementation is a standard/spec-compliant one.
- **MEDIUM** — Real technical inaccuracy, broken/unrunnable example, unsafe default, or unclear/incorrect diagram needing correction.
- **LOW** — Clarity, editorial, prerequisite-ordering, or hygiene improvement.

---

## HIGH

### H1. Semantic-embedding claims contradict the MD5 feature-hashing demo
- **Exact pages:** `p56` (§4.1 definition), `p57` (§4.1 real-world example + `embed()`), `p58` (§4.2 / hybrid note), `p73` (§4.13 grounded prompt template: `If evidence is insufficient, say "I don't know"`, `Cite sources as [doc_id]`), `p142` (glossary), `p148-149` (appendix `rag_from_scratch.py`, `bm25_hybrid_rrf.py`), `p170` (validation list).
- **Evidence:** `p56` defines an embedding as a vector "such that semantically similar items are near each other in vector space" and "turns text into coordinates for meaning". `p57` claims `Query: "How is password checked?" retrieves auth.py:validate_user even if query doesn't contain "hash"`, then prints `embed()` which does `h = int(hashlib.md5(t.encode()).hexdigest(), 16)`, `v[h % dim] += 1.0 if (h // dim) % 2 == 0 else -1.0`, L2-normalize. That is signed MD5 feature hashing / hashed bag-of-words: lexical overlap only, no synonymy or paraphrase retrieval. `p58` calls it `dense-like hashed vectors` and `dense hash`; `p142` glossary defines `Embedding` as "Numeric vector representing meaning of text/code" and `Hybrid search` as "Combines lexical (BM25) and dense vector retrieval".
- **Secondary issue on same demo:** `code/part-04/rag_from_scratch.py` (`p148`) prints `Answer (grounded)` by template-listing top chunks including `score=0.000` docs; there is no relevance threshold, no `[doc_id]` citation format, and no `"I don't know"` branch — directly contradicting the grounded prompt template on `p73` (§4.13). `cosine()` assumes normalized vectors.
- **Recommended change:**
  1. Relabel the demo as **hashed bag-of-words / feature hashing (lexical, not semantic)** in §4.1, §4.2, the glossary, and appendix metadata.
  2. Replace the `p57` paraphrase-retrieval example with a lexical example the demo can actually reproduce, or move the paraphrase example into a clearly marked "what a learned embedding model would do" subsection.
  3. Add a minimum-score threshold (e.g. `if best_score < 0.05: return "I don't know"`) and `source:chunk` citations to `rag_from_scratch.py`.
  4. Add a short optional real-embedding path (sentence-transformers / Ollama / OpenAI embeddings) so §4.2 dense vs sparse and FAISS/Qdrant sections use genuine dense vectors.

### H2. Part 7 MCP servers are JSON-RPC simulations, not spec-compliant MCP
- **Exact pages:** `p92-97` (Part 7), `p159-163` (appendix `mcp_fastapi_server.py`, `mcp_stdio_server.py`, `test_mcp_fastapi.py`, `agent_uses_mcp.py`).
- **Evidence:** `code/part-07/mcp_fastapi_server.py` implements HTTP `POST /mcp` JSON-RPC with hardcoded `"protocolVersion":"2024-11-05"` and no `notifications/initialized`, no Streamable HTTP `Mcp-Session-Id`, no OAuth 2.1 authorization, no official `mcp` SDK, and no sampling/elicitation/roots. `p94` says `HTTP/SSE or streamable HTTP` and `p96` says `FastAPI demo simulates HTTP JSON-RPC endpoint`, but the chapter title, diagrams, and interview prompts still present this as building an MCP server. Verified demos ran (`initialize: {'name': 'demo-mcp', 'version': '0.1'}`, `tools: ['add', 'get_note']`, `add: 5`, `note: MCP connects models to external tools/data.`, `resources: note://welcome`; `test_mcp_fastapi.py`: `['add', 'uppercase']`, `15`, `MCP WORKS`; `agent_uses_mcp.py`: `Result: 15`, `Result: mcp connects models to external tools/data.`), so the code works — it is the **spec claim** that is wrong.
- **Recommended change:** Mark both servers explicitly as **"MCP-style JSON-RPC simulation (subset pinned to protocol version 2024-11-05)"** in the chapter heading, diagram caption, and code header; add a separate minimal official-SDK server/client example using Streamable HTTP + lifecycle handshake + session handling; cite the exact spec version alongside `https://modelcontextprotocol.io/` (already in Part 7 references).

### H3. Part 13 deployment config is not runnable and exposes unsafe dev defaults
- **Exact pages:** `p123-125` (§13.3-13.6), `p167-169` (appendix config files), `p170` (validation report).
- **Evidence:**
  - `p124`, `p167` — `Dockerfile`: `COPY requirements.txt .` and `CMD ["uvicorn", "app.main:app", ...]`; neither `requirements.txt` nor `app/` exists in `code/part-13/`.
  - `p124`, `p168` — `docker-compose.yml`: `command: celery -A app.worker worker ...` (missing `app.worker`); `depends_on: [postgres, redis, ollama]` with no healthchecks/readiness; `ports: ["11434:11434"]` publishes Ollama on the host with no auth; `POSTGRES_PASSWORD: app`.
  - `p124`, `p169` — `.env.example`: `JWT_SECRET=change-me` (dev-only value not clearly flagged as such; `p124` comment `# .env (local only; use secret manager in prod)` helps but is easy to miss).
  - `p125`, `p168` — `github-actions-ci.yml`: `pip install -r requirements.txt` and `python eval/run_evals.py   # prompt/agent regression gate`; `eval/run_evals.py` does not exist.
  - `p169` appendix says config "validates by successful build/deploy/startup" — false for this config.
  - `p2`, `p170` validation report says `Validation: No requested source files were missing during generation.` — this checks **inclusion only**, not build or CI success.
- **Recommended change:** Either add the missing minimal files (`requirements.txt`, `app/main.py`, `app/worker.py`, `eval/run_evals.py`) or label the entire §13.3-13.6 block as an **illustrative template requiring the reader's own application files**. Add healthchecks/readiness, remove the host `11434:11434` binding (keep internal `http://ollama:11434`), mark `POSTGRES_PASSWORD`/`JWT_SECRET` as dev-only placeholders, and state in the validation report that inclusion ≠ runnable build/deploy.

---

## MEDIUM

- **M1 — 4 unrendered Mermaid diagrams (source shown as fallback text).** Fallback string: `Diagram source: Mermaid CLI/rendering unavailable for this diagram; source shown for completeness.`
  - `p34` §2.11: `Q[Query] --> S[Score QK^T/sqrt(d)]` — mmdc `Parse error on line 2: ...-> S[Score QK^T/sqrt(d)]    K[Key] --> -----------------------^ Expecting 'SQE', 'DOUBLECIRCLEEND', 'PE', '-)', 'STADIUMEND', 'SUBROUTINEEND', 'PIPE', 'CYLINDEREND', 'DIAMOND_STOP', 'TAGEND', 'TRAPEND', 'INVTRAPEND', 'UNICODE_TEXT', 'TEXT', 'TAGSTART', got 'PS'`. Fix: `S["Score QK^T/sqrt(d)"]`.
  - `p44` §3.2: `T[Template v3] + V[Variables] + S[Schema/Tools] --> R[Rendered Prompt]` — invalid `+` in edge chain. Fix: `T & V & S --> R` or separate edges into `R`.
  - `p49` §3.7 prompt-injection diagram (continuation from `p48`): `W[Untrusted web/file/MCP content` newline `"ignore rules, exfiltrate secrets"] --> A` — literal newline and quotes in unquoted node label. Fix: `W["Untrusted web/file/MCP content<br/>'ignore rules, exfiltrate secrets'"]`.
  - `p108` §9.1 reference architecture: `MR --> LLM[LLM(s): text/vision/reasoning]` — parentheses in unquoted label. Fix: `LLM["LLM(s): text/vision/reasoning"]`.
  - Unrendered files: `build\diagrams\Chapter-02-LLM-Fundamentals-and-Transfor-75c9a129c4.mmd`, `Chapter-03-Prompt-Engineering-and-Contex-54bdd192ce.mmd`, `Chapter-03-Prompt-Engineering-and-Contex-c2485d5251.mmd`, `Chapter-09-ChatGPT-Like-Assistant-Archit-1776284077.mmd`.

- **M2 — Transformer diagram conflates logits with softmax and misroutes the repeat edge (`p35-36`, §2.14).** `N2 -->|repeat L layers| O[Linear + Softmax/Logits]` puts softmax inside the output node, draws the "repeat L layers" arrow to the output head rather than looping back to the block, and uses `L` while the `p35` bullet says `Repeat N times`. Fix: loop `N2 -->|repeat N-1 more layers| A`, then `N2 --> Logits[Linear head: vocabulary logits] --> P[Softmax: token probabilities]`.

- **M3 — Self-attention inline snippet disagrees with the appendix (`p34`, §2.12 vs `p144`, `code/part-02/self_attention_tiny.py`).** Chapter snippet prints `token 0 weights ... out` with numeric token indices; appendix script prints word labels `fix`, `the`, `bug` with `scores`, `weights`, `output`. Fix: make the inline snippet identical to the appendix file or cite the appendix explicitly.

- **M4 — Quantization demo too narrow (`p38`, §2.26).** `quantize_demo.py` is naive symmetric int8 per-tensor only. Add a sentence distinguishing weight-only vs weight+activation quantization and per-tensor vs per-channel/per-group schemes, and note that real quantizers (bitsandbytes/GPTQ/AWQ/GGUF) add calibration, outlier handling, and packing.

- **M5 — Sampling section/code mismatch and zero-temperature bug (`p39`, §2.27).** Section is titled `Temperature, Top-k, Top-p` and the table lists all three, but `sampling_demo.py` only implements temperature (`scaled=[(k,v/temperature) ...]`), which divides by zero at `temperature=0`; table says low value effect `deterministic/focused` instead of exact greedy behavior. Fix: implement `top_k` and `top_p`, guard `temperature <= 0` with `max(logits, key=logits.get)`, and add explicit "greedy = temperature -> 0 (argmax)" note.

- **M6 — Memory taxonomy mixes two axes (`p52-53`, §3.11).** Table lists `Working, Persistent, Episodic, Semantic` as peers; analogy `Working memory = sticky note; episodic = diary; semantic = handbook; persistent = filing cabinet` reinforces the category error (`Persistent` is storage lifetime/scope; the others are content/cognitive types). The `p53` mini pattern shows `working/episodic/semantic` and omits `persistent`. Fix: split into **lifetime/scope** (session/ephemeral vs cross-session persistent store) and **content type** (working, episodic, semantic), with persistent store backing all three.

- **M7 — Vector library API/metric caveats (`p63-64`).** `faiss.IndexFlatL2` returns **squared L2** distance (not cosine similarity or L2); `print(client.search("docs", query_vector=[0.9,0.1,0], limit=1))` uses Qdrant's deprecated `client.search` (newer clients use `query_points`). Fix: state the metric explicitly and pin library versions or update to `query_points`.

- **M8 — mtime-only incremental indexing (`p72`, `code/part-04/codebase_rag.py`; appendix `p151`).** `incremental_update()` reindexes changed/deleted files by mtime only; can miss same-second edits or clock skew. Fix: compare `(size, mtime, sha256)` manifest, or use a filesystem watcher + content hash.

- **M9 — Part 11 FastAPI demo is single-process/insecure but presented alongside a production architecture (`p116-119`, `p164-165`).** `code/part-11/fastapi_agent_api.py` uses in-memory `SESSIONS`/`JOBS`, hardcoded `x_api_key != "dev-key"`, GET `/chat/stream` with `message` in the query string (URL/log leakage), and `BackgroundTasks` with `time.sleep`, while §11.1 diagram lists PostgreSQL/Redis/Queue/Celery. Fix: label the demo explicitly as **single-process demo only**, use POST for streaming prompt body, and note that a DB + durable worker is required for production.

- **M10 — Retry sketch ignores listed transient errors, unbounded backoff, no idempotency (`p120-121`, §12.3).** Table on `p120` lists `429/5xx/timeouts`; code on `p121` catches only `TimeoutError`, uses `time.sleep((2**i) + random.random())` with no cap (additive jitter, not full jitter), and implements none of the mentioned circuit breaker/fallback/idempotency. Fix: catch `TimeoutError`, HTTP `429`, `5xx`; cap delay; use full jitter `random.uniform(0, min(cap, base * 2**i))`; honor `Retry-After`; require idempotency keys for side-effecting calls.

- **M11 — Redis rate-limit sketch has TTL race (`p118`, §11.3).** `n = redis.incr(key); if n == 1: redis.expire(key, window)` can leave a key with no expiry if the process dies between `INCR` and `EXPIRE`, permanently locking out the user; it is not atomic despite the inline comment. Fix: Lua script (`INCR` + `EXPIRE` atomically) or `SET key 1 NX EX window`.

- **M12 — Gemini CLI timeliness caveat missing where treated as current (`p24`, `p39`, `p98-101`, `p111-115`).** Verified `https://geminicli.com/docs/` banner: `Unpaid tier and Google One users: Gemini CLI was replaced by Antigravity CLI on June 18th, 2026. To learn more, visit Antigravity.` and `Gemini CLI has not been optimized for Gemini 4 Neon. To use Gemini 4 Neon, please use Antigravity.` Chapter 10 and Part 8A discuss Gemini CLI as an active reference without this caveat. Fix: add a dated note at first Gemini CLI mention and in Part 10, and point readers to `https://antigravity.google/docs/cli/gcli-migration/` for current tooling. Also soften vague `p39` Codex claim `context growth managed by harness/thread design [V]` with a concrete citation or phrasing.

- **M13 — Claude Code "code intelligence" built-in tool nuance (`p103`, §8.3).** `Built-in tool categories: file operations, search, execution, web, code intelligence.` Official docs treat code intelligence as plugin-provided, not a core built-in category. Fix: `file operations, search, execution, web; code intelligence via plugins/MCP`.

- **M14 — Part 8A duplicates Parts 8/10 (`p98-101` vs `p102-107`, `p111-115`).** `Early Reference` repeats the same product architecture claims with near-identical evidence labels, creating competing summaries for a reader. Fix: consolidate into a single comparison table or explicitly mark Part 8A as "historical early draft — superseded by Parts 8 and 10".

- **M15 — Generated runtime scratch files shipped as source (`p157-158`, `p170`; `p143` claim).** `code/part-05/_work_calc/calc.py` and `test_calc.py` are created by running `agent_from_scratch.py` and were picked up by the generator glob and validation list. `p143` says `Generated/fixture files are labeled`, but these are runtime artifacts, not fixtures. Fix: exclude `_work_calc/` from the generator's file collection and clean it before build; if kept, label as "runtime scratch output" rather than "Fixture".

- **M16 — Path traversal and ignored `target` in Part 5 demo tools (`p154`, `code/part-05/agent_from_scratch.py`).** `_run_tests(workdir, target)` ignores `target` and hardcodes `import calc`; `read_file`/`write_file` use `os.path.join(workdir, path)` with no workspace-root check, allowing `../` escape — contradicting the path-traversal defense taught on `p120`. Fix: honor `target` (or remove the unused parameter), resolve and enforce `os.path.commonpath([root, resolved]) == root`, and mark as demo-only in §5.1 line-by-line notes.

- **M17 — Unsafe `exec()` in LangGraph demo not flagged in chapter text (`p87-91`, `code/part-06/langgraph_agent.py`).** `tester()` calls `exec(state["code"], ns, ns)` with only an inline `# demo only; sandbox in production` comment; §6.2 line-by-line does not flag it, nor that `MemorySaver()` is in-process memory only. Fix: add explicit chapter caveats ("demo uses `exec()` on generated code — sandbox/subprocess in production; `MemorySaver()` is transient — use Postgres/Redis checkpointer in production").

- **M18 — Secondary sources labeled `[O]` without noting they are third-party analyses (`p98-101`, `p102-107`).** `https://dpsm.github.io/agent-harness-anatomy/opencode/` and `https://valery.tech/ai-engineering/agents/harnesses/opencode-agent-assembly/` are real, detailed, version-pinned analyses (e.g. OpenCode v1.18.34 / tag `v1.18.34`, dual-runtime, `build`/`plan` agents, no OS sandbox), not primary source code. Fix: label `[O/secondary]` or add "derived from pinned-commit open-source analysis".

---

## LOW

- **L1 — Prerequisites introduced out of order (`p21`, §1.4).** `transformer-based`, `attention + MLP`, and `Output logits over vocabulary` appear before Part 2 defines them (`p28-37`). Add a forward-reference note or a short "terms defined in Part 2" box.
- **L2 — Capability ladder can read as a maturity ladder (`p25`, §1.9).** `Chatbot --> LLM App --> Tool-Using Agent --> Multi-Agent / Orchestrated System` implies linear progression; caption as a "capability spectrum — not every product needs to advance rightward" (consistent with `Start with the simplest form that works` on `p25`).
- **L3 — Validation report wording (`p2`, `p170`).** `No requested source files were missing during generation` should explicitly say "inclusion check only; does not verify build, lint, tests, or deployment".
- **L4 — Boilerplate appendix metadata for non-Python files (`p143-169`).** The same `Functions / Includes a runnable main demo/test entrypoint / Expected behavior: run the script with python <file>` block is applied to fixtures, `Dockerfile`, `docker-compose.yml`, `github-actions-ci.yml`, and `.env.example`; tailor metadata by file type.
- **L5 — Part 5 state diagram vs `agent_loop()` (`p81`, §5.7 vs `p154`).** Diagram shows `ACT --> FAILED: fatal error` and `SELECT_TOOL --> FAILED: max steps`, while code sets `FAILED` on max steps from any state and on tool errors via `state.retries[key] >= 2`. Align diagram transitions with code.
- **L6 — Interview-prep depth (`p139-141`, Part 17).** Conceptual Q&As and exercise prompts are accurate but lack worked answers: no sample scored RAG eval table, no system-design worked rubric, no agent-failure/trace walkthrough, no solutions to the coding exercises. Add 2-3 worked examples for interview readiness.

---

## Verified Strengths / Resolved Suspicions

- **No fabricated URLs found.** All previously suspicious references fetched successfully: `https://developers.openai.com/blog/codex-as-a-platform.md` (`# Codex as a platform: build on the open agent harness`), `https://antigravity.google/docs/learn/how-agents-work/`, `https://code.claude.com/docs/en/how-claude-code-works` (`gather context`, `take action`, `verify results`), `https://geminicli.com/docs/`, `https://google-gemini.github.io/gemini-cli/docs/architecture.html`, `https://github.com/openai/codex/blob/rust-v0.36.0/codex-rs/core/prompt.md`, `https://antigravity.google/docs/cli/gcli-migration/`, `https://dpsm.github.io/agent-harness-anatomy/opencode/`, `https://valery.tech/ai-engineering/agents/harnesses/opencode-agent-assembly/`.
- **Part 2 math is sound:** sigmoid demo (`z=0.3`, `y≈0.5744`), dense forward (`[0.5, -1.9, 3.0]`), `backprop_tiny` (valid local family `w≈2.1`, `b≈0.7` for `x=3`, `y=7`, `lr=0.01`, with multiple valid solutions noted), char tokenizer, sinusoidal positional encoding formula (equivalent to Vaswani), self-attention math.
- **Part 3 role hierarchy caveat and hidden-CoT warning (`p42`, `p45`) are accurate and well-framed.**
- **Part 14 evidence boundary is well maintained:** `Common in AI engineering` is not conflated with `used inside product X`; `[V]/[O]/[D]/[I]` labels are used consistently.
- **Part 5 demo trace matches actual output:** `STEP 1 PLAN`, `STEP 2 tool_call list_files -> ['calc.py','test_calc.py']`, `STEP 3 read_file`, `STEP 4 run_tests -> returncode=1 AssertionError got -1`, `STEP 5 write_file`, `STEP 6 run_tests -> returncode=0 PASS`, `STEP 7 final -> Fixed calc.py (a-b -> a+b). Tests pass.`, `STATE= DONE steps= 7`.
- **Part 12 policy/eval demos passed:** `read_file ../secrets.txt => denied`, `run_shell rm -rf / => denied`, `write_file app.py => allowed but needs approval`.
- **PDF integrity is clean:** 170 pages, valid `%PDF-1.4`/`%%EOF`, `included_files_count: 54`, `missing_files: []`, `21` markdown chapters + `33` code/config files, `954/954` code lines, replacement chars `0`, stray ZapfDingbats `0`, TOC + outline bookmarks present.

---

## Regeneration Checklist (do not execute until approved)

1. Apply M1 Mermaid syntax fixes to the 4 source `.mmd` files and re-render with `C:\Users\karti\AppData\Roaming\npm\mmdc.cmd -s 2`; confirm `76/76` PNGs.
2. Apply H1 (embedding honesty + threshold/citations), H2 (MCP-style simulation labels + optional official-SDK example), H3 (runnable Part 13 files or explicit template caveat).
3. Apply M2-M18 and L1-L6 as scoped edits to the chapter `.md` and affected `code/**` files.
4. Exclude `code/part-05/_work_calc/` from the generator glob; delete runtime scratch before regenerating.
5. Regenerate with `python -u "C:\Users\karti\OneDrive\Documents\Desktop\handbook\build\generate_ai_engineering_pdf.py"`, then re-check `build\validation_report.md` and `build\content_inclusion_report.json`.
