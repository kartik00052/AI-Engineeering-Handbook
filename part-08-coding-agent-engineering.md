# Part 8 — How AI Coding Agents Are Engineered (Evidence-Based)

> Evidence labels: **[V] Verified source**, **[O] Open-source evidence**, **[D] Documented capability**, **[I] Inference**.  
> Rule: no invented proprietary internals. When internals are unknown, we describe a reference architecture and label it.

## 8.1 Common Reference Architecture (all coding agents)

```mermaid
flowchart TB
    U[User in CLI/IDE/UI] --> I[Interface Layer]
    I --> R[Agent Runtime / Harness]
    R --> C[Context Builder]
    C --> M[Model Provider Adapter]
    M --> LLM[LLM API / Local Model]
    LLM --> R
    R -->|tool_call| P[Policy/Permission/Sandbox]
    P --> T[Tool Runtime]
    T --> FS[Files/Patch/Search]
    T --> SH[Shell/Git/Tests]
    T --> MCP[MCP/External Tools]
    T --> CI[Code Intelligence/LSP]
    FS --> O[Observations]
    SH --> O
    MCP --> O
    CI --> O
    O --> R
    R --> S[(Session/Memory/Logs)]
    R --> I
```

### Component-by-component (what/why/how)

| Component | What it is | Why needed | Common implementation |
|---|---|---|---|
| Terminal/IDE UI | Input/output surface | User gives goals, sees stream/diffs/approvals | CLI REPL, TUI, IDE panel, web UI |
| Session manager | Stores conversation/task state | Resume, audit, compaction | JSON/SQLite/DB thread store |
| Agent runtime/harness | Loop controller | Orchestrates model + tools + stop conditions | while-loop/state machine/graph |
| Model provider abstraction | Normalizes model APIs | Swap Claude/GPT/Gemini/local models | provider adapter layer |
| Context builder | Assembles prompt/context | Model sees only relevant state | rules + history + tool results + retrieved code |
| Tool registry | Tool schemas + handlers | Safe structured actions | JSON schema + validators + dispatch |
| Permission/sandbox | Policy gate before execution | Prevent destructive actions | allow/ask/deny, OS sandbox/container |
| Filesystem/patch tools | Read/edit/write code | Core coding task | read/write/edit/patch/diff |
| Shell/git tools | Run commands/tests/version control | Verify and operate project | subprocess + cwd + timeout |
| Search/index | Find relevant code | Large repos don't fit context | grep/glob/symbol index/vector index |
| Planning/task tracking | Track progress | Reliability/visibility | todos/plan items/state graph |
| Observability/evals | Logs/traces/tests/metrics | Debug and improve | JSONL traces, test suites, benchmarks |

---

## 8.2 Claude Code (Anthropic) — Verified Architecture

### Verified facts [V]
- **Agentic loop**: gather context -> take action -> verify results; can iterate and course-correct.
- **Model + tools + harness**: Claude reasons; tools act; harness manages context/tools.
- **Built-in tool categories**: file operations, search, execution, web; code intelligence is provided via plugins/MCP extensions rather than a single core built-in category.
- **Extensibility**: CLAUDE.md, skills, subagents, hooks, MCP, plugins.
- **Context management**: CLAUDE.md, auto memory, compaction (`/compact`), `/context`, skill on-demand loading, subagent isolated context.
- **MCP tool search/deferral**: tool definitions can be deferred to reduce context usage.
- **Permissioned environment**: tool access/permissions and project/session controls.

### Workflow diagram
```mermaid
sequenceDiagram
    participant U as User
    participant CLI as Claude Code CLI
    participant H as Harness
    participant M as Claude Model
    participant T as Tools/MCP
    U->>CLI: Task
    CLI->>H: Start turn
    H->>H: Load CLAUDE.md/memory/skills metadata
    H->>M: Prompt (context + tool schemas)
    M-->>H: Text or tool_use
    loop agentic loop
        H->>T: Execute tool (permission-checked)
        T-->>H: Tool result
        H->>M: Continue with observation
        M-->>H: Next tool_use or final
    end
    H-->>CLI: Final response / edits / test results
```

### What is product-specific vs common
- Specific [V]: CLAUDE.md/auto memory behavior, skill loading model, `/compact` and `/context` UX, Claude-specific tool ecosystem.
- Common [I]: agent loop, tool registry, context budgeting, permissions, subagents.

