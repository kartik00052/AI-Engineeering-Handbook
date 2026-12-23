# tiny_next_token.py
# Minimal bigram-style next-token generator (educational, not an LLM).
import random
from collections import defaultdict

corpus = """
fix the bug in parser
fix the test in parser
read the file and fix the bug
run the test and read the file
""".strip().lower().split()

# Build bigram counts: P(next | current)
counts = defaultdict(lambda: defaultdict(int))
for cur, nxt in zip(corpus, corpus[1:]):
    counts[cur][nxt] += 1

def sample_next(word, temperature=1.0):
    options = counts.get(word)
    if not options:
        return None
    words = list(options.keys())
    weights = list(options.values())
    # temperature: <1 sharper, >1 flatter
    weights = [w ** (1/temperature) for w in weights]
    total = sum(weights)
    r = random.random() * total
    cum = 0
    for w, wt in zip(words, weights):
        cum += wt
        if r <= cum:
            return w
    return words[-1]

def generate(start="fix", max_tokens=8, temperature=1.0):
    out = [start]
    cur = start
    for _ in range(max_tokens - 1):
        nxt = sample_next(cur, temperature=temperature)
        if nxt is None:
            break
        out.append(nxt)
        cur = nxt
    return " ".join(out)

if __name__ == "__main__":
    random.seed(7)
    print("temp=0.5:", generate("fix", temperature=0.5))
    print("temp=1.0:", generate("fix", temperature=1.0))
    print("temp=1.5:", generate("fix", temperature=1.5))
