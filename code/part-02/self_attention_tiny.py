# self_attention_tiny.py
# Tiny self-attention over 3 tokens with 2D vectors.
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
