# Part 11 — Production Backend Engineering for AI

> Evidence labels: **[V] Verified**, **[O] Open-source**, **[D] Documented**, **[I] Inference**.  
> Demo: `code/part-11/fastapi_agent_api.py` + `test_fastapi_agent_api.py` (passed).
> **Demo scope caveat:** the demo is a **single-process in-memory illustration**: `SESSIONS`/`JOBS` are dicts (no DB), auth is a hardcoded `x_api_key == "dev-key"` stub, `/chat/stream` is a GET with the message in the query string (real systems should use POST so prompts are not logged in URLs), and long jobs use `BackgroundTasks` + `time.sleep` rather than a durable Redis/Celery queue. §11.1 shows the production architecture (Postgres/Redis/queue/workers) that this demo intentionally simplifies.

## 11.1 Reference backend architecture

```mermaid
flowchart TB
    C[Client/UI/CLI] --> G[API Gateway / Rate Limit]
    G --> A[FastAPI App]
    A --> AUTH[Auth: OAuth2/JWT/API Key]
    A --> ORCH[Agent Orchestrator]
    ORCH --> LLM[LLM Provider / Ollama / vLLM]
    ORCH --> TOOLS[Tools/MCP]
    A --> DB[(PostgreSQL)]
    A --> CACHE[(Redis)]
    A --> Q[Queue]
    Q --> W[Celery/Workers]
    W --> DB
    W --> OBJ[(S3/File Storage)]
    A --> OBS[Logs/Traces/Metrics]
```

## 11.2 Core technologies (what/why/where/mistakes/production)

| Tech | What it is | Why AI apps need it | Where it fits | Common mistakes | Production notes |
|---|---|---|---|---|---|
| Python | Primary AI/backend language | Rich ML/LLM ecosystem | API, agents, workers | blocking CPU in async | use workers/process pools |
| FastAPI | Async Python web framework | Fast API + validation + OpenAPI | chat/tool/session endpoints | heavy work in request thread | background jobs, timeouts |
| Pydantic | Data validation/types | Validates tool args, API payloads, model outputs | request/response/schema | trusting raw LLM JSON | strict schemas, enums |
| Asyncio | Concurrency via event loop | Handle many I/O-bound LLM/tool calls | streaming, parallel tool calls | blocking calls in async | `await`, `to_thread`, limits |
| REST API | HTTP resource endpoints | Simple integration/control plane | CRUD, jobs, sessions | chat-only design for long tasks | add jobs/status endpoints |
| WebSockets | Bidirectional live channel | live agent events/approvals | interactive UI/terminal | no reconnect/auth | heartbeat, auth, backpressure |
| SSE | Server-sent event stream | Token streaming | `/chat/stream` | buffering disables stream | flush events, `text/event-stream` |
| PostgreSQL | Relational DB | Durable sessions/messages/jobs/audit | system of record | storing huge blobs in rows | indexes, JSONB carefully, object store |
| SQLAlchemy | Python ORM/SQL toolkit | DB access/models | persistence layer | N+1 queries | eager loading, explicit queries |
| Alembic | DB migrations | Schema evolution | deploy pipeline | manual prod schema edits | versioned migrations |
| Redis | In-memory store | cache, rate limits, locks, queues | hot data | using as only durable store | TTLs, persistence settings |
| Celery | Distributed task queue workers | long-running agent jobs | indexing/evals/batch runs | running long tasks in HTTP request | retries, idempotency, timeouts |
| Background workers | Separate job executors | isolate heavy work | repo indexing, RAG ingest | no status tracking | job table + events |
| Message queues | Async task transport | decouple API and workers | Redis/RabbitMQ/SQS | no DLQ/retry strategy | dead-letter, visibility timeout |
| Auth (OAuth2/JWT/API keys) | Identity and access | protect user/data/tools | API gateway/app | secrets in frontend | short-lived tokens, rotation |
| Rate limiting | Request quotas | control abuse/cost | gateway/app/Redis | global-only limits | per-user/org/model/tool limits |
| API gateway | Front door | auth, routing, quotas, TLS | before services | too much logic in gateway | central policies, observability |
| File storage | Object/file store | uploads, artifacts, indexes | S3/local disk | storing unscanned user files | size/type scan, signed URLs |
| Streaming | incremental responses | fast UX for LLM output | SSE/WS | waiting full completion | emit deltas + final event |
| DB transactions | atomic DB changes | consistency | message+job writes | partial writes | `BEGIN/COMMIT`, outbox pattern |
| Caching | reuse computed results | lower latency/cost | embeddings, retrieval, prompts | stale/wrong cache keys | TTL + versioned keys |
| Concurrent execution | parallel tasks | faster tool/retrieval calls | fan-out reads/searches | race conditions on writes | locks, serialize writes |

