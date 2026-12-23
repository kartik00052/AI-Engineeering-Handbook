# Part 1 — Understanding AI Systems From Scratch

> Evidence labels used throughout the handbook: **[V] Verified source**, **[O] Open-source evidence**, **[D] Documented capability**, **[I] Inference/architectural generalization**. Product internals are labeled unknown when not public.

## 1.1 What is Artificial Intelligence (AI)?

### 1) What is it?
Artificial Intelligence is software that performs tasks that usually require human-like judgment: understanding language, recognizing patterns, making decisions, or generating content.

### 2) Why was it introduced?
To automate tasks that are hard to express as fixed rules (e.g., "is this email spam?", "summarize this document?").

### 3) What problem does it solve?
Rule-based programs break when inputs vary. AI learns patterns from data or uses learned models to handle messy, ambiguous inputs.

### 4) Simple English
AI is a program that can make useful guesses or decisions from examples instead of only following hand-written rules.

### 5) Everyday analogy
A calculator follows exact rules. A spam filter behaves more like an experienced assistant who has seen thousands of emails and learned what "looks spammy."

### 6) Internal working (step by step)
1. Define task (classify, predict, generate).
2. Collect data/examples.
3. Train or configure a model/rules.
4. Feed new input.
5. Model computes a score/decision/output.
6. System evaluates and logs result.

### 7) Diagram
```mermaid
flowchart LR
    A[Input: text/image/code] --> B[AI System]
    B --> C[Model / Rules / Tools]
    C --> D[Output: answer/action/prediction]
    D --> E[Feedback / Evaluation]
    E --> B
```

### 8) Real-world example
A coding assistant receives "fix this bug", reads code, proposes an edit, runs tests, and returns a patch.

### 9) Python implementation (tiny rule + learned-like scoring example)
```python
# ai_vs_rules.py
def rule_based_sentiment(text: str) -> str:
    positive = {"good", "great", "love", "fast"}
    negative = {"bad", "slow", "hate", "broken"}
    words = set(text.lower().split())
    score = len(words & positive) - len(words & negative)
    if score > 0: return "positive"
    if score < 0: return "negative"
    return "neutral"

print(rule_based_sentiment("this tool is fast and great"))
```

### 10) Line-by-line explanation
- Defines keyword sets for positive/negative.
- Tokenizes input by lowercase+split (simple demo).
- Computes score by set intersection sizes.
- Returns label based on score.

### 11) Input/output
Input: `"this tool is fast and great"`  
Output: `positive`

### 12) Common mistakes
- Thinking AI means "understands like a human."
- Using AI where deterministic rules are safer (e.g., tax calculation).

### 13) Production considerations
- Measure accuracy/latency/cost.
- Add fallback rules for high-risk cases.
- Log inputs/outputs for audit (without secrets).

### 14) Where it fits in studied products
- Claude Code/Codex/Gemini CLI/OpenCode use AI models to reason over code/tasks and select tool actions [V/O/D].
- ChatGPT uses AI for general assistant responses and tool-assisted workflows [D].
- Exact internal model stacks/routing for proprietary products: partly unknown.

### 15) Interview questions
- When would you choose rules over ML/LLM?
- What is the difference between prediction and generation?

---

## 1.2 What is Machine Learning (ML)?

### What is it?
ML is a subset of AI where systems learn patterns from data instead of being fully hand-programmed.

### Why introduced / problem solved
Hand-writing rules for images, speech, or language is brittle. ML learns statistical patterns from examples.

### Simple English
You show examples and answers; the system learns how to map inputs to outputs.

### Analogy
Teaching a child to recognize cats by showing many cat/non-cat pictures, not by writing a perfect "cat rule."

### Internal working
1. Collect labeled/unlabeled data.
2. Choose model (linear model, tree, neural net).
3. Define loss (how wrong).
4. Optimize parameters.
5. Evaluate on unseen data.
6. Deploy and monitor drift.

