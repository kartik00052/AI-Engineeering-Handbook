# Part 5 — AI Agents and Agentic Systems (From Scratch)

> Evidence labels: **[V] Verified**, **[O] Open-source**, **[D] Documented**, **[I] Inference**.  
> Runnable demo: `code/part-05/agent_from_scratch.py` (deterministic fake model + real tools/tests).

## 5.1 What is an AI Agent?

### 1) What is it?
An AI agent is a system that uses a model to decide actions, calls tools, observes results, updates state, and repeats until a goal is completed or stopped.

### 2) Why was it introduced?
LLM text alone cannot read your repo, run tests, query APIs, or change files. Agents connect reasoning to actions.

### 3) What problem does it solve?
Multi-step tasks with external feedback (debugging, data lookup, deployments, workflows).

### 4) Simple English
An agent is a model in a loop with tools.

### 5) Everyday analogy
A mechanic: listen to symptom, inspect, run test, read result, fix, test again.

### 6) Internal working (step by step)
1. Receive goal.
2. Build context/state.
3. Model chooses: answer or tool call.
4. System validates tool call.
5. Execute tool.
6. Append observation to state.
7. Repeat until done/fail/limit.

### 7) Diagram
```mermaid
flowchart TD
    G[Goal] --> S[State/Context]
    S --> M[Model decision]
    M -->|tool_call| V[Validate args/permissions]
    V --> T[Execute tool]
    T --> O[Observation]
    O --> S
    M -->|final| D[Done]
```

### 8) Real-world example
"Fix failing test": run tests -> read file -> patch -> rerun tests -> report.

### 9) Python implementation
See `code/part-05/agent_from_scratch.py`.

### 10) Line-by-line explanation (key parts)
- `AgentState` stores goal, messages, step count, retries, observations.
- `ToolRegistry` stores schemas and executes tools with arg validation; `_safe_path()` enforces the workspace root to block `../` traversal, and `_run_tests()` honors the `target` argument.
- `fake_model()` decides next action from state (stand-in for LLM).
- `agent_loop()` enforces max steps, approvals, retries, and stop conditions.

### 11) Input/output
Input: `"Fix the failing add() bug and verify tests."`  
Output: patch applied (`a-b` -> `a+b`), tests pass, final message.

### 12) Common mistakes
- No max steps.
- Executing tool calls without schema validation.
- No verification step.

### 13) Production considerations
- Timeouts, budgets, idempotency, audit logs, sandbox/permissions, evals.

### 14) Product fit
- Claude Code: explicit agentic loop (gather context, take action, verify) [V].
- Codex: agent loop orchestrates user/model/tools; repeats until assistant message [V].
- Gemini CLI: request -> core -> tool execution -> response loop [V].
- OpenCode: session/step loops with tool execution and permissions [O].
- Antigravity: inspect context -> plan -> tool call -> read result -> iterate [D].

### 15) Interview questions
- What makes a system an agent rather than a chatbot?
- What are the minimum safety controls for an agent?

---

## 5.2 Agent vs Chatbot

| Feature | Chatbot | Agent |
|---|---|---|
| Primary output | Text | Text and/or actions |
| Tools | optional | core |
| Loop | single/few turns | iterative goal loop |
| State | messages | messages + task/tool state |
| Verification | rare | expected |
| Risk | bad answer | bad answer + bad action |

---

## 5.3 Agent Loop (ReAct-style: Observe, Think, Act, Observe)

### 1) What is it?
A repeated cycle where the agent reasons and acts based on observations.

### 2) Why introduced?
One-shot answers fail on tasks needing environment feedback.

### 3) Problem solved
Adaptive multi-step execution.

### 4) Simple English
Look, decide, do, look again.

### 5) Analogy
Debugging with print statements/tests.

### 6) Internal working
1. **Observe**: current state + latest tool output.
2. **Think**: choose next step/plan.
3. **Act**: tool call or final response.
4. **Observe**: capture result.
5. Stop when goal satisfied.

