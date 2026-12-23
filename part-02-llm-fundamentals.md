# Part 2 — LLM Fundamentals and Internal Working

> This chapter teaches the mechanics behind LLM-based products. Use the same evidence labels: **[V] Verified**, **[O] Open-source**, **[D] Documented**, **[I] Inference**.

## 2.0 Learning map
```mermaid
flowchart TD
    A[Neural nets] --> B[Training vs inference]
    B --> C[Tokenization/Embeddings]
    C --> D[Attention/Transformer]
    D --> E[Decoding & context]
    E --> F[Limitations & product implications]
```

## 2.1 Neural Networks

### What is it?
A neural network is a function made of layers of weighted sums + nonlinearities that learns parameters from data.

### Why introduced / problem solved
Linear rules cannot model complex patterns (language, code, images). Neural nets learn nonlinear mappings.

### Simple English
It’s a stack of tunable knobs (weights). Training adjusts knobs so outputs become less wrong.

### Analogy
Like mixing audio with many sliders: each slider changes the final sound; training finds good slider positions.

### Internal working
1. Multiply inputs by weights.
2. Add bias.
3. Apply activation (ReLU/tanh/etc.).
4. Pass to next layer.
5. Compute loss and adjust weights.

### Diagram
```mermaid
flowchart LR
    X1((x1)) --> H1((h1))
    X2((x2)) --> H1
    X1 --> H2((h2))
    X2 --> H2
    H1 --> Y((y))
    H2 --> Y
```

### Python implementation (single neuron)
```python
# neuron.py
import math

def sigmoid(z): return 1/(1+math.exp(-z))

x = [2.0, 3.0]      # inputs
w = [0.4, -0.2]     # weights
b = 0.1             # bias
z = sum(xi*wi for xi,wi in zip(x,w)) + b
y = sigmoid(z)
print({"z": round(z,4), "y": round(y,4)})
```

### Line-by-line
- `z` is weighted sum + bias.
- `sigmoid` squashes to 0..1 (useful for binary probability).

### Input/output
`{'z': 0.3, 'y': 0.5744}` (approx)

### Common mistakes
- Forgetting bias.
- Using no nonlinearity in hidden layers (network collapses to linear model).

### Production considerations
- Numerical stability, vectorization (PyTorch), monitoring drift.

### Product fit
- LLMs in Claude/Codex/Gemini/OpenCode-backed systems are large neural networks [D/V].

### Interview Qs
- Why do we need activation functions?
- What do weights represent?

---

## 2.2 Layers, Weights, Biases

- **Weight**: importance/strength of an input connection.
- **Bias**: default offset.
- **Layer**: group of neurons transforming representation.

```python
# layer_forward.py
def dense_forward(x, W, b):
    # x: [in], W: [out][in], b: [out]
    return [sum(wij*xj for wij,xj in zip(row,x)) + bi for row,bi in zip(W,b)]

x=[1.0,2.0]
W=[[0.1,0.2],[0.0,-1.0],[3.0,0.5]]
b=[0.0,0.1,-1.0]
print(dense_forward(x,W,b))
```
Output: `[0.5, -1.9, 3.0]`

Mistake: shape mismatches. Production: use tensor libs and shape assertions.

---

## 2.3 Forward Propagation and Backpropagation

### What is it?
- **Forward pass**: compute prediction from input.
- **Backpropagation**: compute gradients of loss w.r.t. each parameter using chain rule.

### Why / problem solved
We need a systematic way to know how each weight contributed to error.

### Simple analogy
Forward pass is baking a cake and tasting it. Backprop is tracing which ingredient amount caused the bad taste.

### Internal working
1. Forward: `x -> y_hat`.
2. Loss: `L(y_hat, y)`.
3. Backward: `dL/dw` via chain rule from output to inputs.
4. Update: `w = w - lr*dL/dw`.

### Diagram
```mermaid
flowchart LR
    X[Input] --> F[Forward Pass]
    F --> Yh[Prediction]
    Yh --> L[Loss]
    L --> B[Backprop Gradients]
    B --> U[Update Weights]
    U --> F
```

