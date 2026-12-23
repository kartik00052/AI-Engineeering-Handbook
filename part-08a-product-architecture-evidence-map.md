# Part 8A — Product Architecture Evidence Map (Early Reference)

> This is an evidence map, not a claim of identical internals. Use before deeper Part 8/10 chapters.
> **Editorial note:** Part 8A is an early reference summary; for the detailed, version-pinned product breakdowns see Parts 8 and 10, which supersede any overlapping claims here.
> **Timeliness note:** Gemini CLI docs state that for unpaid tier and Google One users, Gemini CLI was replaced by Antigravity CLI on June 18th, 2026 (`https://geminicli.com/docs/`, `https://antigravity.google/docs/cli/gcli-migration/`).
> Labels: **[V] Verified source**, **[O] Open-source evidence**, **[O/secondary] Open-source analysis derived from a pinned commit**, **[D] Documented capability**, **[I] Inference**.

## 1) Claude Code (Anthropic)

| Area | What is public | Label |
|---|---|---|
| Core loop | Gather context -> take action -> verify results; agentic loop powered by models + tools; harness manages tools/context | [V] |
| Tools | File ops, search, execution, web; code intelligence via plugins/MCP; tool results feed next step | [V] |
| Context | CLAUDE.md, auto memory (MEMORY.md), skills descriptions/full load behavior, subagent isolation, compaction, `/context` | [V] |
| MCP | MCP servers add tools/resources/prompts; tool search/deferral to reduce context; stdio/http configs | [V] |
| Extensions | Skills, hooks, subagents, plugins, output styles | [V] |
| Unknown | Internal backend/service stack, private prompt internals beyond documented behavior | Unknown |

Sources: https://code.claude.com/docs/en/how-claude-code-works , https://code.claude.com/docs/en/context-window , https://code.claude.com/docs/en/mcp , https://code.claude.com/docs/en/features-overview

## 2) OpenAI Codex (CLI/harness)

| Area | What is public | Label |
|---|---|---|
| Core loop | Agent loop orchestrates user-model-tool interaction; repeats inference/tool calls until assistant message | [V] |
| Prompt assembly | Responses API payload: `instructions`, `tools`, `input`; includes sandbox/approval/developer/user/env context items; AGENTS.md/user instructions aggregation | [V] |
| Runtime model | Conversation/thread turns; tool outputs appended to prompt for next inference; context-window management responsibility | [V] |
| Execution safety | Sandbox modes (`read-only`, `workspace-write`, `danger-full-access`), approvals (`untrusted/on-failure/on-request/never`) | [V/O] |
| App/server architecture | App Server primitives: Item/Turn/Thread; JSON-RPC bidirectional events; core thread runtime | [V] |
| Open source evidence | Codex CLI/harness code and prompt files publicly inspectable | [O] |
| Unknown | Full hosted Codex Cloud/internal production infra | Unknown |

Sources: https://openai.com/index/unrolling-the-codex-agent-loop/ , https://openai.com/index/unlocking-the-codex-harness/ , https://developers.openai.com/blog/codex-as-a-platform.md , https://github.com/openai/codex

## 3) ChatGPT (assistant product)

| Area | Safe claim | Label |
|---|---|---|
| Product type | General-purpose AI assistant product with model-generated responses; supports evolving tool/workflow features by surface | [D] |
| Common pattern | Uses LLM + context + safety + optional tools/retrieval/memory/workflows (exact composition varies) | [I] |
| Unknown | Internal orchestration, storage schema, model routing, queues, exact tool stack across all modes | Unknown |

Rule: do not map ChatGPT internals to PostgreSQL/Redis/LangGraph/etc. without primary evidence.

## 4) OpenCode (open source)

| Area | What is public | Label |
|---|---|---|
| Product | Open-source coding agent (MIT), CLI/TUI + web/desktop ecosystem | [O] |
| Agents | Built-in `build` (full access) and `plan` (restricted; asks before bash; edits denied by default) + hidden `general` subagent | [O] |
| Architecture (evidence) | Client/server model, session-based execution, tool registry, permissions, MCP/LSP integration, provider-agnostic model usage; codebase includes evolving legacy/V2 paths | [O] |
| Safety model | Permission rules gate tool actions (`allow/ask/deny` style); OS sandboxing not assumed as built-in security boundary (per analyzed source) | [O] |
| Unknown | Which exact internals apply to a specific installed version unless version-pinned | Version-dependent |