### Diagram
```mermaid
flowchart TD
    D[Training Data] --> T[Training Algorithm]
    T --> M[Trained Model]
    X[New Input] --> M --> Y[Prediction]
    Y --> E[Evaluation/Monitoring]
```

### Real-world example
Predicting whether a code change is likely to fail tests (classification) from historical CI data.

### Python implementation
```python
# tiny_ml.py
# y = 2x + 1 (learn slope/intercept by simple gradient descent)
xs = [0,1,2,3,4]
ys = [1,3,5,7,9]
w, b = 0.0, 0.0
lr = 0.01
for _ in range(2000):
    dw = sum(2*(w*x+b-y)*x for x,y in zip(xs,ys))/len(xs)
    db = sum(2*(w*x+b-y) for x,y in zip(xs,ys))/len(xs)
    w -= lr*dw; b -= lr*db
print(round(w,3), round(b,3), "pred(10)=", round(w*10+b,3))
```

### Input/output
Output approx: `2.0 1.0 pred(10)= 21.0`

### Common mistakes
- Training and testing on same data.
- Ignoring data leakage.

### Production considerations
- Track data drift, model version, rollback.
- Keep evaluation dataset representative.

### Product fit
- LLMs used by all studied products are ML/deep learning models [V/D].
- Product-specific training/fine-tuning internals are mostly proprietary except public research/docs.

### Interview questions
- What is overfitting?
- Why is a validation set needed?

---

## 1.3 What is Deep Learning (DL)?

### What is it?
Deep learning is ML using neural networks with multiple layers that learn hierarchical representations.

### Why / problem solved
Traditional ML often needs manual feature engineering. DL learns features directly from raw text/images/audio/code.

### Simple English
A deep neural network learns step-by-step abstractions: simple patterns first, complex patterns later.

### Analogy
Reading code: first characters/tokens, then syntax, then function meaning, then system behavior.

### Internal working
1. Input converted to numbers (tokens/pixels/audio features).
2. Layers transform representations.
3. Loss measures error.
4. Backpropagation computes gradients.
5. Optimizer updates weights.

### Diagram
```mermaid
flowchart LR
    I[Raw Input] --> L1[Layer 1: simple patterns]
    L1 --> L2[Layer 2: combinations]
    L2 --> L3[Layer N: high-level meaning]
    L3 --> O[Output]
```

### Real-world example
Transformer LLM predicts next token in code/text.

### Python implementation
See Part 2 for minimal neural net + backprop examples.

### Common mistakes
- Assuming "deep" always means better.
- Ignoring compute/cost/latency.

### Production considerations
- GPU/quantization/batching for serving.
- Monitor hallucinations and safety, not just loss.

### Product fit
- Claude/GPT/Gemini/Open-source LLMs are deep learning models [D/V].
- The coding agents are applications around these models, not the models themselves [V/O].

### Interview questions
- Why did transformers outperform many RNNs for LLMs?
- What is the cost of larger models?

---

## 1.4 What is Generative AI?

### What is it?
Generative AI creates new content: text, code, images, audio, video, structured data.

### Why / problem solved
It can draft, transform, explain, and synthesize information, reducing manual effort for open-ended tasks.

### Simple English
Instead of only classifying input, it generates an output.

### Analogy
Autocomplete that understands context and can produce whole paragraphs, code files, or plans.

### Internal working (LLM text case)
1. Prompt/context becomes tokens.
2. Model computes probabilities for next token.
3. Decoding strategy picks token (greedy/sampling).
4. Token appended; repeat until stop.

### Diagram
```mermaid
sequenceDiagram
    participant U as User
    participant A as App
    participant M as LLM
    U->>A: Prompt
    A->>M: Tokenized context
    loop until stop
        M-->>A: Next token probabilities
        A->>A: Select token (temperature/top-p)
    end
    A-->>U: Generated response
```

