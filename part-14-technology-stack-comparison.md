# Part 14 — Complete Technology Stack Comparison

> Evidence labels: **[V] Verified source**, **[O] Open-source evidence**, **[D] Documented capability**, **[I] Inference**.  
> **Rule:** “Common in AI engineering” is not the same as “used inside product X.” Product-internal stack claims are made only with evidence.

## 14.1 How to read this map

For each technology:
- **What** it is
- **Problem solved / why AI engineers use it**
- **How it connects**
- **Product evidence** (`Claude Code | Codex | ChatGPT | Gemini/Gemini CLI/Antigravity | OpenCode`)
- **Use / don’t use**
- **Small implementation**

## 14.2 Master layer map

| Layer | Technologies investigated | Common? | Product evidence (high-level) |
|---|---|---|---|
| Programming | Python, TypeScript, JavaScript | Yes | Python/TS/JS common; Codex has TS/Rust areas [O], Gemini CLI TS [O], OpenCode TS [O], Claude Code/ChatGPT/Gemini internals not fully public |
| Model integration | OpenAI APIs, Anthropic APIs, Gemini APIs, Ollama | Yes | Codex uses OpenAI Responses-style flow [V/O]; Claude Code uses Claude models [V]; Gemini CLI uses Gemini API [V]; OpenCode provider-agnostic [O/D]; ChatGPT uses OpenAI models [D] |
| Deep learning | PyTorch, Transformers | Yes (model building) | Used broadly in ML; not evidence of product runtime stack |
| Agent frameworks | LangGraph, LangChain, PydanticAI | Common | No evidence these power Claude/Codex/Gemini/ChatGPT internals; useful for building your own [I] |
| Retrieval | FAISS, Qdrant, pgvector | Common | No public evidence all products use them; implementation choices vary [Unknown/I] |
| Search | BM25, hybrid search, rerankers | Common | Coding agents clearly use lexical/file/symbol search patterns [V/O/D]; specific BM25/reranker internals mostly unknown |
| Backend | FastAPI, Pydantic | Common | Good for custom agent backends; not product-internal evidence |
| Database | PostgreSQL | Common | No product-internal evidence; OpenCode uses local DB patterns in codebase versions [O], others unknown |
| Cache | Redis | Common | No product-internal evidence |
| Queues | Celery, message brokers | Common | No product-internal evidence |
| Protocol | MCP, REST, JSON-RPC | Yes | MCP supported/documented across Claude Code/Codex/Gemini CLI/Antigravity/OpenCode ecosystems [V/O/D] |
| Frontend | React, TypeScript | Common | Gemini CLI/Antigravity/OpenCode have rich UIs; frameworks vary by product [O/D] |
| Execution | Docker, sandboxing | Yes | Codex sandbox/approvals [V/O]; Claude/Gemini/Antigravity have permission/sandbox controls [V/D]; OpenCode permissions, sandbox not assumed by default [O] |
| Observability | Langfuse, OpenTelemetry, Prometheus | Common | No product-internal evidence; standard for your own systems [I] |
| Deployment | AWS, Docker, CI/CD | Common | No product-internal evidence; general deployment choices |

---

## 14.3 Layer-by-layer comparison

### A. Programming

| Tech | What | Why AI engineers use it | Connects to | Evidence / product notes | Use when | Don’t use when | Small implementation |
|---|---|---|---|---|---|---|---|
| Python | General-purpose language | Best LLM/ML/backend ecosystem (FastAPI, Pydantic, PyTorch) | APIs, agents, workers, evals | Common; local demos in this handbook | building AI backends/agents/data pipelines | latency-critical low-level UI/runtime constraints | `def tool(name): return {"tool":name}` |
| TypeScript | Typed JS superset | Safer frontend/Node tooling, MCP servers/clients | React, CLI, MCP SDKs | Gemini CLI/OpenCode codebases are TS-heavy [O] | web UI, Node services, typed SDKs | quick ML notebook-only tasks | `type Msg={role:"user";content:string}` |
| JavaScript | Runtime language of web/Node | Ubiquitous integration | TS compiles to JS; Node tools | Common; underlying runtime | quick scripts, browser | large codebase needing types | `console.log(JSON.stringify({ok:true}))` |

