# R0 — Research Snapshot + Production Plan

## Evidence labels
- **[V] Verified source** (official docs/source)
- **[O] Open-source evidence**
- **[D] Documented capability** (official product docs, internals not fully public)
- **[I] Inference** (architectural generalization; not a product claim)

## Research snapshot (2026-12-23)

| Product | Verified / documented architecture signals | Evidence |
|---|---|---|
| Claude Code (Anthropic) | Agentic loop: gather context → take action → verify; model + tools + harness. Built-in tools (file/search/exec/web/code intelligence), MCP extensions, skills/subagents/hooks, CLAUDE.md + auto memory, context compaction, MCP tool search/deferral. | [V] https://code.claude.com/docs/en/how-claude-code-works , https://code.claude.com/docs/en/context-window , https://code.claude.com/docs/en/mcp , https://code.claude.com/docs/en/features-overview |
| OpenAI Codex (CLI/App/Cloud harness) | Agent loop orchestrates user/model/tools; Responses API prompt uses `instructions`, `tools`, `input`; thread/turn history + tool-call iterations; AGENTS.md/env/sandbox context; sandbox modes + approval policies; App Server primitives Thread/Turn/Item. | [V/O] https://openai.com/index/unrolling-the-codex-agent-loop/ , https://openai.com/index/unlocking-the-codex-harness/ , https://developers.openai.com/blog/codex-as-a-platform.md , https://github.com/openai/codex |
| ChatGPT (general assistant) | General-purpose assistant product; tool/workflow features vary by surface. Internal stack/orchestration/storage not publicly verifiable here. | [D/I] no internal-stack claims |
| OpenCode (open source) | Open-source coding agent (MIT). Built-in `build`/`plan` + `general` subagent; server+client/TUI architecture; tools, permissions, MCP/LSP, sessions, compaction, provider-agnostic model use. Implementation is version-specific (legacy/V2 paths). | [O] https://github.com/anomalyco/opencode , https://dpsm.github.io/agent-harness-anatomy/opencode/ , https://valery.tech/ai-engineering/agents/harnesses/opencode-agent-assembly/ |
| Gemini CLI (Google) | CLI package (UI) + Core package (Gemini API, prompt construction, tool orchestration, session/state/config). GEMINI.md hierarchical memory/context; MCP/extensions; policy/hooks/routing/subagents visible in docs/code ecosystem. | [V/D/O] https://google-gemini.github.io/gemini-cli/docs/architecture.html , https://github.com/google-gemini/gemini-cli/blob/main/docs/core/index.md , https://geminicli.com/docs/ |
| Gemini (model/app surface) | Multimodal Gemini model family; agentic surfaces exist (CLI/Antigravity). Consumer-app internals proprietary. | [D] |
| Google Antigravity | Agentic loop (inspect context → plan → tool call → read result → iterate/verify); files/search/terminal/browser tools; MCP; hooks; subagents/workflows; GEMINI.md/AGENTS.md + migration mappings. Internal backend unknown. | [D] https://antigravity.google/docs/learn/how-agents-work/ , https://antigravity.google/docs/cli/gcli-migration/ |

## Common vs product-specific (safe map)

| Concept | Common engineering purpose | Evidence by product | Label |
|---|---|---|---|
| Agent loop (observe/think/act/verify) | Turn goals into iterative tool-using execution | Claude Code explicit loop; Codex explicit loop; Gemini CLI request->tool->response; Antigravity explicit loop; OpenCode run/step loop | [V/O/D] |
| Tool schemas + execution | Let model act on environment in structured way | All studied coding agents expose tools; schemas differ | [V/O/D] |
| Context assembly | Select instructions/history/tool results/code within window | Claude CLAUDE.md/memory/skills; Codex instructions+AGENTS+env+tools; Gemini GEMINI.md hierarchy; Antigravity GEMINI.md/AGENTS.md; OpenCode instruction sources | [V/O/D] |
| Compaction/summarization | Preserve continuity under token limits | Claude compaction; Codex thread/context growth mgmt; Gemini compression; OpenCode compaction; Antigravity `/compact` | [V/O/D] |
| Permissions/sandbox/approval | Limit action blast radius | Claude permissions; Codex sandbox+approvals; Gemini policy/sandbox; Antigravity hooks/policies; OpenCode permission rules | [V/O/D] |
| MCP | Standardized external tool/data integration | Claude/Codex/Gemini CLI/Antigravity/OpenCode documented or implemented | [V/O/D] |
| Subagents/delegation | Isolate context / parallelize scoped work | Claude subagents; Codex app/task primitives; Gemini subagents; Antigravity subagents; OpenCode subagent/child sessions | [V/O/D] |
| Memory layers | Persist useful state across turns/sessions | CLAUDE.md+auto memory; AGENTS/config/thread persistence; GEMINI.md/session persistence; OpenCode DB/sessions; ChatGPT memory product-specific | [V/O/D] |

**Do not claim:** internal DB/queue/model-routing stacks of proprietary products without evidence.

## Handbook production plan

### Deliverable
- Modular Markdown handbook in `handbook/`.
- Mermaid diagrams, runnable code samples in `handbook/code/`.
- PDF build deferred until major sections stabilize.

### Release plan (project skipped)
- **R0**: research snapshot + plan (this file) + evidence map.
- **R1**: Part 1 (AI systems from scratch), Part 2 (LLM fundamentals) + runnable demos. ✅
- **R2**: Part 3 prompt/context engineering.
- **R3**: Part 4 embeddings/vector DB/RAG/codebase RAG.
- **R4**: Part 5 agents/agentic systems from scratch.
- **R5**: Parts 6-7 LangGraph orchestration + MCP.
- **R6**: Parts 8-10 coding-agent architectures + Gemini/Antigravity deep dive.
- **R7**: Parts 11-13 production backend, security/eval, deployment/model serving.
- **R8**: Parts 14-17 tech stack comparison, advanced concepts, interview prep, glossary/index.

### Per-concept template (enforced in chapters)
1. What is it?
2. Why introduced?
3. Problem solved?
4. Simple English.
5. Analogy.
6. Internal working step-by-step.
7. Diagram.
8. Real-world example.
9. Python/TS implementation.
10. Line-by-line explanation.
11. Input/output.
12. Common mistakes.
13. Production considerations.
14. Fit in Claude Code/Codex/ChatGPT/Gemini/OpenCode (with evidence label).
15. Interview questions.

### Quality rules
- No invented product internals; mark unknowns.
- No pseudocode presented as runnable.
- Prefer local/open-source tooling (Ollama/FAISS/Postgres/Redis/Docker).
- Every chapter includes diagrams, examples, exercises, interview Qs.