Sources: https://github.com/anomalyco/opencode [O primary], https://opencode.ai/docs/ [D]; version-pinned third-party analyses [O/secondary]: https://dpsm.github.io/agent-harness-anatomy/opencode/ , https://valery.tech/ai-engineering/agents/harnesses/opencode-agent-assembly/

## 5) Gemini CLI (Google)

| Area | What is public | Label |
|---|---|---|
| Core architecture | CLI package (input/display/UX) + Core package (Gemini API, prompt construction, tool orchestration, session/state/config) | [V] |
| Tooling | Built-in/local tools + MCP extensions; tool calls executed with policy/confirmation flows; results fed back to model | [V/D] |
| Context/memory | GEMINI.md hierarchical context discovery/loading; session/history management | [V] |
| Advanced (ecosystem/code-documented) | Routing, policy engine, hooks, subagents, compression/checkpointing features in active codebase/docs | [D/O] (version-specific) |
| Unknown | Private Google backend internals beyond public docs/source | Unknown |

Sources: https://google-gemini.github.io/gemini-cli/docs/architecture.html , https://github.com/google-gemini/gemini-cli/blob/main/docs/core/index.md , https://geminicli.com/docs/

## 6) Gemini (product/model family)

| Area | Safe claim | Label |
|---|---|---|
| Model family | Google multimodal Gemini models power Gemini products/surfaces | [D] |
| Agentic surfaces | Gemini CLI/Antigravity show tool-using agentic workflows around Gemini models | [V/D] |
| Unknown | End-to-end proprietary app backend internals for Gemini consumer app | Unknown |

## 7) Google Antigravity

| Area | What is public | Label |
|---|---|---|
| Agent loop | Inspect context -> plan -> tool call -> read result -> iterate/verify | [D] |
| Tools | Files/code search/terminal/browser; MCP for external tools; hooks for lifecycle control | [D] |
| Config/migration | Supports `GEMINI.md`/`AGENTS.md` context patterns; MCP config in `mcp_config.json`; hooks config; Gemini CLI migration mappings | [D] |
| Unknown | Internal model routing/backend execution stack beyond docs | Unknown |

Sources: https://antigravity.google/docs/learn/how-agents-work/ , https://antigravity.google/docs/cli/gcli-migration/

## Cross-product comparison (what can be said safely)

```mermaid
flowchart LR
    U[User Goal] --> H[Agent Harness]
    H --> C[Context Assembly]
    C --> M[LLM Inference]
    M -->|tool call| T[Tools / MCP / Shell / FS / Web]
    T --> O[Observation]
    O --> C
    M -->|final| R[Response / Patch / Report]
    H --> P[Permissions / Sandbox / Approval]
    H --> S[Session State / Memory / Compaction]
```

| Component | Claude Code | Codex | OpenCode | Gemini CLI | Antigravity | ChatGPT |
|---|---|---|---|---|---|---|
| Agent loop | V | V | O | V | D | D/I |
| Local coding tools | V | V | O | V | D | varies |
| MCP | V | V/D | O | V/D | D | D (surface-dependent) |
| Context files/rules | CLAUDE.md/AGENTS.md support [V] | AGENTS.md/instructions [V] | AGENTS/rules/plugins [O] | GEMINI.md/AGENTS.md [V/D] | GEMINI.md/AGENTS.md [D] | product-specific |
| Compaction/context mgmt | V | V | O | V/D | D | unknown/internal |
| Sandbox/permissions | V | V | permissions O; sandbox not assumed | V/D | D | unknown/internal |
| Open-source inspectable | no (product) | partial/yes CLI+ecosystem | yes | yes | no | no |

## How to use this map in later chapters
- For each concept chapter: include "Common pattern" + "Product-specific evidence" + "Unknowns".
- For code: implement the common pattern (agent loop, tool registry, context builder, policy gate), then show adapters for provider/product style.
- Never convert [I] into [V].