### B. Model integration

| Tech | What | Why | Connects to | Evidence / product notes | Use when | Don’t use when | Small implementation |
|---|---|---|---|---|---|---|---|
| OpenAI APIs | Hosted model APIs (Responses/Chat/etc.) | Fast access to strong models/tools | app backend, Codex-style loops | Codex uses Responses API flow [V/O]; ChatGPT is OpenAI product [D] | need hosted GPT models/tooling | strict local-only/no-external-call constraint | `# POST /v1/responses with model+input+tools` |
| Anthropic APIs | Hosted Claude model APIs | Strong reasoning/coding/tool use | agent harness, tool use | Claude Code uses Claude models [V] | want Claude models/safety/tooling | local-only/offline only | `# messages API with tools and messages` |
| Gemini APIs | Google Gemini model APIs | Multimodal+long context+tool use | Gemini CLI/core, apps | Gemini CLI communicates with Gemini API [V] | want Gemini models/multimodal | local-only | `# generateContent / SDK call` |
| Ollama | Local model runtime | Run open models locally, easy dev | FastAPI agent, local coding agents | OpenCode supports local/provider setups [O/D]; others can be integrated [I] | local dev/privacy/offline-ish | need frontier hosted capability/scale | `ollama run qwen2.5-coder:7b` |

### C. Deep learning

| Tech | What | Why | Connects to | Evidence / product notes | Use when | Don’t use when | Small implementation |
|---|---|---|---|---|---|---|---|
| PyTorch | DL framework | Build/train/fine-tune models | Transformers, vLLM, training | Common model-training stack [I]; no product-internal runtime claim | training/fine-tuning/custom models | only calling hosted APIs | `import torch; torch.tensor([1.0]).sum()` |
| Transformers (Hugging Face) | Model/tokenizer library | Load/use pretrained models easily | PyTorch, local inference, fine-tuning | Common [I] | local model experiments/fine-tuning | no-ML-code app-only | `from transformers import AutoTokenizer` |

### D. Agent frameworks

| Tech | What | Why | Connects to | Evidence / product notes | Use when | Don’t use when | Small implementation |
|---|---|---|---|---|---|---|---|
| LangGraph | Stateful graph orchestration | explicit loops/branches/checkpoints/HITL | LangChain tools/models, FastAPI | Useful framework; not proven in studied products’ internals [I] | complex stateful agents/workflows | simple single-call app | see `code/part-06/langgraph_agent.py` |
| LangChain | LLM app abstractions | quick composition (prompts/tools/retrievers) | LangGraph, vector stores, models | Useful framework; not product-internal evidence [I] | prototyping RAG/tools | need full control/debug clarity | `prompt | model | parser` |
| PydanticAI | Typed Python agent framework | typed tools/deps/structured outputs | Pydantic, model providers | Emerging option [I]; no studied-product evidence | Python typed agent apps | non-Python stack | `Agent('openai:gpt-4o', output_type=MyModel)` |

### E. Retrieval

| Tech | What | Why | Connects to | Evidence / product notes | Use when | Don’t use when | Small implementation |
|---|---|---|---|---|---|---|---|
| FAISS | Vector similarity library | fast local vector search | embeddings, RAG | Common [I]; no product-internal claim | local/dev, embedded index | need managed multi-tenant DB features | see Part 4 FAISS snippet |
| Qdrant | Vector DB/service | vector search + filters + persistence | RAG services | Common [I] | production vector search service | tiny local prototype | see Part 4 Qdrant snippet |
| pgvector | Postgres extension for vectors | vectors + SQL + metadata in one DB | PostgreSQL, SQLAlchemy | Common [I] | already on Postgres; moderate scale | very large ANN-specialized needs | `CREATE EXTENSION vector;` |

### F. Search

| Tech | What | Why | Connects to | Evidence / product notes | Use when | Don’t use when | Small implementation |
|---|---|---|---|---|---|---|---|
| BM25 | Lexical ranking algorithm | exact/keyword relevance | code/docs search | Common IR; coding agents rely heavily on lexical search tools [V/O/D] | code IDs/errors/keywords | paraphrase-only semantic need | see `code/part-04/bm25_hybrid_rrf.py` |
| Hybrid search | dense + sparse retrieval | best of both | BM25 + vectors + RRF | Common [I] | codebase/docs mixed queries | tiny corpus | combine BM25 + vector lists |
| Rerankers | second-stage relevance scoring | improve top-k precision | retriever outputs | Common [I] | quality-critical RAG | strict low-latency budget | cross-encoder over top 50 |