### Real-world example
"Write a FastAPI endpoint for file upload" -> generated code.

### Python implementation
```python
# toy_next_token.py (illustrative, not a real LLM)
import random
transitions = {
    "def": ["add(a,", "main():"],
    "add(a,": ["b):"],
    "b):": ["return a+b"],
}
def generate(start="def", steps=3):
    out=[start]; cur=start
    for _ in range(steps):
        cur=random.choice(transitions.get(cur, ["<end>"]))
        out.append(cur)
    return " ".join(out)
print(generate())
```

### Common mistakes
- Treating generated output as guaranteed fact.
- No verification/tests for generated code.

### Production considerations
- Add grounding (RAG/tools), validation, citations, human review for high risk.

### Product fit
- ChatGPT/Claude/Gemini generate responses [D/V].
- Codex/Claude Code/OpenCode/Gemini CLI generate plans/code patches/tool calls [V/O/D].

---

## 1.5 What is an LLM?

### What is it?
A Large Language Model is a deep neural network (usually transformer-based) trained on large text/code corpora to predict/generate tokens.

> Prerequisite note: terms used here (`transformer`, `attention + MLP`, `logits`) are defined step by step in Part 2 (`2.11-2.16`). Treat this section as a high-level map.

### Why / problem solved
It generalizes across many language/code tasks with one model: Q&A, summarization, extraction, coding, planning.

### Simple English
An LLM is a very large next-token predictor that becomes capable of useful language and code behavior.

### Analogy
A super-powered autocomplete that also learned patterns of reasoning, formatting, and tool-use instructions.

### Internal working
1. Tokenize text.
2. Embed tokens into vectors.
3. Transformer layers apply attention + MLP transformations.
4. Output logits over vocabulary.
5. Decode next token.
6. Repeat autoregressively.

### Diagram
```mermaid
flowchart LR
    T[Text] --> TK[Tokenizer]
    TK --> E[Embeddings + Positions]
    E --> TR[Transformer Blocks x N]
    TR --> L[Logits]
    L --> D[Decode token]
    D -->|append| TK
```

### Real-world example
Input: "Explain git rebase simply" -> token-by-token explanation.

### Common mistakes
- "LLM stores facts like a database" (it has parametric patterns; not a reliable source of truth).
- Confusing chat product with model.

### Production considerations
- Context window limits, latency, token cost, prompt injection, evals, fallbacks.

### Product fit
- Claude Code uses Claude models [V].
- Codex uses OpenAI models via Responses API flows [V].
- Gemini CLI uses Gemini models [V].
- OpenCode is provider-agnostic (can use multiple providers/local models) [O/V].
- ChatGPT/Gemini are product surfaces around LLMs plus tools/systems [D].

---

## 1.6 What is an AI Agent?

### What is it?
An AI agent is a system where an LLM (or model) can decide actions, use tools, observe results, and continue until a goal is met.

### Why / problem solved
Plain LLM text is insufficient for real tasks that require reading files, querying APIs, running commands, or updating systems.

### Simple English
An agent is an LLM with hands (tools) and a loop (try -> observe -> continue).

### Analogy
A junior engineer: reads issue, inspects code, runs commands, edits files, reruns tests, then reports.

### Internal working
1. Receive goal.
2. Build context.
3. Model proposes next action or final answer.
4. Execute tool if requested.
5. Feed observation back to model.
6. Repeat until done/stop condition.

### Diagram
```mermaid
stateDiagram-v2
    [*] --> Observe
    Observe --> Think
    Think --> Act: tool call
    Act --> Observe: tool result
    Think --> Done: final answer
    Done --> [*]
```

### Real-world example
"Find failing test and fix it" -> run tests, read files, patch, rerun tests.

### Common mistakes
- Calling any chatbot an "agent."
- No stop conditions / no permissions / no verification.

### Production considerations
- Tool permissions, sandboxing, max steps, timeouts, retries, audit logs, human approval.