### 7) Diagram
```mermaid
stateDiagram-v2
    [*] --> Observe
    Observe --> Think
    Think --> Act: tool_call
    Act --> Observe: tool_result
    Think --> Final: answer_ready
    Final --> [*]
```

### 8) Real-world example
The demo runs tests (observe failure), fixes code (act), reruns tests (observe pass).

### 9) Python implementation
`fake_model()` + `agent_loop()` in `code/part-05/agent_from_scratch.py`.

### 10) Line-by-line
`action` is either `plan`, `tool_call`, or `final`; tool results are appended to `state.observations`.

### 11) Input/output
Trace shows step-by-step actions and final pass.

### 12) Common mistakes
- No observation handling (agent ignores tool errors).
- Model re-calls same failing tool forever.

### 13) Production considerations
- Cap steps/time/tokens; detect repeated actions.

### 14) Product fit
- Claude Code and Codex both describe iterative loops with tool results feeding next model step [V].
- Gemini CLI/Antigravity show similar loop+tool-feedback patterns [V/D].
- OpenCode step/loop structure is visible in code analyses [O].

### 15) Interview questions
- How do you prevent an agent loop from getting stuck?

---

## 5.4 Planning and Execution / Task Decomposition

### What is it?
Breaking a goal into smaller steps, then executing with feedback.

### Why
Complex goals are ambiguous; decomposition makes progress observable.

### Simple English
Make a checklist before and during work.

### Python pattern
```python
plan = ["reproduce bug", "locate code", "patch", "run tests", "summarize"]
```

### Diagram
```mermaid
flowchart LR
    G[Goal] --> P[Plan]
    P --> T1[Step 1]
    T1 --> T2[Step 2]
    T2 --> T3[Step 3]
    T3 --> V[Verify]
    V -->|fail| P
```

### Common mistakes
- Static plan never updated after observations.
- Too-detailed plan before seeing code.

### Production considerations
- Keep plan mutable; store step status.
- Expose plan to UI for human steering.

### Product fit
- Claude Code/Codex/Gemini/Antigravity/OpenCode include planning/todo/task primitives in various forms [V/O/D].

---

## 5.5 Tool Selection, Tool Calling, Function Execution

### What is it?
- **Tool selection**: choosing the right tool.
- **Tool calling**: model emits structured tool name + args.
- **Function execution**: application runs real code for that tool.

### Why
Models can't touch filesystem/network/shell by themselves.

### Internal working
1. Publish tool schemas.
2. Model returns `tool_call`.
3. Validate name/args/permissions.
4. Execute function.
5. Return structured result.
6. Model continues.

### Diagram
```mermaid
sequenceDiagram
    participant M as Model
    participant R as Runtime
    participant T as Tool
    M->>R: tool_call(name,args)
    R->>R: validate schema + policy
    R->>T: execute(args)
    T-->>R: result/error
    R-->>M: tool_result
```

### Python implementation
`ToolRegistry.execute()` validates required args and catches exceptions.

### Common mistakes
- Blindly `eval`/execute model strings.
- No arg schema.

### Production considerations
- Typed schemas, allowlists, timeouts, audit logs.
- Idempotency keys for side-effecting tools.

### Product fit
- All studied coding agents are tool-using systems [V/O/D].
- MCP standardizes external tool discovery/invocation in Claude Code/Codex/Gemini CLI/Antigravity/OpenCode ecosystems [V/O/D].

---

## 5.6 Tool Schemas and Structured Tool Results

### What is it?
Schemas define tool inputs/outputs; structured results make observations machine-usable.

### Why
Prevents malformed calls and ambiguous parsing.

### Example schema
```json
{"name":"run_tests","input_schema":{"type":"object","properties":{"target":{"type":"string"}},"required":["target"]}}
```

### Structured result pattern
```json
{"ok":true,"name":"run_tests","data":{"returncode":1,"stdout":"","stderr":"..."}}
```

### Common mistakes
- Returning raw unstructured text only.
- Hiding errors inside "success" responses.

### Production considerations
- Include error codes, retryability, duration, provenance.
- Redact secrets from tool outputs.

---

## 5.7 Agent State and State Machines

### What is it?
Agent state is the current memory of task progress. A state machine defines allowed transitions.

