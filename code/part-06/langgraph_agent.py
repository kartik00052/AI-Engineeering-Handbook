# langgraph_agent.py
# Runnable LangGraph demo: planner -> coder -> tester with conditional routing + checkpointing.
from __future__ import annotations
from typing import TypedDict, Literal
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

class State(TypedDict):
    goal: str
    plan: list[str]
    code: str
    test_output: str
    passed: bool
    attempts: int

def planner(state: State):
    return {"plan": ["write add()", "run tests", "fix if needed"], "attempts": state.get("attempts", 0)}

def coder(state: State):
    # attempt 1: buggy, attempt 2+: fixed
    attempts = state.get("attempts", 0) + 1
    if attempts == 1:
        code = "def add(a,b):\n    return a-b  # bug\n"
    else:
        code = "def add(a,b):\n    return a+b\n"
    return {"code": code, "attempts": attempts}

def tester(state: State):
    ns = {}
    exec(state["code"], ns, ns)  # demo only; sandbox in production
    try:
        assert ns["add"](2, 3) == 5
        return {"test_output": "PASS", "passed": True}
    except Exception as e:
        return {"test_output": f"FAIL: {e}", "passed": False}

def route_after_test(state: State) -> Literal["coder", "end"]:
    if state["passed"] or state["attempts"] >= 3:
        return "end"
    return "coder"

def build_graph():
    g = StateGraph(State)
    g.add_node("planner", planner)
    g.add_node("coder", coder)
    g.add_node("tester", tester)
    g.add_edge(START, "planner")
    g.add_edge("planner", "coder")
    g.add_edge("coder", "tester")
    g.add_conditional_edges("tester", route_after_test, {"coder": "coder", "end": END})
    return g.compile(checkpointer=MemorySaver())

if __name__ == "__main__":
    app = build_graph()
    config = {"configurable": {"thread_id": "demo-1"}}
    final = app.invoke({"goal": "Create add() that passes test"}, config=config)
    print("passed=", final["passed"])
    print("attempts=", final["attempts"])
    print("test_output=", final["test_output"])
    print("code=\n" + final["code"])
    # show checkpointed state
    snap = app.get_state(config)
    print("checkpoint next=", snap.next)