### Product fit
- Claude Code, Codex, Gemini CLI, OpenCode, Antigravity are agentic systems [V/O/D].
- ChatGPT can be agentic in tool-enabled workflows, but not every chat is an autonomous agent [D/I].

---

## 1.7 What is an AI Coding Agent?

### What is it?
A domain-specific agent for software engineering tasks. It uses coding tools: repo search, file read/write, patching, shell, git, tests, LSP/diagnostics.

### Why / problem solved
Coding tasks require interacting with a real codebase and execution environment; text-only suggestions are often incomplete.

### Simple English
A coding agent is an AI software engineer assistant that can inspect and change your project.

### Analogy
A teammate who can open your editor, run terminal commands, and submit a patch.

### Internal working
```mermaid
flowchart TD
    U[User task] --> C[Context: files, AGENTS/CLAUDE rules, history]
    C --> M[LLM]
    M -->|tool call| T[Tool: grep/read/edit/shell/git/mcp]
    T --> O[Observation: output/diff/errors]
    O --> M
    M -->|done| R[Final response + patch]
```

### Product fit (evidence-based)
- **Claude Code**: terminal coding agent; tools, CLAUDE.md/auto memory, MCP, subagents, compaction [V].
- **Codex CLI**: local coding agent; prompt includes instructions/tools/input, AGENTS.md/env context, sandbox+approvals, tool loop via Responses API [V/O].
- **OpenCode**: open-source coding agent; build/plan agents, tools, permissions, MCP/LSP, sessions [O].
- **Gemini CLI**: terminal agent; CLI/Core split, Gemini API, tool orchestration, GEMINI.md memory discovery, MCP/extensions [V/D].
- **Antigravity**: agentic development surface with editor/terminal/browser tools, MCP, hooks, subagents [D].

### Common mistakes
- Giving agent unrestricted shell access.
- No test/verification step.

### Interview questions
- What extra components does a coding agent need beyond a chatbot?
- How do you prevent destructive commands?

---

## 1.8 What is an AI Assistant?

### What is it?
An AI assistant is a user-facing system that helps with broad tasks (Q&A, writing, planning, coding, analysis), possibly with tools and memory.

### Difference from coding agent
- Assistant: broad scope, many domains.
- Coding agent: optimized for software workflows (repo, shell, tests, diffs, git).

### Product fit
- ChatGPT/Gemini are general assistant products [D].
- Claude Code/Codex/Gemini CLI/OpenCode are coding-agent products/surfaces [V/O/D].

---

## 1.9 Chatbot vs LLM Application vs Autonomous Agent

| Dimension | Chatbot | LLM Application | Autonomous Agent |
|---|---|---|---|
| Core behavior | Responds to messages | Uses LLM inside a workflow/product | Pursues goal via multi-step loop |
| Tools | Usually none/limited | Maybe (RAG, APIs, functions) | Core capability |
| State | Chat history | App state + data stores | Task state + memory + tool observations |
| Autonomy | Low | Low-medium | Medium-high (bounded) |
| Example | FAQ bot | "Chat with PDF" app | Coding agent fixing tests |
| Failure mode | Bad answer | Bad answer/retrieval | Bad action/loop/cost/safety risk |

### Diagram
Capability spectrum (not a required maturity ladder; pick the simplest form that fits the task):
```mermaid
flowchart LR
    A[Chatbot] --> B[LLM App]
    B --> C[Tool-Using Agent]
    C --> D[Multi-Agent / Orchestrated System]
```

### Practical rule
Start with the simplest form that works. Don't build an autonomous agent for a single deterministic API call.

---

## 1.10 Traditional Software vs AI-Powered Software

| Traditional software | AI-powered software |
|---|---|
| Deterministic logic (`if/else`) | Probabilistic model outputs |
| Exact tests easy | Needs evals + golden sets + rubrics |
| Inputs structured | Inputs often unstructured (text/images/code) |
| Debug by stack trace | Debug prompts, context, tools, model behavior |
| Version code | Version code + prompts + models + indexes + policies |