### Python implementation (tiny autograd-by-hand)
```python
# backprop_tiny.py
# model: y_hat = w*x + b, loss = (y_hat-y)^2
x,y=3.0,7.0
w,b=0.0,0.0
lr=0.01
for step in range(200):
    y_hat = w*x+b
    loss = (y_hat-y)**2
    dloss_dyhat = 2*(y_hat-y)
    dyhat_dw = x
    dyhat_db = 1.0
    w -= lr * dloss_dyhat * dyhat_dw
    b -= lr * dloss_dyhat * dyhat_db
print(round(w,3), round(b,3), round((w*x+b),3))
```
Output approx: `2.1 0.7 7.0` (one valid local solution family; with one point many (w,b) fit).

### Common mistakes
- Learning rate too high (diverges) or too low (slow).
- Not normalizing/standardizing features when needed.

### Production considerations
- Real LLM training uses distributed GPUs, mixed precision, checkpointing.

### Product fit
- Training happens before model release; coding agents mainly use **inference** [I].

---

## 2.4 Gradient Descent

### What is it?
Optimization algorithm that updates parameters in the direction that reduces loss.

### Variants
- Batch GD, SGD, mini-batch SGD (most common), Adam/AdamW (common in DL).

### Math
`θ_{t+1} = θ_t - η * ∇_θ L(θ_t)`

### Intuition
Walk downhill on an error landscape in small steps.

### Pitfalls
- Local minima/saddle points (less severe in high dims than beginners think), noisy gradients, bad LR.

### Interview Qs
- Difference between SGD and Adam?
- Why mini-batches?

---

## 2.5 Training vs Inference

| Aspect | Training | Inference |
|---|---|---|
| Goal | Learn weights | Use weights to produce output |
| Data | Large datasets | User prompt/context |
| Compute | Very high (GPUs/TPUs) | Lower per request, but latency-sensitive |
| Changes weights? | Yes | No (unless fine-tuning) |
| Product relevance | Model providers/research | ChatGPT/Claude/Codex/Gemini/OpenCode runtime |

### Diagram
```mermaid
flowchart LR
    D[Huge dataset] --> TR[Training] --> MW[Model Weights]
    P[Prompt + Context] --> INF[Inference using weights] --> OUT[Tokens/Answer]
    MW --> INF
```

### Real-world relevance
- When you use Claude Code or Codex, you are doing inference-time tool-augmented workflows [V/O/D].
- Fine-tuning changes model weights (separate lifecycle).

---

## 2.6 Tokenization

### What is it?
Converting text into tokens (subword units) and token IDs.

### Why
Models operate on numbers, not raw strings. Subwords balance vocabulary size and coverage.

### Simple analogy
Like splitting words into Lego pieces: common words are one piece, rare words are built from pieces.

### Internal working
1. Text normalized.
2. Tokenizer splits into subwords/bytes.
3. Maps tokens to integer IDs.
4. Model processes IDs.

### Python demo (character-tokenizer for learning)
```python
# tokenize_demo.py
text = "Fix bug #2"
vocab = sorted(set(text))
stoi = {ch:i for i,ch in enumerate(vocab)}
itos = {i:ch for ch,i in stoi.items()}
ids = [stoi[c] for c in text]
decoded = "".join(itos[i] for i in ids)
print(ids)
print(decoded)
```

### Real-world note
Production LLMs use BPE/SentencePiece/tiktoken-like tokenizers; token boundaries may not match words.

### Common mistakes
- Assuming 1 word = 1 token.
- Ignoring token cost/limits.

### Product fit
- Prompt/context budgets in Claude Code/Codex/Gemini CLI/OpenCode all depend on token limits [V/O/D].

---

## 2.7 Vocabulary and Token IDs

- **Vocabulary**: all tokens known to tokenizer/model.
- **Token ID**: integer index into vocabulary/embedding table.

```mermaid
flowchart LR
    T["'hello'"] --> ID["ID 1532"] --> E["Embedding row 1532"]
```

If text contains unknown patterns, subword/byte fallback represents it (tokenizer-dependent).

---

## 2.8 Embeddings

