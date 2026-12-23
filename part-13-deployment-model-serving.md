# Part 13 — Deployment and Model Serving

> Evidence labels: **[V] Verified**, **[O] Open-source**, **[D] Documented**, **[I] Inference**.
> **Template caveat:** §13.3-13.6 are illustrative deployment templates, not a standalone runnable project. They reference `requirements.txt`, `app.main:app`, `app.worker`, and `eval/run_evals.py`, which must come from your own application. Dev-only passwords and secrets are placeholders and must be replaced via a secret manager.

## 13.1 Reference deployment architecture

```mermaid
flowchart TB
    U[Users/CLI/UI] --> CDN[HTTPS/LB/API Gateway]
    CDN --> API[FastAPI Agent API]
    API --> REDIS[(Redis cache/queue)]
    API --> PG[(PostgreSQL/RDS)]
    API --> OBJ[(S3/Object Store)]
    API --> LLM[Model Serving]
    LLM --> HOSTED[Hosted LLM API]
    LLM --> SELF[Self-hosted Ollama/vLLM]
    API --> W[Workers]
    W --> REDIS
    W --> PG
    OBS[Prometheus/Langfuse/OTel] <-- metrics/traces --> API
    OBS <---> W
```

## 13.2 Core deployment technologies

| Tech | What it is | Why for AI apps | Where | Common mistakes | Production notes |
|---|---|---|---|---|---|
| Docker | Container runtime/package format | Reproducible env for API/workers | local/dev/prod | huge images, secrets in image | small base image, non-root, healthchecks |
| Dockerfile | Build recipe for image | Deterministic build | per service | no layer caching, root user | pin deps, multi-stage, `.dockerignore` |
| Docker Compose | Multi-container local orchestration | Run API+DB+Redis+model locally | dev/test | using as prod orchestrator blindly | good for local; prod use ECS/K8s/etc. |
| Env vars | Runtime config | Secrets/config per environment | all services | hardcoding secrets | secret manager, `.env` only local |
| CI/CD | Automated test/build/deploy | Safe changes to prompts/code | GitHub Actions/GitLab CI | no eval gate | lint+tests+eval+build+deploy |
| GitHub Actions | CI/CD platform | Automate checks/deploy | `.github/workflows` | leaking secrets in logs | protected environments, OIDC |
| AWS EC2 | Virtual machines | Run API/workers/GPU serving | compute | manual snowflake servers | autoscaling groups, IaC |
| AWS S3 | Object storage | uploads, artifacts, indexes, logs | file layer | public buckets | encryption, IAM, signed URLs |
| AWS RDS | Managed PostgreSQL | durable sessions/jobs/evals | DB layer | no backups/migrations plan | multi-AZ, backups, migrations |
| Model serving | Runtime for LLM inference | expose model to app | Ollama/vLLM/TGI/hosted API | no latency/cost monitoring | batching, quotas, fallbacks |

## 13.3 Dockerfile (illustrative example; requires your own `requirements.txt` and `app.main:app`)

```dockerfile
# code/part-13/Dockerfile
FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd -m appuser && chown -R appuser /app
USER appuser
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 13.4 Docker Compose (local stack)

```yaml
# code/part-13/docker-compose.yml
services:
  api:
    build: .
    env_file: .env
    ports: ["8000:8000"]
    depends_on: [postgres, redis, ollama]
  worker:
    build: .
    command: celery -A app.worker worker --loglevel=info
    env_file: .env
    depends_on: [postgres, redis]
  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: app
      POSTGRES_USER: app
      POSTGRES_PASSWORD: app   # DEV-ONLY placeholder; use a secret manager in prod
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app -d app"]
      interval: 5s
      timeout: 3s
      retries: 5
    volumes: [pgdata:/var/lib/postgresql/data]
  redis:
    image: redis:7
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 5
  ollama:
    image: ollama/ollama
    # No host port binding: reach internally at http://ollama:11434.
    # Publish 11434 only on localhost if you need direct host debugging.
    volumes: [ollama:/root/.ollama]
volumes: { pgdata: {}, ollama: {} }
```

## 13.5 Environment variables

```env
# .env (local only; use secret manager in prod)
APP_ENV=dev
DATABASE_URL=postgresql+psycopg://app:app@postgres:5432/app
REDIS_URL=redis://redis:6379/0
MODEL_PROVIDER=ollama
OLLAMA_BASE_URL=http://ollama:11434
OPENAI_API_KEY=           # optional; never commit
JWT_SECRET=change-me           # DEV-ONLY placeholder; generate a strong random secret
```

Rules: never commit `.env`; separate dev/stage/prod; rotate secrets; use healthchecks or readiness gates instead of bare `depends_on`.

## 13.6 CI/CD (GitHub Actions)

```yaml
# code/part-13/github-actions-ci.yml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: pip install -r requirements.txt
      - run: ruff check .
      - run: pytest -q
      - run: python eval/run_evals.py   # prompt/agent regression gate (provide this script in your project)
  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: docker build -t app:${{ github.sha }} .
