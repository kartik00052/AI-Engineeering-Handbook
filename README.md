# AI Engineering Handbook (In Progress)

**Scope:** Evidence-based handbook for LLM systems and AI coding-agent engineering (Claude Code, Codex, ChatGPT, Gemini, Gemini CLI, Antigravity, OpenCode).  
**Rule:** Claims labeled `[V] Verified`, `[O] Open-source`, `[D] Documented`, `[I] Inference`. No invented proprietary internals.  
**Project:** Skipped for now (per request).

## Releases
- `R0` Research snapshot + production plan: `00-research-and-plan.md`
- `R1` Part 1 (AI systems from scratch): `part-01-understanding-ai-systems.md`
- `R1` Part 2 (LLM fundamentals/internals): `part-02-llm-fundamentals.md`
- `R1` Product architecture comparison (evidence map): `part-08a-product-architecture-evidence-map.md` (early reference; deep dive later)

## Runnable demos
- `code/part-02/tiny_next_token.py` — tiny bigram generator (temperature intuition)
- `code/part-02/self_attention_tiny.py` — minimal self-attention weights/output
- `code/part-02/agent_loop_toy.py` — single answer vs tool-using agent loop

Run (Windows/PowerShell):
```powershell
python .\handbook\code\part-02\tiny_next_token.py
python .\handbook\code\part-02\self_attention_tiny.py
python .\handbook\code\part-02\agent_loop_toy.py
```

## Planned next (no project)
- `R2` Part 3: Prompt/context engineering (messages, schemas, tool calling, context budgeting, injection)
- `R3` Part 4: Embeddings/vector DB/RAG + codebase RAG
- `R4` Part 5: Agents/agentic systems from scratch
- `R5` Part 6-7: LangGraph orchestration + MCP
- `R6` Part 8-10: Coding-agent architectures (deep evidence-based) + Gemini/Antigravity
- `R7` Part 11-13: Production backend, security/eval, deployment/model serving
- `R8` Part 14-17: Tech stack comparison, advanced concepts, interview prep

## Sources (R0/R1)
- Claude Code docs: https://code.claude.com/docs/en/how-claude-code-works , https://code.claude.com/docs/en/context-window , https://code.claude.com/docs/en/mcp , https://code.claude.com/docs/en/features-overview
- OpenAI Codex: https://openai.com/index/unrolling-the-codex-agent-loop/ , https://openai.com/index/unlocking-the-codex-harness/ , https://developers.openai.com/blog/codex-as-a-platform.md , https://github.com/openai/codex
- Gemini CLI: https://google-gemini.github.io/gemini-cli/docs/architecture.html , https://github.com/google-gemini/gemini-cli/blob/main/docs/core/index.md , https://geminicli.com/docs/
- Antigravity: https://antigravity.google/docs/learn/how-agents-work/ , https://antigravity.google/docs/cli/gcli-migration/
- OpenCode: https://github.com/anomalyco/opencode
- R2 Part 3: Prompt/context engineering: part-03-prompt-context-engineering.md
- R2 demos: code/part-03/prompt_templates.py, structured_output_pydantic.py, tool_call_loop.py, context_budget.py
- R3 Part 4: Embeddings/vector DB/RAG + codebase RAG: part-04-embeddings-vector-rag.md
- R3 demos: code/part-04/rag_from_scratch.py, bm25_hybrid_rrf.py, codebase_rag.py, sample_repo/
- R4 Part 5: Agents/agentic systems from scratch: part-05-agents-from-scratch.md
- R4 demo: code/part-05/agent_from_scratch.py (fixes bug + verifies tests)
- R5 Part 6: LangChain/LangGraph: part-06-langchain-langgraph.md
- R5 demo: code/part-06/langgraph_agent.py
- R5 Part 7: MCP/tool integration: part-07-mcp-tool-integration.md
- R5 demos: code/part-07/mcp_stdio_server.py, mcp_stdio_client.py, mcp_fastapi_server.py, test_mcp_fastapi.py, agent_uses_mcp.py
- R6 Part 8: Coding-agent engineering (deep evidence-based): part-08-coding-agent-engineering.md
- R6 Part 9: ChatGPT-like assistant reference architecture: part-09-chatgpt-like-assistant-architecture.md
- R6 Part 10: Gemini/Gemini CLI/Antigravity evidence-based: part-10-gemini-gemini-cli-antigravity.md
- R7 Part 11: Production backend: part-11-production-backend.md (demo: code/part-11/fastapi_agent_api.py, test_fastapi_agent_api.py)
- R7 Part 12: Security/reliability/evaluation: part-12-security-reliability-evaluation.md (demos: code/part-12/tool_policy.py, eval_agent.py)
- R7 Part 13: Deployment/model serving: part-13-deployment-model-serving.md (artifacts: code/part-13/Dockerfile, docker-compose.yml, github-actions-ci.yml, .env.example)
- R8 Part 14: Tech stack comparison: part-14-technology-stack-comparison.md
- R8 Part 16: Advanced AI engineering concepts: part-16-advanced-ai-engineering.md
- R8 Part 17: Career/interview prep: part-17-career-interview-prep.md
- Glossary: glossary.md
- Part 15: skipped for now (part-15-codepilot-skipped.md)