### What is it?
An embedding maps a token/text chunk to a dense vector of numbers capturing semantic/syntactic relationships.

### Why
Neural nets need numeric vectors; vectors let similar meanings be nearby.

### Analogy
GPS coordinates for meaning: similar places are close.

### Internal working
- Token ID selects row from embedding matrix `E[vocab_size, d_model]`.
- During training, embeddings learn useful geometry.

### Python demo
```python
# embedding_lookup.py
import math
E = {  # toy 3D embeddings
  "king":[0.9,0.8,0.1], "queen":[0.9,0.7,0.9],
  "man":[0.2,0.8,0.1],  "woman":[0.2,0.7,0.9]
}
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def norm(a): return math.sqrt(dot(a,a))
def cos(a,b): return dot(a,b)/(norm(a)*norm(b))
print(round(cos(E["king"],E["queen"]),4))
print(round(cos(E["king"],E["man"]),4))
```

### Common mistakes
- Assuming embeddings are symbolic "truth."
- Using wrong embedding model for domain/code.

### Product fit
- RAG/code search systems use embeddings [I/V-general technique].
- Not all studied products disclose their retrieval embedding choices.

---

## 2.9 Vector Representations

A vector is a list of numbers. Distances/similarity measure relatedness.

- **Cosine similarity**: angle-based (common for text embeddings).
- **Dot product**: magnitude + angle.
- **Euclidean distance**: straight-line distance.

```python
# similarity.py
import math
def cosine(a,b):
    return sum(x*y for x,y in zip(a,b))/(math.sqrt(sum(x*x for x in a))*math.sqrt(sum(y*y for y in b)))
print(round(cosine([1,2,3],[1,2,4]),4))
```

---

## 2.10 Positional Encoding

### What is it?
Information added to token embeddings so transformer knows token order.

### Why
Self-attention by itself treats tokens as a set; order matters ("dog bites man" != "man bites dog").

### Simple analogy
Giving each word a seat number in a sentence.

### Internal working
- Original transformer: sinusoidal functions of position.
- Modern LLMs often use learned or rotary/relative position schemes (RoPE etc., model-specific).

### Tiny intuition demo
```python
# position_demo.py
import math
def sinusoidal(pos, d_model=4):
    return [math.sin(pos/(10000**(2*i/d_model))) if i%2==0 else math.cos(pos/(10000**(2*(i-1)/d_model))) for i in range(d_model)]
print([round(v,3) for v in sinusoidal(0)])
print([round(v,3) for v in sinusoidal(1)])
```

### Product fit
- All transformer LLMs use some positional mechanism; exact method is model-specific [D/I].

---

## 2.11 Attention Mechanism

### What is it?
A mechanism that lets each token weigh other tokens when building its representation.

### Why / problem solved
Long-range dependencies: "it" may refer to a noun far away; a function call depends on earlier definitions.

### Simple analogy
When answering an exam question, you look back at the most relevant lines in the passage.

### Internal working
For each token create Query (Q), Key (K), Value (V). Attention score = similarity(Q,K); output = weighted sum of V.

### Math
`Attention(Q,K,V)=softmax(QK^T / sqrt(d_k)) V`

### Diagram
```mermaid
flowchart LR
    Q[Query] --> S["Score QK^T/sqrt(d)"]
    K[Key] --> S
    S --> W[Softmax weights]
    V[Value] --> O[Weighted sum]
    W --> O
```

---

## 2.12 Self-Attention

Self-attention means Q,K,V come from the same sequence.

### Tiny implementation
Full source: `code/part-02/self_attention_tiny.py` (identical to the snippet below).
```python
# self_attention_tiny.py
import math

def softmax(xs):
    m = max(xs)
    exps = [math.exp(x - m) for x in xs]
    s = sum(exps)
    return [e / s for e in exps]

# Toy Q,K,V (already projected) for tokens: ["fix", "the", "bug"]
Q = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]
K = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]
V = [[1.0, 0.0], [0.0, 1.0], [1.0, 2.0]]
labels = ["fix", "the", "bug"]
scale = math.sqrt(len(Q[0]))

for i, q in enumerate(Q):
    scores = [sum(q[d] * K[j][d] for d in range(len(q))) / scale for j in range(len(K))]
    weights = softmax(scores)
    out = [sum(weights[j] * V[j][d] for j in range(len(V))) for d in range(len(V[0]))]
    print(labels[i])
    print("  scores :", [round(x, 4) for x in scores])
    print("  weights:", [round(x, 4) for x in weights])
    print("  output :", [round(x, 4) for x in out])
```