### Why
Prevents chaotic loops and makes behavior testable.

### Diagram
```mermaid
stateDiagram-v2
    [*] --> PLAN
    PLAN --> SELECT_TOOL
    SELECT_TOOL --> ACT
    ACT --> OBSERVE
    OBSERVE --> SELECT_TOOL
    OBSERVE --> REFLECT
    REFLECT --> SELECT_TOOL
    REFLECT --> DONE
    ACT --> FAILED: repeated tool error / unknown action
    SELECT_TOOL --> FAILED: max steps
    OBSERVE --> FAILED: max steps
    REFLECT --> FAILED: max steps
    DONE --> [*]
```

### Python implementation
`AgentState.state` transitions in `agent_loop()`.

### Common mistakes
- Implicit state in scattered variables.
- No FAILED/DONE terminal states.

### Production considerations
- Persist state for resumability.
- Emit state transition events for UI/observability.

---

## 5.8 Conditional Routing

### What is it?
Choosing next node/action based on state/observations.

### Example
- tests fail -> route to patch
- tests pass -> route to final
- tool error -> route to retry/reflection/human

```python
if result.ok and result.name == "run_tests" and result.data["returncode"] == 0:
    next_state = "DONE"
else:
    next_state = "SELECT_TOOL"
```

### Product fit
- LangGraph makes routing explicit; hand-rolled agents also need equivalent logic [I/V].

---

## 5.9 Agent Memory

### What is it?
State persisted beyond one prompt: working, episodic, semantic, persistent (see Part 3).

### Why
Long tasks and repeated sessions need continuity.

### Common mistakes
- Storing full raw logs forever.
- No scope (user/project/tenant).

### Production considerations
- Memory APIs with delete/TTL/consent.
- Summarize episodic memory; keep references to artifacts.

### Product fit
- Claude Code: CLAUDE.md + auto memory [V].
- Codex: AGENTS.md/config + thread/session continuity [V/O].
- Gemini CLI/Antigravity: GEMINI.md/AGENTS.md/rules [V/D].
- OpenCode: sessions/DB/instruction sources [O].

---

## 5.10 Reflection, Retry, and Error Recovery

### What is it?
Reflection checks what happened; retries handle transient/repairable failures.

### Why
Tools fail, tests fail, outputs are malformed.

### Pattern
```mermaid
flowchart TD
    A[Action] --> B{Success?}
    B -- yes --> C[Continue]
    B -- no --> D{Retryable?}
    D -- yes --> E[Retry with limit/backoff]
    D -- no --> F[Alternative plan or human]
    E --> A
```

### Python implementation
`state.retries` in demo; repeated tool error => FAILED.

### Common mistakes
- Infinite retries.
- Retrying non-idempotent side effects blindly.

### Production considerations
- Retry budgets, exponential backoff, jitter.
- Classify errors (timeout, auth, validation, permanent).

---

## 5.11 Human-in-the-Loop (HITL)

### What is it?
Require human approval for risky actions.

### Why
Some actions are destructive/irreversible (shell, git push, DB writes).

### Demo
`needs_human_approval()` gates `write_file`/`run_shell` (demo auto-approves for test).

### Product fit
- Codex has approval policies/modes [V/O].
- Claude Code has permission controls [V].
- Gemini CLI/Antigravity use policy/confirmation/hooks patterns [V/D].
- OpenCode asks/denies based on permissions [O].

---

## 5.12 Multi-Agent Systems

### What is it?
Multiple specialized agents collaborating (planner, coder, tester, reviewer).

### Why
Separation of concerns, context isolation, parallelism.

### Caution
Coordination overhead can exceed benefits for small tasks.

### Diagram
```mermaid
flowchart LR
    U[User] --> S[Supervisor]
    S --> P[Planner]
    S --> C[Coder]
    S --> T[Tester]
    C --> S
    T --> S
    P --> S
    S --> R[Result]
```

### Product fit
- Claude Code subagents [V].
- OpenCode subagents (`general`, task/subagent model) [O].
- Gemini CLI/Antigravity subagents [D/O].
- Codex has task/sub-agent/app-server orchestration patterns [V/D].