```

Production: add deploy job with environment approvals, migrations, smoke tests, rollback.

## 13.7 AWS mapping (simple)

| Need | AWS option | Notes |
|---|---|---|
| API/workers | EC2 / ECS / EKS | start with EC2 or ECS; use autoscaling |
| Postgres | RDS PostgreSQL | managed backups/patching |
| Files/artifacts | S3 | presigned URLs, lifecycle rules |
| Secrets | Secrets Manager/SSM | IAM-scoped access |
| Queue/cache | ElastiCache Redis / SQS | choose by workload |
| Logs/metrics | CloudWatch / OTel backend | alerts on latency/error/cost |

## 13.8 Model serving: hosted API vs self-hosted

| Aspect | Hosted LLM API (OpenAI/Anthropic/Gemini etc.) | Self-hosted (Ollama/vLLM/etc.) |
|---|---|---|
| Setup | fastest | infra + model ops |
| Cost | per token/request | GPU/infra fixed + ops |
| Data control | data leaves to provider (per policy) | more control in your env |
| Latency | network + provider queue | local/network to your cluster |
| Model choice | provider catalog | open models you can run |
| Scaling | provider-managed | you manage GPUs/batching |
| Best for | fast product iteration, top proprietary models | privacy/control, local dev, predictable workloads |

### Ollama (local/simple) [D/O]
```bash
ollama pull qwen2.5-coder:7b
ollama run qwen2.5-coder:7b
# API: POST http://localhost:11434/api/chat
```

### vLLM (high-throughput serving) [D/O]
```bash
python -m vllm.entrypoints.openai.api_server --model Qwen/Qwen2.5-Coder-7B-Instruct
# OpenAI-compatible /v1/chat/completions endpoint
```

## 13.9 Performance concepts

| Concept | What | Why | Tradeoff |
|---|---|---|---|
| Quantization | lower-precision weights (8/4-bit) | fit model in less memory, faster/cheaper | possible quality loss |
| GPU inference | run model on GPU | parallel math, high throughput | cost/availability |
| Batching | process multiple requests together | better GPU utilization | added latency for some requests |
| Continuous batching | add/remove requests dynamically | avoids idle GPU between generations | more scheduler complexity |
| KV cache | reuse attention K/V for prior tokens | faster autoregressive decoding | memory usage grows with context |
| KV cache optimization | paging/quantized/shared cache | more concurrent long contexts | implementation complexity |
| Concurrency | many in-flight requests | throughput | contention/rate limits |
| Latency optimization | reduce TTFT/total time | UX | may raise cost |
| Cost optimization | reduce $/task | sustainability | may reduce quality/speed |

### Practical levers
- Cache stable prefixes/system prompts where provider supports it.
- Limit max tokens; stop early.
- Use smaller model for routing/simple steps, larger for hard steps.
- Use retrieval to shrink prompts.
- Track cost per successful task, not per request.

## 13.10 Scaling and operations

```mermaid
flowchart LR
    LB[Load Balancer] --> A1[API 1]
    LB --> A2[API 2]
    A1 --> Q[(Queue)]
    A2 --> Q
    Q --> W1[Worker 1]
    Q --> W2[Worker 2]
    A1 --> M[Model Endpoint Pool]
    A2 --> M
    M --> G1[GPU/Model Node 1]
    M --> G2[GPU/Model Node 2]
```

- Horizontal scale stateless APIs/workers.
- Autoscale on queue depth, latency, GPU utilization.
- Use canary deploys for model/prompt changes.
- Keep rollback path for model, prompt, and code.

## 13.11 Minimal go-live checklist
- [ ] HTTPS + auth + rate limits
- [ ] secrets in manager
- [ ] DB migrations + backups
- [ ] structured logs/traces/metrics
- [ ] eval gate in CI
- [ ] timeouts/budget caps
- [ ] sandbox for tool execution
- [ ] model fallback/provider outage handling

## References
- Docker: https://docs.docker.com/ [V/D]
- GitHub Actions: https://docs.github.com/actions [V/D]
- AWS EC2/S3/RDS: https://docs.aws.amazon.com/ [V/D]
- Ollama: https://ollama.com/ [D/O]
- vLLM: https://docs.vllm.ai/ [D/O]
- OpenTelemetry/Prometheus (ops): https://opentelemetry.io/docs/ , https://prometheus.io/docs/introduction/overview/ [V/D]