### Input/output meaning
Each token gets a new vector mixing information from tokens it attends to.

### Common mistakes
- Thinking attention "understands" symbolically; it's learned weighted routing.
- Ignoring causal masking in decoder-only LLMs.

---

## 2.13 Multi-Head Attention

### What is it?
Run several attention heads in parallel, each learning different relations, then concatenate/project.

### Why
One head may track syntax, another coreference, another code indentation patterns (learned, not hardcoded).

```mermaid
flowchart LR
    X[Input] --> H1[Head 1]
    X --> H2[Head 2]
    X --> Hn[Head n]
    H1 --> C[Concat]
    H2 --> C
    Hn --> C
    C --> P[Linear Projection]
```

---

## 2.14 Transformer Architecture

### What is it?
A neural architecture built around attention + feed-forward layers + residual + normalization.

### Why
Highly parallelizable, handles long-range dependencies better than classic RNNs.

### Core block (decoder-style)
1. Input embeddings + positions
2. Masked self-attention
3. Add & norm
4. Feed-forward
5. Add & norm
6. Repeat N times
7. Linear head to vocabulary logits

```mermaid
flowchart TB
    I[Token Embeddings + Positional Info] --> A[Masked Multi-Head Self-Attention]
    A --> N1[Add & Norm]
    N1 --> F[Feed Forward Network]
    F --> N2[Add & Norm]
    N2 -->|repeat N-1 more layers| A
    N2 --> HEAD[Linear head: vocabulary logits]
    HEAD --> P[Softmax: token probabilities]
```

---

## 2.15 Encoder and Decoder

| Type | Reads | Produces | Example use |
|---|---|---|---|
| Encoder | full input | contextual representations | embeddings/classification |
| Decoder | previous tokens | next token | text/code generation |
| Encoder-Decoder | input via encoder | output via decoder | translation/some seq2seq |

---

## 2.16 Decoder-Only Transformers

Most modern chat/code LLMs use decoder-only architecture:
- Causal mask: token can attend to past tokens, not future.
- Trained for next-token prediction.
- Good fit for generation and instruction following.

Product relevance: GPT/Claude/Gemini families are transformer-based LLMs; exact architectures are proprietary/model-card specific [D].

---

## 2.17 Feed-Forward Networks (FFN/MLP)

Inside each transformer block, FFN applies per-token nonlinear transformation.

Typical form: `FFN(x)=W2 * activation(W1*x + b1) + b2`

Role: mixes features within a token representation after attention mixed info across tokens.

---

## 2.18 Residual Connections

`output = Layer(x) + x`

### Why
Helps gradient flow in deep networks; lets layers learn refinements instead of full remapping.

Analogy: editing a draft with tracked changes instead of rewriting from scratch.

---

## 2.19 Layer Normalization

Normalizes activations to stabilize training.

Simple intuition: keep values in a manageable range so optimization behaves better.

---

## 2.20 Pretraining

### What
Train on massive text/code data with self-supervised objective (next-token prediction).

### Why
Learns grammar, facts patterns, code patterns, reasoning heuristics, world/text structure.

### Cost
Very expensive compute/data pipeline; done by model providers.

---

## 2.21 Fine-Tuning

### What
Further train pretrained model on narrower data for style/task/domain.

### Examples
- Code instruction fine-tuning.
- Company-specific support tone.

### Risk
Can overfit or forget; needs evals.

---

## 2.22 Instruction Tuning

Fine-tuning on instruction-response pairs so model follows user/developer instructions better.

Example pair: instruction "Summarize in 3 bullets" + good response.

---

## 2.23 RLHF and Preference Optimization

### What
Use human preference signals (or AI feedback variants) to align outputs with helpfulness/safety/style preferences.

