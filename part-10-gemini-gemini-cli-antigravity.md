# Part 10 — Google Gemini, Gemini CLI, and Antigravity (Evidence-Based)

> Evidence labels: **[V] Verified source**, **[O] Open-source evidence**, **[D] Documented capability**, **[I] Inference**.  
> No invented private backend internals.
> **Timeliness note (checked 2026):** `https://geminicli.com/docs/` states that for unpaid tier and Google One users, Gemini CLI was replaced by Antigravity CLI on June 18th, 2026, and Gemini CLI has not been optimized for Gemini 4 Neon (use Antigravity). Gemini CLI remains useful as an open-source reference architecture; see `https://antigravity.google/docs/cli/gcli-migration/` for migration details.

## 10.1 Scope and evidence boundary

| Product | What we can claim safely | What is unknown/publicly unclear |
|---|---|---|
| Gemini (model family / app) | Multimodal Google model family used across Google products/surfaces [D]. | Consumer Gemini app internal orchestration/storage/routing stack [Unknown]. |
| Gemini CLI | Open-source terminal agent: CLI + Core architecture, Gemini API, tools, GEMINI.md context, MCP/extensions [V/O]. | Exact hosted backend internals beyond public API/docs [Unknown]. |
| Antigravity | Agentic development surface with agent loop, tools, MCP, hooks, subagents/workflows; Gemini CLI migration compatibility [D]. | Internal backend/service stack, private model-routing internals [Unknown]. |

---

## 10.2 Gemini (model/app surface) — safe model

### What it is
Gemini is Google’s multimodal model family. In product form, Gemini surfaces can combine model reasoning with tools, retrieval, and UI-specific workflows [D].

### Engineering pattern (inference, not internal claim)
```mermaid
flowchart LR
    U[User] --> APP[Gemini Product Surface]
    APP --> CTX[Context/Policy]
    CTX --> GM[Gemini Model]
    GM -->|tool needed| T[Tools/Retrieval/Code/Workspace]
    T --> GM
    GM --> APP --> U
```

### Common vs specific
- Common [I]: multimodal LLM + context + tools + safety.
- Specific [D]: Google ecosystem integrations and product UX vary by surface (Gemini app, AI Studio, CLI, Antigravity). Do not assume same stack.

---

## 10.3 Gemini CLI — verified architecture

### Verified core facts [V]
- **Packages**: `packages/cli` (user-facing terminal UX/input/history/display/config) and `packages/core` (Gemini API client, prompt construction, tool registration/execution, session/state/config).
- **Flow**: user input -> CLI -> Core builds prompt (history/tool defs/context) -> Gemini API -> tool request or answer -> Core executes tool if needed -> final response -> CLI renders.
- **Memory/context**: hierarchical `GEMINI.md` discovery/loading (global/project/subdir patterns) via memory discovery service.
- **Tools**: filesystem/shell/web/MCP/extensions etc. (version-specific set).
- **Security**: API key handling in core; caution around local tool execution/sandboxing.

### Architecture diagram
```mermaid
flowchart TB
    subgraph CLI[packages/cli]
      IN[Input/Commands]
      HIST[History]
      RENDER[Render/Theme]
    end
    subgraph CORE[packages/core]
      PROMPT[Prompt Builder]
      API[Gemini API Client]
      TOOLS[Tool Registry/Execution]
      STATE[Session/State]
      MEM[GEMINI.md Memory Discovery]
      POL[Policy/Confirmation]
    end
    IN --> PROMPT
    HIST --> PROMPT
    MEM --> PROMPT
    PROMPT --> API
    API -->|tool call| TOOLS
    TOOLS --> POL
    POL -->|approved| TOOLS
    TOOLS --> API
    API --> RENDER
```

### Feature areas (version-specific; verify before claiming exact behavior) [D/O]
- MCP servers/extensions
- routing/model selection
- hooks
- subagents
- policy engine
- context compression/checkpointing

### Practical relevance
Gemini CLI is a strong open-source reference for the “terminal harness + model API + tool orchestration + project memory files” pattern.

Sources: https://google-gemini.github.io/gemini-cli/docs/architecture.html , https://github.com/google-gemini/gemini-cli/blob/main/docs/core/index.md , https://geminicli.com/docs/ , https://github.com/google-gemini/gemini-cli

---

## 10.4 Google Antigravity — documented architecture

