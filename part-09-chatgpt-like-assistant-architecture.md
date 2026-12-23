# Part 9 — ChatGPT-Like Assistant Architecture (Reference, Evidence-Aware)

> Evidence labels: **[V] Verified**, **[O] Open-source**, **[D] Documented**, **[I] Inference**.  
> This chapter describes a **reference architecture** for a general-purpose AI assistant. It does **not** claim ChatGPT’s proprietary internals.

## 9.1 What a general assistant must do

A general assistant (ChatGPT/Gemini-style product) handles open-ended tasks: Q&A, writing, coding, analysis, file/image/audio understanding, tool use, and multi-turn memory.

### Reference architecture
```mermaid
flowchart TB
    U[User: web/mobile/desktop/API] --> GW[API Gateway/Auth/Rate Limit]
    GW --> S[Session & Conversation Service]
    S --> O[Orchestrator]
    O --> C[Context Builder]
    C --> RAG[Retrieval/Web/File Search]
    C --> MEM[Memory Service]
    O --> MR[Model Router]
    MR --> LLM["LLM(s): text/vision/reasoning"]
    MR --> MM[Audio/Image/Speech Models]
    O --> T[Tool Orchestrator]
    T --> MCP[MCP/Connectors/APIs]
    T --> CODE[Code/Browser/Worker Tools]
    O --> MOD[Safety/Moderation/Policy]
    S --> DB[(PostgreSQL/Object Store)]
    S --> CACHE[(Redis)]
    O --> Q[Queue/Workers]
    O --> OBS[Tracing/Evals/Metrics]
    O --> ST[Streaming SSE/WebSocket]
    ST --> U
```

## 9.2 Core components

| Component | What | Why | Production notes |
|---|---|---|---|
| Conversation manager | Creates threads/messages/turns | Multi-turn coherence | Store role, content, tool calls, metadata, timestamps |
| Message storage | Durable history | Resume/audit/eval | DB for structured messages; object store for large files |
| Model router | Picks model by task/cost/latency/capability | Not one model fits all | Route by modality, tool need, context size, policy |
| Tool orchestration | Runs tools/functions/MCP/connectors | Real actions/fresh data | Schema validation, permissions, retries, timeouts |
| Streaming | Token/event streaming | Better UX | SSE/WebSocket; stream deltas + tool status |
| Multimodal input | Text/image/audio/file inputs | Real user workflows | Normalize to model-supported formats |
| Image understanding | Vision model/tool | Screenshots/docs/charts/UI | OCR/vision model; redact sensitive regions |
| Audio pipeline | STT/TTS | Voice interface | STT before LLM, TTS after response; latency budget |
| Retrieval/web search | External knowledge | Freshness/grounding | Query rewrite, rank, cite sources |
| Memory | User/project preferences/facts | Personalization | Explicit controls; scoped; redact secrets |
| File processing | Parse/chunk/index uploads | Chat with files | Virus scan, size limits, parsing pipeline |
| Auth/sessions | Identity + tenant isolation | Security | OAuth/JWT, RBAC, per-tenant data separation |
| Safety/moderation | Input/output/tool policy | Harm/risk reduction | Classify, block/redact, tool gating, human review |
| Background tasks | Long jobs | Don’t block request | Queue workers; job status/events |
| Evals/monitoring | Quality/safety/cost/latency | Operate reliably | Offline evals + online traces + alerts |

## 9.3 Message/conversation model (simple)

```sql
-- illustrative schema
CREATE TABLE conversations(id uuid primary key, user_id uuid, title text, created_at timestamptz);
CREATE TABLE messages(
  id uuid primary key,
  conversation_id uuid references conversations(id),
  role text,              -- system/developer/user/assistant/tool
  content jsonb,          -- text/parts/tool calls
  model text,
  token_usage jsonb,
  created_at timestamptz
);
```

```python
# streaming SSE shape (FastAPI)
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import json, asyncio

app = FastAPI()
async def events():
    for token in ["Hello", " ", "world"]:
        yield f"data: {json.dumps({'type':'delta','text':token})}\n\n"
        await asyncio.sleep(0.01)
    yield f"data: {json.dumps({'type':'done'})}\n\n"

@app.get("/chat/stream")
async def stream():
    return StreamingResponse(events(), media_type="text/event-stream")
```

## 9.4 Multimodal + tool orchestration flow

```mermaid
sequenceDiagram
    participant U as User
    participant A as Assistant API
    participant O as Orchestrator
    participant M as Model Router
    participant T as Tools/RAG
    participant S as Safety
    U->>A: Text + image/audio/file
    A->>O: Normalized request
    O->>S: Input policy check
    O->>T: Retrieve/file parse/transcribe (as needed)
    O->>M: Context + tool schemas
    M-->>O: Response or tool call
    loop tool calls
        O->>T: Execute tool
        T-->>O: Result
        O->>M: Continue
    end
    O->>S: Output policy check
    O-->>A: Streamed response
```

## 9.5 General assistant vs coding agent

| Dimension | ChatGPT-like general assistant | Coding agent (Claude Code/Codex/Gemini CLI/OpenCode) |
|---|---|---|
| Primary scope | Broad: writing, Q&A, planning, coding, multimodal | Software engineering in repo/runtime |
| Main tools | Web/search/connectors/files/code interpreter style [D/I] | FS, grep, patch, shell, git, tests, LSP, MCP [V/O/D] |
| Context | Conversation, uploads, memory, connectors | Repo files, diffs, tests, AGENTS/CLAUDE/GEMINI rules, shell output |
| Safety focus | Harmful content, data leakage, tool misuse | Also destructive commands, secret leaks, supply-chain/code execution |
| Verification | Citations/checks vary | Tests/lint/build/diagnostics strongly preferred |
| UX | Chat UI, voice, files | Terminal/IDE, diffs, approvals, command output |

**Common:** LLM + context assembly + tools + state + safety + evals.  
**Different:** domain tools, risk profile, and verification loops.

## 9.6 Product-claim caution
- Publicly observable: ChatGPT is a general assistant product with evolving tool/memory/multimodal capabilities [D].
- Not public here: exact internal microservices, DBs, queues, routing logic, model stack per feature [Unknown].
- Use this chapter as an implementation blueprint [I], not a claim about OpenAI internals.

## References
- Codex/agent loop concepts (for contrast): https://openai.com/index/unrolling-the-codex-agent-loop/ [V]
- Claude Code context/tool model (for contrast): https://code.claude.com/docs/en/how-claude-code-works [V]
- MCP standard: https://modelcontextprotocol.io/ [V/D]
