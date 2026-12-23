# Part 16 — Advanced AI Engineering Concepts

> Evidence labels: **[V] Verified**, **[O] Open-source**, **[D] Documented**, **[I] Inference**.

## 16.1 How to prioritize

| Concept | Priority for AI Engineer | Why |
|---|---|---|
| Model routing / cost-aware orchestration | Essential | direct latency/cost/quality impact |
| Evaluation + self-verification | Essential | reliability in production |
| Fine-tuning / LoRA / distillation basics | Important | when prompting/RAG not enough |
| Quantization / batching / KV cache | Important | serving performance |
| MoE / speculative decoding / distributed inference | Specialized | infra/model-serving depth |
| Graph RAG / browser-use / computer-use / multi-modal agents | Specialized-to-growing | use-case dependent |

## 16.2 Concepts (what / why / where / tradeoff)

### Mixture of Experts (MoE)
- **What:** Model has many “expert” sub-networks; a router activates a few per token.
- **Why:** Scale capacity without paying full compute for every token.
- **Tradeoff:** routing complexity, load balancing, serving complexity.
- **Use:** understand modern model behavior/cost; mostly model-provider/research concern.

### Model routing
- **What:** Choose model per request/step (small/fast vs large/strong).
- **Why:** optimize cost-latency-quality.
- **Where:** assistant routers, coding-agent planner vs executor.
```python
def route(task):
    if task["needs_tools"] and task["hard"]:
        return "large-model"
    if task["simple"]:
        return "small-model"
    return "mid-model"
```

### Small Language Models (SLMs)
- **What:** smaller, cheaper/faster models.
- **Why:** local/private/low-latency tasks; good for classification/routing/simple edits.
- **Tradeoff:** weaker reasoning/coding on hard tasks.

### Fine-tuning / LoRA / QLoRA
- **Fine-tuning:** update model weights on task/domain data.
- **LoRA:** train small adapter matrices, keep base weights frozen (cheap).
- **QLoRA:** LoRA on quantized base model (lower memory).
- **Use when:** consistent style/format/domain behavior needed beyond prompting/RAG.
- **Don’t use when:** missing knowledge can be solved by retrieval; no eval data.

### Model distillation
- **What:** train smaller “student” from larger “teacher” outputs.
- **Why:** cheaper/faster deployment.
- **Tradeoff:** may lose edge-case quality.

### Speculative decoding
- **What:** small draft model proposes tokens; large model verifies in batches.
- **Why:** lower latency while preserving large-model output distribution (implementation-dependent).
- **Where:** high-throughput serving.

### Continuous batching
- **What:** scheduler adds/removes requests from GPU batch dynamically.
- **Why:** better GPU utilization than static batching.
- **Where:** vLLM/TGI-class serving.

### Distributed inference
- **What:** split model/inference across multiple GPUs/nodes (tensor/pipeline/expert parallelism).
- **Why:** model too big or traffic too high for one GPU.
- **Tradeoff:** networking/ops complexity.

### Agentic RAG
- **What:** agent decides when/how to retrieve iteratively.
- **Why:** multi-step questions and code debugging.
- **Use:** coding agents, research assistants.

### Graph RAG
- **What:** retrieval over entity/relation graph + text chunks.
- **Why:** multi-hop relational questions (“what depends on service X?”).
- **Tradeoff:** graph construction/maintenance cost.

### Long-term memory
- **What:** persisted facts/preferences/episodic summaries across sessions.
- **Why:** continuity/personalization.
- **Risk:** privacy/leakage/stale memory; needs user controls.

### Multi-modal agents
- **What:** agents that use text+image+audio/video inputs and tools.
- **Why:** screenshots, diagrams, UI bugs, voice workflows.
- **Tradeoff:** higher cost/latency and eval complexity.

### Browser-use / computer-use agents
- **What:** agents operate browser/desktop UI via tools.
- **Why:** tasks with no API.
- **Risk:** high privilege and prompt-injection surface; requires strong sandbox/approval.

### Parallel agents / hierarchical planning
- **Parallel:** independent subtasks concurrently (faster).
- **Hierarchical:** planner decomposes; workers execute; verifier checks.
- **Tradeoff:** coordination and merge conflicts.

### Self-reflection and verification
- **What:** agent critiques/checks its own output against evidence/tools/tests.
- **Why:** catch mistakes before final answer.
- **Practical:** prefer external verification (tests/lint/schema) over “LLM said looks good”.

### Agent evaluation
- **What:** measure task success, tool correctness, recovery, safety, cost.
- **Why:** agents fail in systems ways, not just text quality.

### Model optimization
- **Quantization, KV cache, batching, distillation, prompt/context reduction, caching**.
- **Rule:** optimize after measuring bottleneck.

### Cost-aware orchestration
- **What:** policy for model/tool/context choices by budget.
- **Why:** production viability.
```python
def budget_policy(task, budget_cents):
    if budget_cents < 1: return {"model":"small","max_steps":3,"rag_k":3}
    if task["critical"]: return {"model":"large","max_steps":12,"rag_k":8}
    return {"model":"mid","max_steps":8,"rag_k":5}
```

## 16.3 Advanced-but-practical architecture

```mermaid
flowchart TD
    U[Task] --> R[Router]
    R --> S[Small model: classify/plan]
    R --> L[Large model: hard reasoning]
    S --> A[Agent Orchestrator]
    L --> A
    A --> T[Tools/MCP/Browser]
    A --> RG[Hybrid/Agentic/Graph RAG]
    A --> V[Verifier: tests/schema/policy]
    V -->|fail| A
    V -->|pass| O[Output]
    A --> OBS[Evals/Tracing/Cost]
```

## 16.4 What to learn now vs later

**Now (AI Engineer):** routing, RAG, tool use, evals, observability, security, caching, basic fine-tuning/LoRA.  
**Later (specialized):** distributed inference kernels, custom MoE training, large-scale RLHF pipelines.

## References
- vLLM (serving/batching): https://docs.vllm.ai/ [D/O]
- PyTorch: https://pytorch.org/docs/stable/index.html [V/D]
- Hugging Face Transformers: https://huggingface.co/docs/transformers/index [V/D]
- LangGraph: https://langchain-ai.github.io/langgraph/ [V/D]
- OpenTelemetry/Prometheus: https://opentelemetry.io/docs/ , https://prometheus.io/docs/ [V/D]