### Documented facts [D]
- **Agent loop**: inspect context -> plan next step -> call tool -> read result -> iterate or finish.
- **Tools**: local files, code search, terminal commands, browser checks; external context via MCP.
- **MCP config**: global `~/.gemini/config/mcp_config.json`; workspace `.agents/mcp_config.json`.
- **Hooks**: `.agents/hooks.json` or `~/.gemini/config/hooks.json`; lifecycle hooks like `PreToolUse`/`PostToolUse` (and others per docs).
- **Context/rules**: workspace `GEMINI.md`/`AGENTS.md`; global `~/.gemini/GEMINI.md`.
- **Workflows/subagents**: supports agent patterns including subagents and workflow-oriented execution.

### Agent loop diagram
```mermaid
stateDiagram-v2
    [*] --> InspectContext
    InspectContext --> Plan
    Plan --> ToolCall
    ToolCall --> ReadResult
    ReadResult --> Plan: not done
    ReadResult --> Verify
    Verify --> Plan: failed
    Verify --> Summarize: passed
    Summarize --> [*]
```

### MCP + hooks integration (documented)
```mermaid
flowchart LR
    A[Antigravity Agent] --> FS[Files/Search/Terminal/Browser]
    A --> MCP[MCP Servers]
    MCP --> EXT[External Systems]
    A --> H[Hooks Pre/Post Tool Use]
    H --> SCR[Scripts/Policy/Formatting/Block]
```

### Gemini CLI migration/compatibility signals [D]
- Parses `GEMINI.md` and `AGENTS.md`.
- Uses MCP config files (`mcp_config.json`) rather than inline legacy settings.
- Uses `hooks.json` lifecycle model.
- `/compact`, `/rewind` style workflow mappings.

Sources: https://antigravity.google/docs/learn/how-agents-work/ , https://antigravity.google/docs/cli/gcli-migration/

---

## 10.5 Common engineering pattern vs Google-specific/product-specific

| Area | Common pattern (AI engineering) | Gemini CLI [V/D/O] | Antigravity [D] | Gemini app/surface [D/Unknown] |
|---|---|---|---|---|
| Model interaction | LLM request/response with tool loop | Core calls Gemini API | Agent uses model + tools | Gemini model; internals unknown |
| Context handling | Rules + history + tool results + selected files | GEMINI.md hierarchy, session state | GEMINI.md/AGENTS.md, workspace/global config | Unknown |
| Tool integration | Structured tool schemas and execution | Built-in tools + MCP/extensions | Files/search/terminal/browser + MCP | Varies by surface |
| Policy/safety | Permission/confirmation/sandbox/hooks | Policy/confirmation/sandbox features (version-specific) | Hooks/policies/workspace controls | Unknown |
| Planning/execution | Iterative plan-act-verify | Tool loop + command/tool orchestration | Explicit inspect/plan/tool/read/iterate loop | Unknown |
| Subagents | Context-isolated delegation | Subagents (version-specific docs/code) | Subagents/workflows | Unknown |
| Memory | Files + session persistence | GEMINI.md + session state | GEMINI.md/AGENTS.md + configs | Unknown |

## 10.6 What not to claim
- Do not claim Antigravity uses LangGraph/LangChain/Postgres/Redis/etc. without source.
- Do not claim Gemini CLI and Antigravity share identical backend internals; only documented compatibility/config patterns are safe [D].
- Do not claim Gemini app and Gemini CLI use same runtime stack.

## 10.7 How to implement this pattern yourself (local-first)

```mermaid
flowchart TB
    CLI[CLI/UI] --> LOOP[Agent Loop]
    LOOP --> CTX[Load GEMINI.md/AGENTS.md + history]
    LOOP --> MODEL[Gemini API or Ollama adapter]
    MODEL -->|tool_call| TOOLS[FS/Search/Shell/Test tools]
    MODEL -->|tool_call| MCP[MCP client]
    TOOLS --> LOOP
    MCP --> LOOP
    LOOP --> POL[Policy/Hooks/Approvals]
    LOOP --> LOG[Trace/Eval logs]
```

Minimal checklist:
- context file loader (`GEMINI.md`/`AGENTS.md`)
- model adapter interface
- tool schema registry + policy checks
- MCP client config (`mcp_config.json` style)
- hook runner (`PreToolUse`/`PostToolUse`)
- compaction command (`/compact`)
- test verification before final answer

## References
- Gemini CLI architecture: https://google-gemini.github.io/gemini-cli/docs/architecture.html [V]
- Gemini CLI core docs: https://github.com/google-gemini/gemini-cli/blob/main/docs/core/index.md [V]
- Gemini CLI docs site: https://geminicli.com/docs/ [D/V]
- Gemini CLI repo: https://github.com/google-gemini/gemini-cli [O]
- Antigravity how agents work: https://antigravity.google/docs/learn/how-agents-work/ [D]
- Antigravity CLI migration/MCP/hooks: https://antigravity.google/docs/cli/gcli-migration/ [D]