### Simplified flow
1. Collect model outputs.
2. Humans rank/prefer better ones.
3. Train reward/preference model or optimize policy directly (method-dependent).
4. Produce model that better matches preferred behavior.

### Product relevance
Major assistant models use post-training alignment techniques; exact pipelines are proprietary [D].

---

## 2.24 Quantization

### What
Represent weights/activations with lower precision (e.g., 16-bit -> 8/4-bit).

### Why
Reduces memory and can improve local inference speed/feasibility.

### Tradeoff
Potential quality loss; depends on method/model/task.

```python
# quantize_demo.py
# naive symmetric int8 quantization demo
vals = [0.12, -0.08, 0.5, -0.44]
scale = max(abs(v) for v in vals)/127
q = [int(round(v/scale)) for v in vals]
deq = [round(i*scale,4) for i in q]
print(scale)
print(q)
print(deq)
```

Scope note: this is naive symmetric **per-tensor int8** quantization on a toy list. Production quantization distinguishes **weight-only vs weight+activation** quantization and **per-tensor vs per-channel/per-group** scales; real toolchains such as bitsandbytes, GPTQ, AWQ, and GGUF add calibration, outlier handling, and weight packing.

### Product fit
- Local serving (Ollama/vLLM ecosystems) commonly uses quantized models [D/I].
- Proprietary hosted providers may optimize internally; details not public.

---

## 2.25 Model Inference

### What
Runtime process of generating output from a trained model.

### Steps
1. Receive prompt.
2. Tokenize.
3. Prefill (process prompt).
4. Decode tokens one-by-one (or in batches/speculatively).
5. Stop on stop token/max tokens/tool call condition.

### Metrics
- TTFT (time to first token)
- TPS (tokens/sec)
- Latency, cost, throughput

---

## 2.26 KV Cache

### What
Cache Key/Value tensors from previous tokens during autoregressive decoding.

### Why
Without cache, model recomputes attention over all past tokens repeatedly; KV cache avoids redundant work.

### Analogy
Keeping your notes open while writing next sentence instead of rereading the whole book every word.

### Impact
Major speed/memory tradeoff in inference.

---

## 2.27 Temperature, Top-k, Top-p

| Control | What it does | Low value effect | High value effect |
|---|---|---|---|
| Temperature | scales logits before softmax | focused; `-> 0` is greedy argmax | diverse/creative/risky |
| Top-k | sample from k best tokens | safer/narrow | more varied |
| Top-p (nucleus) | sample from smallest set with cumulative prob p | focused | diverse |

```python
# sampling_demo.py (temperature + top-k + top-p, with greedy guard)
import random, math

logits = {"Paris": 2.0, "Lyon": 1.0, "Rome": 0.2}

def softmax(scaled):
    m = max(scaled.values())
    exps = {k: math.exp(v - m) for k, v in scaled.items()}
    s = sum(exps.values())
    return {k: v / s for k, v in exps.items()}

def sample(logits, temperature=1.0, top_k=None, top_p=None):
    if temperature <= 0:
        return max(logits, key=logits.get)
    scaled = {k: v / temperature for k, v in logits.items()}
    probs = softmax(scaled)
    items = sorted(probs.items(), key=lambda kv: kv[1], reverse=True)
    if top_k is not None:
        items = items[:top_k]
    if top_p is not None:
        cut, cum = [], 0.0
        for k, p in items:
            cut.append((k, p))
            cum += p
            if cum >= top_p:
                break
        items = cut
    total = sum(p for _, p in items)
    r, cum = random.random(), 0.0
    for k, p in items:
        cum += p / total
        if r <= cum:
            return k
    return items[-1][0]

print("greedy:", sample(logits, temperature=0))
print("temp=0.2:", sample(logits, temperature=0.2))
print("top_k=2:", sample(logits, temperature=1.0, top_k=2))
print("top_p=0.9:", sample(logits, temperature=1.0, top_p=0.9))
```

Note: `temperature <= 0` is handled as exact greedy argmax (avoiding division by zero). Real APIs may apply top-k/top-p before or after temperature and enforce additional constraints; check your provider's docs. Production tip: use low temperature for tool-calling/code edits; higher for brainstorming.