## 11.3 Practical FastAPI patterns

### Session + streaming + background job (demo)
See `code/part-11/fastapi_agent_api.py`.

```python
# key pattern: don't block API for long work
@app.post("/v1/jobs")
def create_job(task: str, bg: BackgroundTasks):
    job_id = str(uuid4())
    bg.add_task(long_job, job_id, task)  # production: Celery/queue worker
    return {"job_id": job_id, "status": "queued"}
```

### Async concurrency for tool calls
```python
import asyncio

async def gather_context(search_code, read_file):
    results = await asyncio.gather(
        search_code("validate_user"),
        read_file("app.py"),
    )  # parallel I/O-bound calls
    return results
```

### SQLAlchemy session model (illustrative)
```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, JSON

class Base(DeclarativeBase): pass
class Message(Base):
    __tablename__ = "messages"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    session_id: Mapped[str] = mapped_column(String, index=True)
    role: Mapped[str] = mapped_column(String)
    content: Mapped[dict] = mapped_column(JSON)
```

### Alembic workflow
```bash
alembic init migrations
alembic revision --autogenerate -m "add messages"
alembic upgrade head
```

### Redis rate-limit sketch
```python
# Illustrative only: INCR + conditional EXPIRE is not atomic; a crash between
# INCR and EXPIRE can leave a key with no TTL. Use a Lua script in production.
def allow(redis, key, limit=60, window=60):
    n = redis.incr(key)
    if n == 1: redis.expire(key, window)
    return n <= limit
```

Production atomic fixed-window alternative (single Lua round-trip):
```lua
local n = redis.call('INCR', KEYS[1])
if n == 1 then redis.call('EXPIRE', KEYS[1], tonumber(ARGV[1])) end
return n <= tonumber(ARGV[2])
```

## 11.4 Long-running agent tasks (no blocking)

```mermaid
sequenceDiagram
    participant U as User
    participant API as FastAPI
    participant Q as Queue/Redis
    participant W as Worker
    participant DB as Postgres
    U->>API: POST /jobs (start agent task)
    API->>DB: create job=queued
    API->>Q: enqueue job_id
    API-->>U: 202 + job_id
    W->>Q: consume job
    W->>DB: status=running
    W->>W: run tools/LLM/tests
    W->>DB: status=done + result
    U->>API: GET /jobs/{id} (or SSE/WS)
    API-->>U: status/result/events
```

Rules: return quickly; persist job state; stream progress; make workers idempotent.

## 11.5 Production checklist
- Timeouts on LLM/tool/DB calls.
- Request IDs + structured logs.
- Idempotency keys for job creation/tool side effects.
- Transaction boundaries around state transitions.
- Backpressure/concurrency limits (per user/model).
- Secrets from env/secret manager, never in prompts/logs.

## References
- FastAPI: https://fastapi.tiangolo.com/ [V/D]
- Pydantic: https://docs.pydantic.dev/ [V/D]
- SQLAlchemy: https://docs.sqlalchemy.org/ [V/D]
- Alembic: https://alembic.sqlalchemy.org/ [V/D]
- Redis: https://redis.io/docs/ [V/D]
- Celery: https://docs.celeryq.dev/ [V/D]
