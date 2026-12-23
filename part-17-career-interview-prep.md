# Part 17 — Career and Interview Preparation

> Focus: AI Engineer / GenAI / LLM / Agentic AI / Python AI Backend internships & entry roles.

## 17.1 Core interview areas

| Area | What interviewers test | What to practice |
|---|---|---|
| LLM fundamentals | tokens, context, hallucinations, prompting | explain clearly + tradeoffs |
| RAG | chunking, retrieval, eval, grounding | build small RAG + metrics |
| Agents | tool loop, state, safety, failure recovery | build from-scratch agent |
| Backend | FastAPI, DB, async, queues, auth | API + background jobs |
| System design | scalable/reliable AI systems | architecture + bottlenecks |
| Debugging | why agent failed | logs/traces/repro |

## 17.2 Conceptual questions (with short reasoning)

1. **LLM vs agent?** LLM generates; agent uses LLM in a loop with tools/state/stop conditions.
2. **Why RAG?** Grounds answers in external data and reduces hallucination/staleness.
3. **Why tool schemas?** Prevent malformed calls and enable validation/policy.
4. **Prompt vs context engineering?** Prompt is instruction text; context engineering is selecting/budgeting all model-visible info.
5. **How stop infinite agent loops?** max steps, repeated-action detection, time/token budgets, verification gates.
6. **MCP vs function calling?** Function calling is model output format; MCP is protocol for discovering/calling external tool servers.
7. **Why sandbox coding agents?** Tool-generated commands/code can be destructive or prompt-injected.
8. **How evaluate RAG?** Retrieval metrics (P@k/recall/MRR) plus grounded answer quality.
9. **When fine-tune vs RAG?** RAG for fresh/knowledge; fine-tune for behavior/style/format/domain patterns.
10. **Hosted API vs self-host?** Hosted = speed/frontier models; self-host = control/privacy/cost predictability tradeoffs.

## 17.3 Technical coding exercises

### Python
- Implement token-budget context builder.
- Implement retry with exponential backoff + jitter.
- Parse/validate JSON tool calls with Pydantic.

### FastAPI
- Build `/chat` and `/chat/stream` (SSE).
- Add API-key auth and per-user rate limit.
- Create `/jobs` async endpoint for long-running agent tasks.

### RAG
- Build chunker + BM25 + vector search + RRF.
- Add citations and "I don't know" when evidence missing.
- Evaluate with P@k/Recall@k on 20 queries.

### Agent
- Build tool-using loop with max steps and tool schema validation.
- Add approval gate for write/shell tools.
- Add logs and replay a failed run.

## 17.4 LangGraph / MCP / debugging / eval questions

**LangGraph:** StateGraph vs chain? conditional edges? checkpointing? interrupt/HITL?  
**MCP:** host/client/server roles? tools/list + tools/call flow? stdio vs HTTP? how secure MCP server?  
**Debugging:** agent loops forever (check stop conditions/repeated actions); wrong patch (inspect retrieved context/tool outputs); tool args invalid (schema validation/repair); high latency (trace spans, prompt size, model choice).  
**Eval:** create golden tasks from real bugs; score pass/fail by tests; track cost/latency/steps.

## 17.5 System design prompts

1. Design a coding agent for internal repos (permissions, sandbox, audit).
2. Design a ChatGPT-like assistant with file upload + RAG + streaming.
3. Design multi-tenant agent platform (isolation, rate limits, cost tracking).
4. Design eval pipeline for prompt/model upgrades.

### Answer structure
- Requirements / constraints
- High-level architecture
- Data model
- Tooling/safety
- Scaling/bottlenecks
- Observability/evals
- Tradeoffs

## 17.6 Project explanation templates (interview)

### 30-second
“I built an AI coding agent that takes a bug report, retrieves relevant code, uses tool calls to read/edit/run tests in a loop, and returns a verified patch. I added schema validation, permission checks, and traces for debugging.”

### 2-minute (STAR)
- **Situation:** debugging tasks were slow/manual.
- **Task:** build safe agent that can fix simple repo issues.
- **Action:** implemented agent loop, tool registry, RAG/code search, FastAPI backend, SSE streaming, policy gates, evals.
- **Result:** measurable task pass rate / reduced manual steps / reproducible traces.

### Architecture-defense template
- “I chose X over Y because…” (cost, latency, safety, complexity)
- “The main risk is…” (prompt injection, bad tool call, hallucination)
- “I mitigated it with…” (sandbox, validation, evals, approvals)
- “I would scale it by…” (queue/workers, caching, model routing)

## 17.7 Practical 4-week prep plan

| Week | Focus | Output |
|---|---|---|
| 1 | LLM + prompt/context + tool calling | mini tool-calling app |
| 2 | RAG + eval | RAG app with metrics |
| 3 | Agent loop + LangGraph + MCP | coding-agent prototype |
| 4 | FastAPI + Redis/Postgres + Docker + evals | deployable backend demo |

## 17.8 Common interview mistakes
- Claiming product internals without evidence.
- Building agent before understanding simple RAG/tool-call baseline.
- No safety/verification story.
- No metrics (task success, latency, cost).
- Can’t explain tradeoffs.

## 17.8B Worked interview examples

### Worked RAG eval table (20 queries)
| Metric | Example result | Interpretation |
|---|---|---|
| Recall@5 | 0.85 (17/20) | 3 gold chunks missed by retrieval -> improve chunking/BM25+vector hybrid |
| Precision@5 | 0.70 | some noisy chunks -> rerank or tighten top-k |
| MRR | 0.80 | correct chunk usually ranked first |
| Grounded answer rate | 0.90 | 2/20 answers lacked citations -> enforce `"I don't know"` threshold |
| Hallucination rate | 0.05 | 1 unsupported claim -> add citation verification |

### Worked agent-failure trace walkthrough
1. Symptom: agent repeats `read_file` 8 times until max steps.
2. Inspect trace: observations show same `path` + unchanged state -> no-progress loop.
3. Root cause: missing repeated `(tool, args)` detection and no tool-result summarization.
4. Fix: add repeated-action detector, cap `max_steps`, emit state-transition logs, add verification gate before `final`.
5. Regression: replay the stored trace in a deterministic test.

### Worked system-design outline (coding agent for internal repos)
- Requirements: fix failing tests on a private repo; approval for writes/shell; audit trail.
- Architecture: API -> auth/rate limit -> orchestrator -> tool registry -> sandbox workers; Postgres (sessions/jobs/audit), Redis (queue/rate limits), object store (artifacts).
- Safety: workspace-root path check, command allowlist, least-privilege credentials, HITL approval, prompt-injection isolation.
- Scaling/bottlenecks: horizontal workers, idempotent jobs, model routing, context compaction, caching embeddings.
- Observability/evals: per-step spans, tool latency, token/cost, task pass rate on golden bug tasks.

## 17.9 Final checklist
- [ ] I can explain LLM inference end-to-end.
- [ ] I can build a tool-calling loop from scratch.
- [ ] I can design RAG and evaluate it.
- [ ] I can explain MCP and build a simple server/client.
- [ ] I can design safe agent execution (permissions/sandbox/approvals).
- [ ] I can deploy and observe an AI backend.
- [ ] I can defend architecture tradeoffs with evidence.