### G. Backend

| Tech | What | Why | Connects to | Evidence / product notes | Use when | Don’t use when | Small implementation |
|---|---|---|---|---|---|---|---|
| FastAPI | API framework | typed async endpoints/streaming | Pydantic, DB, workers | Common for AI backends [I] | serving agent/chat APIs | simple CLI-only tool | see `code/part-11/fastapi_agent_api.py` |
| Pydantic | validation/modeling | schema-safe inputs/outputs/tool args | FastAPI, LangGraph state | Common [I] | any structured LLM I/O | no structured boundaries (rare) | see `code/part-03/structured_output_pydantic.py` |

### H. Database / Cache / Queue

| Tech | What | Why | Connects to | Evidence / product notes | Use when | Don’t use when | Small implementation |
|---|---|---|---|---|---|---|---|
| PostgreSQL | relational DB | durable state, transactions, JSONB | SQLAlchemy, pgvector | Common [I] | sessions/messages/jobs/audit | ephemeral local-only demo | `CREATE TABLE sessions(...);` |
| Redis | in-memory data store | cache/rate limit/locks/short-lived state | FastAPI, Celery | Common [I] | low-latency shared state | primary durable system of record | `SET rate:u1 3 EX 60` |
| Celery | distributed task queue | long background jobs | Redis/RabbitMQ broker, workers | Common [I] | indexing/evals/async agent runs | tiny synchronous app | `@app.task def index_repo(): ...` |
| Message brokers (Redis/RabbitMQ/SQS) | async message transport | decouple producer/consumer | Celery/workers | Common [I] | scalable background processing | no async workload | publish job message with id |

### I. Protocol

| Tech | What | Why | Connects to | Evidence / product notes | Use when | Don’t use when | Small implementation |
|---|---|---|---|---|---|---|---|
| MCP | tool/context protocol | standard AI-tool integration | host/client/server, JSON-RPC | Claude Code/Codex/Gemini CLI/Antigravity/OpenCode ecosystem support [V/O/D] | pluggable external tools | one internal function only | see `code/part-07/*` |
| REST | HTTP API style | simple interoperability | FastAPI, webhooks, services | universal [V] | CRUD/control planes/public APIs | strict typed bi-di local agent-tool protocol already solved by MCP | `GET /v1/jobs/{id}` |
| JSON-RPC | request/response RPC over JSON | structured method calls | MCP, LSP-style patterns | MCP uses JSON-RPC-style messages [V/D] | tool/protocol calls | simple resource CRUD better as REST | `{"method":"tools/list","id":1}` |

### J. Frontend

| Tech | What | Why | Connects to | Evidence / product notes | Use when | Don’t use when | Small implementation |
|---|---|---|---|---|---|---|---|
| React | UI library | component-driven interactive UIs | TypeScript, SSE/WS APIs | Common for agent dashboards [I] | chat UI, diff viewer, dashboards | CLI-only product | `function App(){return <div>Agent</div>}` |
| TypeScript | typed frontend language | safer UI state/props/API contracts | React, API clients | Common [I] | production UI code | throwaway script | `type Job={id:string;status:string}` |

### K. Execution

| Tech | What | Why | Connects to | Evidence / product notes | Use when | Don’t use when | Small implementation |
|---|---|---|---|---|---|---|---|
| Docker | containerized execution | reproducible runtime isolation packaging | CI/CD, deployment, sandbox jobs | Common [V/D] | deploy/services/sandbox | trivial local script | see `code/part-13/Dockerfile` |
| Sandboxing | restricted execution environment | limit damage from commands/code | shell tool, policy gate | Codex sandbox modes [V/O]; Claude/Gemini/Antigravity controls [V/D]; OpenCode permission-first [O] | running untrusted/tool-generated commands | never for agent-executed shell in prod | run tests in container with no net |

### L. Observability