### Real-world example
Traditional: `if password.length < 8 reject`.  
AI-powered: "Summarize this incident report and suggest next steps" (needs model + constraints).

---

## 1.11 How an AI Application Receives Input, Processes It, and Produces Output

```mermaid
sequenceDiagram
    participant User
    participant UI as UI/CLI/API
    participant App as App Backend
    participant Ctx as Context Builder
    participant Model as LLM
    participant Tools as Tools/RAG/DB
    User->>UI: Input (text/code/image)
    UI->>App: Request + auth/session
    App->>Ctx: Build prompt/context
    Ctx->>Tools: Retrieve memory/docs/code (optional)
    Tools-->>Ctx: Relevant context
    Ctx->>Model: Prompt + tool schemas
    Model-->>App: Text or tool_call
    alt Tool call
        App->>Tools: Execute tool
        Tools-->>App: Observation
        App->>Model: Continue with observation
    end
    App-->>UI: Final response/stream
    UI-->>User: Output
```

### Key engineering insight
The model is one component. Product quality comes from context, tools, permissions, state, evals, and UX.

---

## 1.12 How Modern AI Applications Are Architected

```mermaid
flowchart TB
    subgraph Client
      UI[Web/CLI/IDE]
    end
    subgraph AppLayer[Application Layer]
      API[API/Session Service]
      ORCH[Orchestrator/Agent Runtime]
      CTX[Context Builder]
      POL[Auth/Policy/Permissions]
    end
    subgraph ModelLayer[Model Layer]
      LLM[Hosted or Local LLM]
      EMB[Embedding Model]
    end
    subgraph ToolLayer[Tools & Data]
      FS[Files/Git/Shell]
      MCP[MCP/External APIs]
      VDB[Vector Index]
      SQL[(PostgreSQL)]
      RDS[(Redis)]
    end
    subgraph Ops
      OBS[Logs/Traces/Metrics/Evals]
      Q[Queue/Workers]
    end

    UI --> API --> ORCH
    ORCH --> CTX
    ORCH --> POL
    CTX --> VDB
    CTX --> SQL
    ORCH --> LLM
    ORCH --> EMB
    ORCH --> FS
    ORCH --> MCP
    ORCH --> Q
    API --> RDS
    ORCH --> OBS
```

### Common layer responsibilities
- **UI/CLI**: collects input, shows stream/diffs/approvals.
- **Orchestrator**: agent loop, tool routing, retries, stop conditions.
- **Context builder**: picks the right instructions/history/docs/code.
- **Model layer**: generation/embeddings/reranking.
- **Tool/data layer**: real actions and source-of-truth data.
- **Ops**: observability, evals, queues, deployment.

### Product mapping (high-level)
- Claude Code: terminal UI + agent harness + Claude models + tools/MCP/skills/memory/permissions [V].
- Codex CLI: CLI + local agent harness + Responses API + tools/sandbox/approvals + AGENTS instructions [V/O].
- Gemini CLI: CLI package + core package (Gemini API/tool orchestration/memory discovery) [V].
- OpenCode: client/server + session/tool/permission/MCP/LSP system + model providers [O].
- ChatGPT/Gemini/Antigravity: product-specific UIs/surfaces over model+tool+context systems; internals partly proprietary [D].

---

## Part 1 Practical Exercise
Build a "chatbot -> tool-using mini-agent" mental model:
1. Write a function that answers from hardcoded text (chatbot).
2. Add a calculator tool (LLM app/tool use).
3. Add a loop that can call calculator multiple times until done (agent).

## Part 1 Interview Quick Check
- Explain the difference between LLM, LLM app, and AI agent.
- Why does a coding agent need permissions and sandboxing?
- What parts of an AI product are usually proprietary vs observable?