---

## 5.13 Supervisor, Hierarchical, Parallel, Sequential

| Pattern | Use when | Tradeoff |
|---|---|---|
| Sequential | steps depend on each other | simple, slower |
| Parallel | independent subtasks | faster, merge complexity |
| Supervisor | one coordinator delegates | control, bottleneck risk |
| Hierarchical | large projects with subteams | scalable, more overhead |

---

## 5.14 Agent Communication and Termination

### Communication
- Shared state object (LangGraph style)
- Message passing (supervisor <-> worker)
- Structured handoff payloads (task, constraints, artifacts)

### Termination conditions
- Final answer produced
- Goal verified (tests pass)
- Max steps/time/token budget reached
- Repeated failure / user cancel / approval denied

### Infinite-loop prevention
- `max_steps`
- detect repeated (tool,args) pairs
- detect no-progress state
- require verification before "done"

---

## 5.15 LLM API Call vs Function Calling vs Tool Execution vs Agent Loop vs Workflow

| Concept | What it is | Who controls it | Example |
|---|---|---|---|
| LLM API call | one model request/response | app | "summarize this" |
| Function calling | model outputs structured function args | model proposes, app validates | `get_weather(city="Chennai")` |
| Tool execution | actual code runs | app/runtime | call weather API/process |
| Agent loop | repeated decide-act-observe cycle | runtime | fix bug until tests pass |
| Workflow | predefined graph/pipeline of steps | developer/runtime | ETL or review pipeline |
| Multi-agent orchestration | coordinating multiple agents | supervisor/runtime | planner+coder+tester |

---

## 5.16 Build From Scratch Before LangGraph

### Why
Frameworks hide state/routing/errors. Building from scratch teaches the real mechanics.

### Minimal components you must implement
1. State object
2. Tool registry + schemas
3. Model adapter
4. Loop controller
5. Validators/policy checks
6. Memory/context builder
7. Logger/traces
8. Stop conditions

### Execution trace (from demo)
```text
STEP 1 PLAN
STEP 2 tool_call list_files -> ['calc.py','test_calc.py']
STEP 3 tool_call read_file -> calc.py shows a-b
STEP 4 tool_call run_tests -> returncode=1 AssertionError got -1
STEP 5 tool_call write_file -> wrote calc.py
STEP 6 tool_call run_tests -> returncode=0 PASS
STEP 7 final -> Fixed calc.py (a-b -> a+b). Tests pass.
```

---

## Part 5 Exercises
1. Add a `run_shell` tool and gate it with human approval.
2. Add repeated-action detection (`same tool+args` twice => stop).
3. Replace fake model with an Ollama-backed model that returns JSON actions.
4. Add structured logs (`jsonl`) for every step.
5. Implement parallel read of two files (then discuss why writes should be serialized).

## Common Mistakes
- No schema validation.
- No permission boundary.
- No tests/verification.
- Treating agent as "magic" instead of a state machine.

## Production Considerations
- Sandbox commands (containers/OS sandbox) and least privilege.
- Observability: trace each step, tool latency, token/cost.
- Deterministic replay: store prompts, tool results, model/version.
- Evals: task success rate, tool-call validity, recovery rate.

## Interview Questions
- Design an agent loop for bug fixing with safety controls.
- How do you handle tool failures and retries?
- What is the difference between agent loop and workflow?
- How would you evaluate an autonomous coding agent?

## References
- Claude Code agent loop/tools/context: https://code.claude.com/docs/en/how-claude-code-works , https://code.claude.com/docs/en/tools-reference [V]
- OpenAI Codex agent loop: https://openai.com/index/unrolling-the-codex-agent-loop/ [V]
- Codex harness/app-server: https://openai.com/index/unlocking-the-codex-harness/ [V]
- Gemini CLI architecture: https://google-gemini.github.io/gemini-cli/docs/architecture.html [V]
- Antigravity how agents work: https://antigravity.google/docs/learn/how-agents-work/ [D]
- OpenCode repo: https://github.com/anomalyco/opencode [O]