| Tech | What | Why | Connects to | Evidence / product notes | Use when | Don’t use when | Small implementation |
|---|---|---|---|---|---|---|---|
| Langfuse | LLM observability/evals | trace prompts/tools/cost/quality | app/agent runtime | Common [D]; no studied-product internal claim | LLM app debugging/evals | no LLM app | trace span around model call |
| OpenTelemetry | telemetry standard | portable traces/metrics/logs | FastAPI, workers, tools | Common [V/D] | production observability | tiny throwaway demo | see Part 12 span sketch |
| Prometheus | metrics collection/alerts | monitor latency/errors/usage | OTel/exporters/Grafana | Common [V/D] | service monitoring | no long-running service | see Part 12 counter sketch |

### M. Deployment

| Tech | What | Why | Connects to | Evidence / product notes | Use when | Don’t use when | Small implementation |
|---|---|---|---|---|---|---|---|
| AWS | cloud platform | managed infra (compute/db/storage) | EC2/S3/RDS/IAM | Common [V/D]; not product-internal evidence | production hosting | local-only/internal laptop tool | deploy API on EC2, DB on RDS |
| Docker (deploy) | packaging unit | consistent deploy artifact | ECS/K8s/EC2/CI | common [V/D] | all services | none for multi-service prod | `docker build -t app .` |
| CI/CD | automated delivery pipeline | safe repeatable releases | tests/evals/build/deploy | common [V/D] | team/prod projects | one-off local experiment | see `code/part-13/github-actions-ci.yml` |

---

## 14.4 Product evidence matrix (selected)

| Capability / tech area | Claude Code | Codex | ChatGPT | Gemini CLI | Antigravity | OpenCode |
|---|---|---|---|---|---|---|
| LLM tool-use agent loop | V | V | D (product surface) | V | D | O |
| MCP | V | V/D | D/surface-dependent | V/D | D | O/D |
| Context/rules files | CLAUDE.md/AGENTS support V | AGENTS.md/instructions V/O | unknown | GEMINI.md V | GEMINI.md/AGENTS.md D | rules/agents/plugins O |
| Sandboxing / execution controls | permissions/tool controls V | sandbox+approvals V/O | unknown | policy/confirmation/sandbox V/D | hooks/policies D | permissions O; OS sandbox not assumed |
| Open source codebase | No | Yes (CLI/harness) O | No | Yes O | No | Yes O |
| Uses LangGraph/LangChain/PydanticAI internally | No evidence | No evidence | No evidence | No evidence | No evidence | No evidence |
| Uses Postgres/Redis/Celery internally | Unknown | Unknown | Unknown | Unknown | Unknown | version-specific/partly inspectable O; do not generalize |

## 14.5 Practical selection guide (for your own builds)

```mermaid
flowchart TD
    A[Need to build AI system] --> B{Scope}
    B -->|Local coding agent| C[Python/TS + Ollama + tool loop + MCP]
    B -->|Team backend| D[FastAPI + Postgres + Redis + queue + Docker]
    B -->|Knowledge assistant| E[RAG: BM25+vectors+reranker + evals]
    C --> F[Add sandbox/permissions/evals]
    D --> F
    E --> F
```

**Default beginner stack:** Python + FastAPI + Pydantic + Ollama + SQLite/Postgres + FAISS + pytest + Docker.  
**Scale-up stack:** add Redis + worker queue + Qdrant/pgvector + OTel/Prometheus/Langfuse + CI/CD.

## References
- Claude Code: https://code.claude.com/docs/en/how-claude-code-works , https://code.claude.com/docs/en/mcp
- Codex: https://openai.com/index/unrolling-the-codex-agent-loop/ , https://developers.openai.com/blog/codex-as-a-platform.md , https://github.com/openai/codex
- Gemini CLI: https://google-gemini.github.io/gemini-cli/docs/architecture.html , https://github.com/google-gemini/gemini-cli
- Antigravity: https://antigravity.google/docs/learn/how-agents-work/ , https://antigravity.google/docs/cli/gcli-migration/
- OpenCode: https://github.com/anomalyco/opencode
- MCP: https://modelcontextprotocol.io/
- FastAPI/Pydantic/SQLAlchemy/Alembic/Redis/Celery/Docker/OTel/Prometheus docs (official)
