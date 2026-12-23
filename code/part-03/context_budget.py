# context_budget.py
# Simple context budgeting/prioritization demo (char/4 token heuristic).

def est_tokens(text):
    return max(1, len(text) // 4)

def build_context(system, developer, history, docs, user, max_tokens=220):
    # Priority: system > developer > user > recent history > docs
    sections = [
        ("system", system, True),
        ("developer", developer, True),
        ("user", user, True),
    ]
    # keep most recent history first
    for i, msg in enumerate(reversed(history)):
        sections.append((f"history[-{i+1}]", msg, False))
    for i, doc in enumerate(docs):
        sections.append((f"doc[{i}]", doc, False))

    chosen = []
    used = 0
    for name, text, required in sections:
        t = est_tokens(text)
        if used + t <= max_tokens:
            chosen.append((name, text, t))
            used += t
        elif required:
            # in real systems: compress required section or fail safely
            chosen.append((name, "[TRUNCATED] " + text[:40], est_tokens(text[:40])))
            used += est_tokens(text[:40])
        # else drop optional section
    return chosen, used

if __name__ == "__main__":
    system = "You are a coding agent. Follow safety rules."
    developer = "Use tools. Return concise diffs."
    history = ["user: fix login", "assistant: inspected auth.py", "tool: tests failed"]
    docs = ["README: run pytest", "Long design doc " * 30]
    user = "Fix failing login test"
    chosen, used = build_context(system, developer, history, docs, user)
    for name, text, t in chosen:
        print(f"{name:12} tokens={t:3}  {text[:60]}")
    print("total_tokens=", used)