Sources: https://code.claude.com/docs/en/how-claude-code-works , https://code.claude.com/docs/en/context-window , https://code.claude.com/docs/en/mcp , https://code.claude.com/docs/en/features-overview

---

## 8.3 OpenAI Codex — Verified/Open-Source Evidence

### Verified facts [V/O]
- **Agent loop**: Codex CLI orchestrates user, model, and tools; repeats inference/tool calls until assistant message.
- **Prompt construction**: Responses API payload includes `instructions`, `tools`, `input`; includes sandbox/approval/developer/user/env context and AGENTS.md guidance.
- **Conversation model**: threads/turns/items; tool outputs appended for next model call.
- **Safety**: sandbox modes (`read-only`, `workspace-write`, `danger-full-access`) and approval policies (`untrusted`, `on-failure`, `on-request`, `never`).
- **Harness/App Server**: thread/turn/item primitives and streamed events; core manages thread lifecycle/config/auth/tools.
- **Open-source**: Codex CLI/harness code and prompt files are inspectable.

### Workflow diagram
```mermaid
sequenceDiagram
    participant U as User
    participant CLI as Codex CLI/App
    participant H as Codex Harness
    participant API as Responses API/Model
    participant T as Tools (shell/files/MCP)
    U->>CLI: Request
    CLI->>H: New turn (thread)
    H->>H: Build input (instructions+tools+AGENTS+env+history)
    H->>API: responses.create (stream)
    API-->>H: tool call or assistant message
    loop while tool calls
        H->>T: Execute tool (sandbox/approval)
        T-->>H: Tool output
        H->>API: continue with tool output
        API-->>H: next action/final
    end
    H-->>CLI: Streamed items/events/final message
```

### Product-specific vs common
- Specific [V/O]: Responses API input shape, AGENTS.md layering, sandbox/approval modes, thread/turn/item App Server model.
- Common [I]: context assembly, tool loop, session persistence, policy gates.

Sources: https://openai.com/index/unrolling-the-codex-agent-loop/ , https://openai.com/index/unlocking-the-codex-harness/ , https://developers.openai.com/blog/codex-as-a-platform.md , https://github.com/openai/codex

---

## 8.4 OpenCode — Open-Source Evidence

### Verified/open-source observations [O]
- Open-source coding agent (MIT, `anomalyco/opencode`).
- Built-in agents: `build` (default full-access), `plan` (restricted/read-oriented, asks before bash), plus `general` subagent.
- Client/server style architecture; sessions, tools, permissions, MCP/LSP integrations.
- Tooling includes file read/write/edit/patch, grep/glob, shell, webfetch, etc. (version-specific inventory).
- Permission model gates tool actions (`allow/ask/deny` style rules); OS sandbox should not be assumed unless explicitly configured.
- Codebase evolves (legacy and V2 paths discussed in public analyses); pin version when making implementation claims.

### Workflow diagram (inferred from open-source analyses, version-specific) [O/I]
```mermaid
flowchart LR
    U[User/TUI/Web] --> S[Server/Session]
    S --> C[Context/Instructions/Agent config]
    C --> M[Model provider]
    M -->|tool call| TR[Tool Registry + Permission Check]
    TR --> FS[FS/Search/Patch]
    TR --> SH[Shell]
    TR --> LSP[LSP/MCP]
    FS --> S
    SH --> S
    LSP --> S
    S --> M
```

### Caution
- Good source for learning real implementation patterns because code is inspectable.
- Still cite exact version/paths for strong claims.

Sources: https://github.com/anomalyco/opencode [O primary]; version-pinned third-party code analyses [O/secondary]: https://dpsm.github.io/agent-harness-anatomy/opencode/ , https://valery.tech/ai-engineering/agents/harnesses/opencode-agent-assembly/

---

## 8.5 Gemini CLI — Verified Architecture

### Verified facts [V]
- Two main packages: `packages/cli` (UI/input/history/display) and `packages/core` (Gemini API, prompt construction, tool orchestration, session/state/config).
- Tools extend capabilities (file system, shell, web fetch, etc.); core executes and returns results to model.
- GEMINI.md memory discovery loads hierarchical context.
- Interaction: user input -> CLI -> core -> Gemini API -> tool call (if any) -> tool result -> final response.

