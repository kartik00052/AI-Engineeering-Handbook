# Part 12 — Security, Reliability, and Evaluation

> Evidence labels: **[V] Verified**, **[O] Open-source**, **[D] Documented**, **[I] Inference**.  
> Demos: `code/part-12/tool_policy.py`, `code/part-12/eval_agent.py`.

## 12.1 Threat model for LLM/agent systems

```mermaid
flowchart LR
    U[User Input] --> APP[Agent App]
    DOC[Docs/Web/Repo/MCP Data] --> APP
    APP --> LLM[LLM]
    LLM --> TOOL[Tool Calls]
    TOOL --> FS[Files/Shell/Git/DB/APIs]
    FS --> DATA[(Secrets/Code/Data)]
    APP --> OUT[Output]
    style DOC fill:#fff3cd
    style TOOL fill:#f8d7da
    style DATA fill:#f8d7da
```

Untrusted inputs can enter through user text, retrieved docs, web pages, code comments, MCP results, or tool output.

## 12.2 Security controls

| Risk | What it is | Defense |
|---|---|---|
| Prompt injection | Untrusted content tries to override instructions | instruction hierarchy, content isolation, tool allowlists, policy checks, human approval |
| Jailbreaks | User tries to bypass safety rules | system/developer policies, refusal behavior, moderation, output/tool filters |
| Tool abuse | Model/tool call used in harmful way | least privilege, schema validation, arg allowlists, rate limits |
| Excessive permissions | Tool can do too much | scoped credentials, read-only defaults, per-tool RBAC |
| Secrets management | Keys/tokens leak to model/logs | env/secret manager, redact logs, never put secrets in prompt |
| Sandboxing | Isolate code execution | containers/VMs/OS sandbox; restrict fs/network |
| Path traversal | `../` escapes workspace | resolve paths, enforce workspace root (`tool_policy.py`) |
| Command injection | untrusted input becomes shell command | avoid shell=true, arg arrays, allowlist commands, quote/validate |
| Data leakage | sensitive data in output/logs/context | redaction, tenant isolation, access controls |
| AuthN/AuthZ | who are you / what can you do | OAuth2/JWT/API keys, RBAC, per-tenant checks |
| Human approval | gate risky actions | approve writes/shell/network/destructive ops |

### Policy gate example (passed demo)
```text
read_file ../secrets.txt => denied (path outside workspace)
run_shell rm -rf /      => denied (command pattern)
write_file app.py       => allowed but needs approval
```

## 12.3 Reliability patterns

| Pattern | Purpose | Implementation |
|---|---|---|
| Retry strategies | transient failures (429/5xx/timeouts) | exponential backoff + jitter; max attempts |
| Timeout handling | avoid hangs | timeout per LLM/tool/DB call; total budget |
| Circuit breakers | stop hammering failing dependency | open/half-open/close states |
| Idempotency | safe retries for side effects | idempotency key for jobs/payments/tool actions |
| Rate limiting | protect service/cost | per user/org/IP/model/tool |
| Model fallbacks | resilience/cost control | primary -> cheaper/smaller/local fallback |

```python
# retry sketch: bounded exponential backoff with full jitter for transient failures
import time, random

class TransientError(Exception):
    pass  # e.g. HTTP 429 / 5xx / timeout mapped by your client

def retry(fn, attempts=3, base=0.5, cap=8.0):
    for i in range(attempts):
        try:
            return fn()
        except (TimeoutError, TransientError):
            if i == attempts - 1:
                raise
            delay = random.uniform(0, min(cap, base * (2 ** i)))
            time.sleep(delay)
```

Notes: honor `Retry-After` on HTTP 429 when present; only retry **idempotent** calls (or supply an idempotency key); add a circuit breaker and fallback after repeated failures.

## 12.4 LLM/Agent evaluation

### What to measure
- **LLM eval**: correctness, groundedness, format validity, safety/refusal.
- **Agent eval**: task completion, tool-call validity, steps, recovery, cost, latency.
- **RAG eval**: retrieval precision/recall/MRR/nDCG, answer groundedness.

| Metric | Meaning |
|---|---|
| Tool-call success rate | valid tool calls / total tool calls |
| Task completion rate | tasks solved / total tasks |
| Retrieval precision@k | relevant retrieved / k |
| Retrieval recall@k | relevant retrieved / total relevant |
| Hallucination rate | unsupported claims / evaluated claims |
| Regression pass rate | unchanged or improved on fixed eval set |

### Evaluate coding agent on real repo tasks (best practice)
```mermaid
flowchart TD
    T[Task: issue/bug/failing test] --> S[Sandboxed repo checkout]
    S --> A[Run agent]
    A --> P[Patch/diff]
    P --> V[Run tests/lint/build/security checks]
    V --> R[Score: pass/fail, steps, cost, time]
    R --> L[Store trace + artifacts]
```

Use real tasks: "fix failing test", "implement small feature", "answer codebase question with file citations". Score by objective checks (tests pass, lint clean, no forbidden files changed), not only model self-report.

## 12.5 Observability

### What to capture
- Logs: structured JSON events (request_id, session_id, tool, decision, error).
- Traces: spans for request -> context build -> model -> tool -> model.
- Metrics: latency p50/p95, token counts, cost, error rate, tool success, task success.

### Tools
- **OpenTelemetry**: standard tracing/metrics/logs instrumentation [V/D].
- **Langfuse**: LLM app tracing/evals/prompt/version observability [D].
- **Prometheus**: metrics scraping/alerting [V/D].

```python
# OpenTelemetry sketch (pip install opentelemetry-sdk)
from opentelemetry import trace
tracer = trace.get_tracer("agent")
with tracer.start_as_current_span("tool.run_tests") as span:
    span.set_attribute("tool.name", "run_tests")
    # run tool...
```

```python
# Prometheus sketch (pip install prometheus-client)
from prometheus_client import Counter, Histogram
tool_errors = Counter("agent_tool_errors_total", "Tool errors", ["tool"])
latency = Histogram("agent_model_latency_seconds", "Model latency")
```

## 12.6 Production checklist
- Deny by default for tools/paths/commands.
- Sandbox shell and network egress.
- Validate every tool arg and model output.
- Log traces with redaction.
- Maintain golden eval set + regression tests before prompt/model changes.
- Add kill switches and budget caps (tokens/time/cost).

## References
- Claude Code permissions/hooks: https://code.claude.com/docs/en/how-claude-code-works , https://code.claude.com/docs/en/features-overview [V]
- Codex sandbox/approvals: https://github.com/openai/codex/blob/rust-v0.36.0/codex-rs/core/prompt.md [O/V]
- OpenTelemetry: https://opentelemetry.io/docs/ [V/D]
- Prometheus: https://prometheus.io/docs/introduction/overview/ [V/D]
- Langfuse: https://langfuse.com/docs [D]