---

## 2.28 Context Windows

### What
Maximum tokens model can consider for input+output (model-specific).

### Why it matters
Too much context -> truncation/cost/latency. Too little -> missing facts.

### Product relevance
- Claude Code manages context via compaction, CLAUDE.md, skills loading, subagents [V].
- Codex includes instructions/tools/history in the prompt; thread/session continuity and context-window management are part of the harness [V/D].
- Gemini CLI (and its successor Antigravity CLI for unpaid/Google One users as of June 18th, 2026) has compression/memory/context systems [V/O].
- OpenCode has compaction/instruction sources/session history [O].

---

## 2.29 Hallucinations

### What
Confident but incorrect or unsupported output.

### Why happens
Model predicts plausible tokens, not verified truth; missing/ambiguous context; weak grounding.

### Mitigations
- RAG/tools for grounding
- "I don't know"/abstain instructions
- citations/verification
- tests for code
- structured outputs and validators

---

## 2.30 Model Limitations

- Knowledge cutoff / stale info
- Context window limits
- Arithmetic/logic mistakes possible
- Prompt injection/tool abuse susceptibility
- Non-determinism (depending settings)
- Biases from training data
- No true execution environment unless tools provided

### Production implications for coding agents
- Always pair model with tools (read/test/lint), permissions, and verification loops [V/O/D].

---

## 2.31 End-to-End: Raw Text to Generated Response

```mermaid
sequenceDiagram
    participant U as User
    participant Tok as Tokenizer
    participant Emb as Embedding
    participant Tr as Transformer
    participant Dec as Decoder/Sampler
    U->>Tok: "Fix the bug"
    Tok->>Emb: token IDs
    Emb->>Tr: vectors (+ position)
    Tr->>Dec: logits for next token
    loop autoregressive
        Dec->>Tr: append chosen token
        Tr->>Dec: next logits
    end
    Dec-->>U: generated text/tool call
```

### Python mini "pipeline" (conceptual simulation)
```python
# llm_pipeline_toy.py
def tokenize(s): return s.lower().split()
def embed(tokens): return [[len(t)] for t in tokens]          # toy embedding
def transformer(embs): return {"next_token_logits": {"fix":2.0,"bug":1.2,"please":0.1}}
def decode(logits): return max(logits, key=logits.get)
text="Fix the bug"
ids=tokenize(text)
vecs=embed(ids)
out=transformer(vecs)
print(decode(out["next_token_logits"]))
```
This is not a real LLM; it teaches the interfaces.

---

## Part 2 Practical Exercises
1. Modify `self_attention_tiny.py` to add a 4th token and observe weight changes.
2. Implement a tiny bigram "language model" from a text file.
3. Measure token counts for the same prompt with different tokenizers (tiktoken/sentencepiece) and compare.
4. Run a local model via Ollama and compare temperature 0 vs 1 outputs for the same coding prompt.

## Part 2 Common Production Mistakes
- Treating prompt text as unlimited.
- No token/cost logging.
- No deterministic settings for tool-calling paths.
- Assuming model output is safe to execute.

## Part 2 Interview Questions
- Explain transformer inference from prompt to token.
- Why does KV cache speed decoding?
- What causes hallucinations and how do you mitigate them in RAG/coding agents?
- Difference between pretraining, fine-tuning, instruction tuning, and RLHF?
- Why is context engineering as important as model choice?

## References (Part 2)
- Anthropic Claude Code docs (context/model/tool behavior): https://code.claude.com/docs/en/how-claude-code-works [V]
- OpenAI Codex agent loop: https://openai.com/index/unrolling-the-codex-agent-loop/ [V]
- Gemini CLI architecture: https://google-gemini.github.io/gemini-cli/docs/architecture.html [V]
- OpenCode repo: https://github.com/anomalyco/opencode [O]
- Attention paper: "Attention Is All You Need" (Vaswani et al., 2017) [V]
- Tokenization/model docs (provider-specific): OpenAI/Anthropic/Google model docs [D]