### Diagram
```mermaid
sequenceDiagram
    participant U as User Terminal
    participant CLI as packages/cli
    participant Core as packages/core
    participant G as Gemini API
    participant T as Tools
    U->>CLI: Prompt/command
    CLI->>Core: Request
    Core->>Core: Build prompt + GEMINI.md + tool defs
    Core->>G: Generate
    G-->>Core: Answer or tool request
    alt tool request
        Core->>T: Execute (policy/confirmation as applicable)
        T-->>Core: Result
        Core->>G: Tool result continuation
        G-->>Core: Final response
    end
    Core-->>CLI: Response
    CLI-->>U: Render output
```

Sources: https://google-gemini.github.io/gemini-cli/docs/architecture.html , https://github.com/google-gemini/gemini-cli/blob/main/docs/core/index.md

---

## 8.6 Complete Coding-Agent Workflow (generic, evidence-aligned)

```mermaid
sequenceDiagram
    participant U as User
    participant UI as CLI/IDE
    participant RT as Agent Runtime
    participant CX as Context Builder
    participant LLM as LLM
    participant P as Policy/Sandbox
    participant TL as Tools
    U->>UI: "Fix failing tests"
    UI->>RT: task
    RT->>CX: collect rules/history/repo context
    CX-->>RT: prompt + tool schemas
    RT->>LLM: infer
    LLM-->>RT: tool_call(run_tests)
    RT->>P: authorize
    P-->>RT: allow/ask/deny
    RT->>TL: run tests
    TL-->>RT: failing output
    RT->>LLM: observation
    LLM-->>RT: tool_call(read/edit)
    RT->>TL: apply patch
    TL-->>RT: diff
    RT->>TL: run tests again
    TL-->>RT: pass
    RT->>LLM: verification evidence
    LLM-->>RT: final summary
    RT-->>UI: response + diff
```

## 8.7 Practical implementation blueprint (build it yourself)

### Minimal components
1. **CLI REPL** (input/stream output)
2. **Session store** (messages, tool calls, approvals)
3. **Provider adapter** (Ollama/OpenAI/Anthropic/Gemini)
4. **Context builder** (system/dev rules + task + recent history + selected code)
5. **Tool registry** (schemas + handlers)
6. **Policy gate** (path/command allowlist, approval)
7. **Agent loop** (max steps, retries, verify)
8. **Repo tools** (`list_files`, `read_file`, `search`, `apply_patch`, `run_tests`, `git_diff`)

### Minimal Python skeleton
```python
def run_agent(task, model, tools, policy, max_steps=20):
    messages = build_context(task)
    for _ in range(max_steps):
        action = model.next(messages, tools.schemas())
        if action.type == "final":
            return action.text
        policy.check(action)                  # allow / ask / deny
        obs = tools.execute(action)           # structured result
        messages = add_observation(messages, action, obs)
    return "stopped: max_steps"
```

### Common mistakes
- No policy gate around shell/file writes.
- No verification (tests/lint) after edits.
- Sending whole repo into context.

### Production considerations
- Sandbox execution, secret redaction, audit logs.
- Path allowlists and command deny/allow rules.
- Deterministic traces for replay/evals.

## 8.8 Comparison summary (evidence-aware)

| Area | Claude Code | Codex | OpenCode | Gemini CLI |
|---|---|---|---|---|
| Loop | V: gather/act/verify | V: model-tool loop to assistant msg | O: session/step tool loop | V: CLI/Core/tool-response loop |
| Context files | V: CLAUDE.md (+AGENTS support) | V: AGENTS.md + instructions | O: agent/rules/plugins | V: GEMINI.md hierarchy |
| Safety | V: permissions/tool controls | V/O: sandbox + approvals | O: permission rules (sandbox not assumed) | V/D: policy/confirm/sandbox features |
| External tools | V: MCP | V/D: MCP/skills | O: MCP | V/D: MCP/extensions |
| Open source | No | CLI/harness open source | Yes | Yes |

## References
- Claude Code: https://code.claude.com/docs/en/how-claude-code-works , https://code.claude.com/docs/en/context-window , https://code.claude.com/docs/en/mcp , https://code.claude.com/docs/en/features-overview
- Codex: https://openai.com/index/unrolling-the-codex-agent-loop/ , https://openai.com/index/unlocking-the-codex-harness/ , https://developers.openai.com/blog/codex-as-a-platform.md , https://github.com/openai/codex
- Gemini CLI: https://google-gemini.github.io/gemini-cli/docs/architecture.html , https://github.com/google-gemini/gemini-cli/blob/main/docs/core/index.md
- OpenCode: https://github.com/anomalyco/opencode
