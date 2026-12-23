# Part 7 — MCP and Tool Integration

> Evidence labels: **[V] Verified**, **[O] Open-source**, **[D] Documented**, **[I] Inference**.  
> Runnable demos: `code/part-07/mcp_stdio_server.py`, `mcp_stdio_client.py`, `mcp_fastapi_server.py`, `test_mcp_fastapi.py`, `agent_uses_mcp.py`.
> **Demo scope caveat:** the local server/client code implements an **MCP-style JSON-RPC subset pinned to `protocolVersion: "2024-11-05"`**, not a spec-complete MCP implementation. It omits `notifications/initialized`, Streamable HTTP `Mcp-Session-Id` handling, OAuth 2.1 authorization, the official `mcp` SDK, sampling/elicitation/roots. Production MCP servers should use the official SDK and a pinned current spec version from https://modelcontextprotocol.io/.

## 7.1 What is MCP?

### 1) What is it?
MCP (Model Context Protocol) is an open protocol for connecting AI applications to external tools, data sources, and workflows through a standard client/server interface.

### 2) Why was it introduced?
Without a standard, every model app needs custom glue for every integration (GitHub, DB, Slack, docs). MCP makes tools discoverable and callable through one protocol.

### 3) What problem does it solve?
N x M integration pain (many apps x many tools), inconsistent schemas, and bespoke auth/transport wiring.

### 4) Simple English
MCP is a USB-C-like standard for AI tools.

### 5) Analogy
Before USB, every device had a custom plug. MCP gives AI hosts a common plug for tool servers.

### 6) Internal working
1. Host starts/configures MCP client.
2. Client connects to MCP server (stdio/HTTP transport).
3. Client asks server capabilities (`initialize`).
4. Client discovers tools/resources/prompts.
5. Model decides to use a tool.
6. Client sends `tools/call` request (JSON-RPC).
7. Server executes and returns structured result.
8. Result goes back into model context.

### 7) Diagram
```mermaid
flowchart LR
    U[User] --> H[Host App\nClaude Code/Codex/Gemini CLI/OpenCode/Custom]
    H --> C[MCP Client]
    C -->|JSON-RPC| S1[MCP Server: GitHub]
    C -->|JSON-RPC| S2[MCP Server: Postgres]
    C -->|JSON-RPC| S3[MCP Server: Files/Docs]
    S1 --> X1[External API]
    S2 --> X2[(Database)]
    S3 --> X3[Local/Remote Data]
```

### 8) Real-world example
A coding agent needs Jira issue text. Instead of custom Jira code in the agent, connect a Jira MCP server and call `get_issue`.

### 9) Python implementation
See `mcp_stdio_server.py` + `mcp_stdio_client.py` (line-delimited JSON-RPC over stdio; MCP-style simulation subset pinned to `2024-11-05`, not the official SDK).

### 10) Line-by-line (key)
- Server exposes `initialize`, `tools/list`, `tools/call`, `resources/list/read`.
- Client spawns server process, sends JSON request per line, reads JSON response.
- `agent_uses_mcp.py` discovers tools then invokes selected tool.

### 11) Input/output
```text
discovered tools: ['add', 'get_note']
add 7+8 -> 15
get_note welcome -> MCP connects models to external tools/data.
```

### 12) Common mistakes
- Treating MCP as model intelligence; it’s an integration protocol.
- No auth/allowlist on powerful tools.

### 13) Production considerations
- AuthN/AuthZ per server/tool.
- Tool allowlists, rate limits, audit logs.
- Timeout/retry/circuit breaker for remote servers.
- Version/pin server binaries.

### 14) Product fit
- Claude Code supports MCP servers and tool search/deferral [V].
- Codex supports MCP/skills/integrations in its harness ecosystem [V/D].
- Gemini CLI supports MCP servers/extensions [V/D].
- Antigravity supports MCP config at global/workspace scope [D].
- OpenCode supports MCP integration [O/D].

### 15) Interview questions
- MCP vs plain function calling?
- How would you secure an MCP server that can run SQL?

---

## 7.2 MCP Architecture: Host, Client, Server

| Component | Role | Example |
|---|---|---|
| Host | AI app user interacts with; owns UX/policy | Claude Code, Codex CLI, Gemini CLI, OpenCode, custom app |
| Client | Protocol connector inside host; discovers/calls | MCP client session per server |
| Server | Exposes tools/resources/prompts | GitHub MCP server, local DB server |

```mermaid
sequenceDiagram
    participant Host
    participant Client as MCP Client
    participant Server as MCP Server
    Host->>Client: connect/config
    Client->>Server: initialize
    Server-->>Client: capabilities + serverInfo
    Client->>Server: tools/list
    Server-->>Client: tool schemas
    Host->>Client: model requested tool X
    Client->>Server: tools/call(name,args)
    Server-->>Client: structured result
    Client-->>Host: observation for model
```

---

## 7.3 Tools, Resources, Prompts

### Tools
Actions/functions model can call (side effects possible): `run_query`, `create_issue`.
- Must have name, description, input schema.

### Resources
Readable context/data addressed by URI: `note://welcome`, `file://...`, `db://schema`.
- Usually read-oriented.

