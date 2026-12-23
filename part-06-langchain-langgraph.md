# Part 6 — LangChain, LangGraph, and Agent Orchestration

> Evidence labels: **[V] Verified**, **[O] Open-source**, **[D] Documented**, **[I] Inference**.  
> Runnable demo: `code/part-06/langgraph_agent.py` (local LangGraph state machine + checkpointer).

## 6.1 LangChain (practical view)

### What it is
LangChain is a Python/JS framework for building LLM apps with abstractions for models, prompts, tools, retrievers, and runnable pipelines.

### Why / problem solved
Reduces boilerplate for common LLM-app patterns (prompt -> model -> parse, tool calling, RAG chains).

### Core pieces
- **Models/chat models**: provider wrappers.
- **Messages**: System/Human/AI/Tool messages.
- **Prompt templates**: reusable message/string prompts.
- **Output parsers / structured output**: parse model text into objects.
- **Tools**: callable functions with schemas.
- **Retrievers**: `query -> docs` interface.
- **Runnables**: composable units (`invoke/stream/batch`) with LCEL-style piping.

### Simple diagram
```mermaid
flowchart LR
    P[Prompt Template] --> M[Model]
    M --> O[Output Parser]
    R[Retriever] --> P
    T[Tools] --> M
```

### Small example (conceptual/runnable shape)
```python
# pip install langchain-core
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
prompt = ChatPromptTemplate.from_messages([("system","Be concise"),("human","{q}")])
# chain = prompt | model | StrOutputParser()  # model = ChatOllama/OpenAI/etc.
```

### Common mistakes
- Using abstractions before understanding raw API/agent loop.
- Hidden prompt/tool behavior makes debugging hard.

### Production considerations
- Log prompts/tool calls/latency.
- Pin versions; evaluate chains.

### Product fit
- LangChain is an engineering framework [V]. It is **not** evidence that Claude Code/Codex/Gemini/ChatGPT use LangChain internally [I/Unknown].

---

## 6.2 LangGraph (core orchestration)

### 1) What is it?
LangGraph is a stateful graph framework for building workflows/agents as nodes + edges over typed state.

### 2) Why introduced?
Agent behavior needs loops, branching, persistence, retries, human approval, and multi-agent coordination—hard to manage as ad-hoc chains.

### 3) Problem solved
Explicit control flow for LLM systems.

### 4) Simple English
Draw your agent as a flowchart that can remember state.

### 5) Analogy
A board game: state = board; nodes = turns; edges = allowed moves.

### 6) Internal working
1. Define `State` schema.
2. Add nodes (functions) that read/update state.
3. Add edges (`START -> node`, `node -> node`, conditional edges).
4. Compile graph (optionally with checkpointer).
5. Invoke/stream with input + config (`thread_id`).
6. Graph executes nodes, merges state updates, persists checkpoints.

### 7) Diagram
```mermaid
stateDiagram-v2
    [*] --> planner
    planner --> coder
    coder --> tester
    tester --> coder: tests failed
    tester --> [*]: tests passed / max attempts
```

### 8) Real-world example
Bug-fix workflow: plan -> edit code -> run tests -> retry or finish.

### 9) Python implementation
See `code/part-06/langgraph_agent.py` (ran successfully).

### 10) Line-by-line (key parts)
- `State` TypedDict defines shared state.
- `planner/coder/tester` return partial state updates.
- `route_after_test` chooses edge (`coder` or `end`).
- `StateGraph(State)` builds graph; `add_conditional_edges` adds branch.
- `compile(checkpointer=MemorySaver())` enables persisted thread state **in-process only**; use a DB/Redis checkpointer in production.
- **Demo-only caveat:** `tester()` calls `exec(state["code"], ns, ns)` on generated code; run generated code in a sandboxed subprocess/container in production.
- `app.invoke(..., config={"configurable":{"thread_id":"demo-1"}})` runs.

### 11) Input/output (actual)
```text
passed= True
attempts= 2
test_output= PASS
```

### 12) Common mistakes
- Mutating state unpredictably without schema.
- No stop condition (infinite loop).
- Putting side effects in nodes without idempotency.

### 13) Production considerations
- Checkpointer DB (Postgres/Redis-backed in production deployments).
- Node timeouts/retries.
- Human interrupt before risky tools.
- Trace every node/state transition.

### 14) Product fit
- LangGraph is useful for building orchestrators [V framework].
- Claude Code/Codex/OpenCode/Gemini CLI have agent loops/orchestrators; they do not necessarily use LangGraph internally (OpenCode uses Effect/TS runtime; Codex uses Rust harness) [O/V/Unknown].

### 15) Interview questions
- Why use LangGraph over a while-loop agent?
- How do conditional edges work?

---

## 6.3 Key LangGraph concepts

| Concept | What it is | Why | Small example |
|---|---|---|---|
| StateGraph | Graph builder over state schema | typed orchestration | `StateGraph(State)` |
| Node | function that updates state | unit of work | `def coder(state): ...` |
| Edge | fixed transition | deterministic flow | `add_edge("planner","coder")` |
| Conditional edge | routing function selects next node | branching/loops | `add_conditional_edges("tester", route, {...})` |
| START/END | special graph terminals | clear entry/exit | `add_edge(START,"planner")` |
| Reducers | merge rules for state keys (e.g., append messages) | parallel/loop updates | `Annotated[list, add_messages]` |
| Checkpointing | persist state per thread/step | resume/replay/HITL | `MemorySaver()` |
| Interrupts | pause graph for human input/approval | safety/control | interrupt before tool node |
| Subgraphs | graph used as node | modularity | planner subgraph inside main graph |
| Send/parallel branches | fan-out tasks | speed | map over files/chunks |
| Streaming | emit tokens/events/state updates | UX/debugging | `app.stream(...)` |

### Parallel/subgraph conceptual diagram
```mermaid
flowchart TD
    S[START] --> SUP[Supervisor]
    SUP -->|Send| A[Agent: tests]
    SUP -->|Send| B[Agent: lint]
    SUP -->|Send| C[Agent: docs]
    A --> J[Join]
    B --> J
    C --> J
    J --> SUP
```

## 6.4 LangGraph vs LangChain

| LangChain | LangGraph |
|---|---|
| Component/tooling abstractions; chains | Stateful graph runtime/orchestration |
| Good for linear/simple flows | Good for loops, branching, multi-agent, HITL |
| Can hide control flow | Makes control flow explicit |
| Use for prompts/tools/retrievers | Use for agent/workflow state machine |

## 6.5 Practical guidance
- Start with raw Python agent loop (Part 5).
- Move to LangGraph when you need: branching, persistence, interrupts, parallelism, multi-agent.
- Keep node functions small and testable.
- Store raw tool outputs outside prompt when large; pass references/summaries.

## References
- LangGraph docs: https://langchain-ai.github.io/langgraph/ [V/D]
- LangChain docs: https://python.langchain.com/docs/ [V/D]
- Claude Code subagents/hooks/loop (comparison): https://code.claude.com/docs/en/how-claude-code-works [V]
- OpenAI Codex loop: https://openai.com/index/unrolling-the-codex-agent-loop/ [V]