### Prompts
Reusable server-provided prompt templates/workflows.
- Help standardize how model should ask for a task.

### Demo mapping
- Tool: `add`, `get_note`
- Resource: `note://welcome`
- Prompt: not implemented in tiny demo (conceptually same discovery pattern).

---

## 7.4 Transport and JSON-RPC

### JSON-RPC
MCP messages are JSON-RPC-style envelopes (`jsonrpc`, `id`, `method`, `params` / `result` / `error`).

```json
{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}
```

### Transports (common)
- **stdio**: local process; simplest for local tools. (Used in demo)
- **HTTP/SSE or streamable HTTP**: remote/networked servers. (`mcp_fastapi_server.py` simulates a simple HTTP `POST /mcp` JSON-RPC endpoint pinned to `2024-11-05`; it is not a Streamable HTTP MCP server with session management)

### Local vs remote
| Local stdio | Remote HTTP |
|---|---|
| Low latency, easy dev | Shared/team service |
| Runs with user machine permissions | Needs network auth/TLS |
| Good for filesystem/dev tools | Good for SaaS/central systems |

---

## 7.5 Tool Discovery and Invocation

### Discovery
Agent should not hardcode tools blindly. It asks server: `tools/list` -> schemas.

### Invocation
1. Model selects tool + args.
2. Host validates (allowlist/schema/policy).
3. Client calls `tools/call`.
4. Result appended to conversation/context.

```mermaid
flowchart TD
    D[tools/list] --> S[Tool Schemas]
    S --> M[Model chooses tool]
    M --> V[Validate args + permissions]
    V --> I[tools/call]
    I --> O[Tool result]
    O --> M
```

---

## 7.6 Security, Auth, and Permissions

### Risks
- Prompt injection causes bad tool call.
- Over-privileged MCP server exfiltrates data.
- Malicious/buggy server returns unsafe instructions.

### Controls
- Least-privilege server credentials.
- Host-side allowlist/denylist of tools.
- Human approval for risky tools.
- Validate schemas and sanitize outputs.
- Network egress controls/TLS for remote servers.
- Audit logs: who/what/when/tool/args/result.

### Product relevance
- Claude Code permission model and MCP tool controls [V].
- Codex sandbox+approvals for command execution; MCP integrations in platform [V/D].
- Gemini CLI policy engine/sandbox and MCP config [V/D].
- Antigravity hooks/policies and MCP config [D].
- OpenCode permission rules for tools [O].

---

## 7.7 MCP vs Function Calling vs REST

| Aspect | Function calling | MCP | REST API |
|---|---|---|---|
| What it is | Model output schema for calling a function | Protocol for discovering/using external tool servers | Web API style for services |
| Scope | One app/model interaction | Tool/context integration standard across hosts/servers | General service communication |
| Discovery | Usually app-provided schema list | Dynamic `tools/list`/resources/prompts | OpenAPI/docs, not standardized for LLM hosts |
| Transport | N/A (inside LLM response) | stdio/HTTP etc. via JSON-RPC | HTTP |
| Best use | App-local tools | Pluggable external tool ecosystem | Service-to-service or app backend |

They compose: model uses function/tool calling to request an MCP tool; MCP server may call REST APIs internally.

---

## 7.8 Build Demos (MCP-style JSON-RPC simulations, not spec-complete MCP)

1. **Basic MCP-style server (stdio)**: `code/part-07/mcp_stdio_server.py`
2. **Basic stdio JSON-RPC client**: `code/part-07/mcp_stdio_client.py`
3. **FastAPI integration (MCP-style HTTP JSON-RPC)**: `code/part-07/mcp_fastapi_server.py` (`POST /mcp`, pinned to `2024-11-05`)
4. **Agent uses discovered tools**: `code/part-07/agent_uses_mcp.py`

Run:
```powershell
python .\handbook\code\part-07\mcp_stdio_client.py
python .\handbook\code\part-07\test_mcp_fastapi.py
python .\handbook\code\part-07\agent_uses_mcp.py
```

---

## 7.9 When to use MCP / not use

### Use MCP when
- Multiple tools/hosts need same integration.
- You want dynamic discovery and standard tool interface.
- You need clean separation between agent host and tool provider.

### Avoid/keep simple when
- One local function in one app is enough (plain function/tool call).
- Protocol overhead is unnecessary for a tiny script.
- Server would expose dangerous capabilities without strong controls.

## References
- Claude Code MCP: https://code.claude.com/docs/en/mcp [V]
- Claude Code tools/features: https://code.claude.com/docs/en/tools-reference , https://code.claude.com/docs/en/features-overview [V]
- OpenAI Codex platform/harness: https://developers.openai.com/blog/codex-as-a-platform.md , https://openai.com/index/unlocking-the-codex-harness/ [V/D]
- Gemini CLI docs: https://geminicli.com/docs/ , https://google-gemini.github.io/gemini-cli/docs/architecture.html [V/D]
- Antigravity agent/MCP docs: https://antigravity.google/docs/learn/how-agents-work/ , https://antigravity.google/docs/cli/gcli-migration/ [D]
- OpenCode repo: https://github.com/anomalyco/opencode [O]
- MCP spec/docs (pin the current spec version for production servers): https://modelcontextprotocol.io/ [V/D]
