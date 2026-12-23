# agent_from_scratch.py
# Complete small agent from scratch (no external LLM/API): plan -> tool calls -> observe -> verify.
from __future__ import annotations
import json, subprocess, sys, os, shutil
from dataclasses import dataclass, field
from typing import Any, Callable, Literal

State = Literal["PLAN","SELECT_TOOL","ACT","OBSERVE","REFLECT","DONE","FAILED"]

@dataclass
class ToolResult:
    ok: bool
    name: str
    data: Any = None
    error: str | None = None

@dataclass
class AgentState:
    goal: str
    messages: list[dict] = field(default_factory=list)
    state: State = "PLAN"
    step: int = 0
    max_steps: int = 8
    retries: dict[str, int] = field(default_factory=dict)
    observations: list[ToolResult] = field(default_factory=list)
    plan: list[str] = field(default_factory=list)

class ToolRegistry:
    def __init__(self):
        self.schemas = {}
        self.funcs: dict[str, Callable[..., Any]] = {}
    def register(self, name, description, schema, fn):
        self.schemas[name] = {"name": name, "description": description, "input_schema": schema}
        self.funcs[name] = fn
    def execute(self, name, args) -> ToolResult:
        if name not in self.funcs:
            return ToolResult(False, name, error=f"unknown tool: {name}")
        required = self.schemas[name]["input_schema"].get("required", [])
        missing = [k for k in required if k not in args]
        if missing:
            return ToolResult(False, name, error=f"missing args: {missing}")
        try:
            return ToolResult(True, name, data=self.funcs[name](**args))
        except Exception as e:
            return ToolResult(False, name, error=str(e))

# ---- tools ----

def _safe_path(workdir: str, path: str) -> str:
    root = os.path.realpath(workdir)
    full = os.path.realpath(os.path.join(root, path))
    if os.path.commonpath([root, full]) != root:
        raise ValueError(f"path outside workspace: {path}")
    return full

def make_tools(workdir: str):
    reg = ToolRegistry()
    reg.register("read_file", "Read a UTF-8 text file", {
        "type":"object","properties":{"path":{"type":"string"}},"required":["path"]},
        lambda path: open(_safe_path(workdir, path), "r", encoding="utf-8").read())
    reg.register("write_file", "Write UTF-8 text file", {
        "type":"object","properties":{"path":{"type":"string"},"content":{"type":"string"}},"required":["path","content"]},
        lambda path, content: (open(_safe_path(workdir, path), "w", encoding="utf-8").write(content), f"wrote {path}")[-1])
    reg.register("run_tests", "Run pytest-like unittest for target file", {
        "type":"object","properties":{"target":{"type":"string"}},"required":["target"]},
        lambda target: _run_tests(workdir, target))
    reg.register("list_files", "List files in workdir", {"type":"object","properties":{},"required":[]},
        lambda: sorted(os.listdir(workdir)))
    return reg

def _run_tests(workdir, target):
    # simple deterministic test runner for demo (no pytest dependency); honors target
    safe = _safe_path(workdir, target)
    module = os.path.splitext(os.path.basename(safe))[0]
    env = dict(os.environ, PYTHONPATH=workdir)
    cmd = [sys.executable, "-c",
           f"import importlib, {module}; importlib.reload({module}); "
           f"{module}.test_add(); print('PASS')"]
    p = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, env=env)
    return {"returncode": p.returncode, "stdout": p.stdout.strip(), "stderr": p.stderr.strip()}

# ---- fake model (deterministic policy) ----

def fake_model(state: AgentState) -> dict:
    # Produces next action based on observations (simulates LLM reasoning + tool choice)
    obs = state.observations[-1].data if state.observations else None
    last_tool = state.observations[-1].name if state.observations else None
    if state.state == "PLAN":
        return {"type":"plan","steps":["list files","read calc.py","run tests","fix bug","run tests again","finish"]}
    if not state.observations:
        return {"type":"tool_call","name":"list_files","args":{}}
    if last_tool == "list_files":
        return {"type":"tool_call","name":"read_file","args":{"path":"calc.py"}}
    if last_tool == "read_file":
        return {"type":"tool_call","name":"run_tests","args":{"target":"test_calc.py"}}
    if last_tool == "run_tests" and isinstance(obs, dict) and obs.get("returncode") != 0:
        # propose fix
        bad = "def add(a, b):\n    return a - b  # bug\n"
        good = "def add(a, b):\n    return a + b\n"
        content = open(os.path.join(state.messages[0]["workdir"], "calc.py"), encoding="utf-8-sig").read()
        if bad.strip() in content or "a - b" in content:
            fixed = content.replace("a - b", "a + b")
            return {"type":"tool_call","name":"write_file","args":{"path":"calc.py","content":fixed}}
        return {"type":"final","content":"Could not locate bug."}
    if last_tool == "write_file":
        return {"type":"tool_call","name":"run_tests","args":{"target":"test_calc.py"}}
    if last_tool == "run_tests" and isinstance(obs, dict) and obs.get("returncode") == 0:
        return {"type":"final","content":"Fixed calc.py (a-b -> a+b). Tests pass."}
    return {"type":"final","content":"No further action."}

# ---- agent loop ----

def needs_human_approval(action: dict) -> bool:
    return action.get("type") == "tool_call" and action["name"] in {"write_file", "run_shell"}

def agent_loop(goal: str, workdir: str, auto_approve=False) -> AgentState:
    reg = make_tools(workdir)
    state = AgentState(goal=goal)
    state.messages.append({"role":"user","content":goal, "workdir":workdir})
    trace = []
    while state.step < state.max_steps:
        state.step += 1
        action = fake_model(state)
        trace.append({"step":state.step, "state":state.state, "action":action})
        print(f"\nSTEP {state.step} state={state.state} action={action['type']} {action.get('name','')}")
        if action["type"] == "plan":
            state.plan = action["steps"]; state.state = "SELECT_TOOL"; continue
        if action["type"] == "final":
            state.state = "DONE"; state.messages.append({"role":"assistant","content":action["content"]})
            print("FINAL:", action["content"]); return state
        if action["type"] == "tool_call":
            state.state = "ACT"
            if needs_human_approval(action) and not auto_approve:
                ans = input(f"Approve {action['name']} {action['args'].get('path','')}? [y/N]: ").strip().lower()
                if ans != "y":
                    state.observations.append(ToolResult(False, action["name"], error="user denied"))
                    state.state = "REFLECT"; continue
            result = reg.execute(action["name"], action["args"])
            if not result.ok:
                key = action["name"]
                state.retries[key] = state.retries.get(key, 0) + 1
                print("  TOOL ERROR:", result.error, "retry_count=", state.retries[key])
                if state.retries[key] >= 2:
                    state.state = "FAILED"; print("FAILED: repeated tool error"); return state
            else:
                print("  TOOL OK:", repr(result.data)[:160])
            state.observations.append(result)
            state.state = "OBSERVE"
            # reflect/route
            if result.ok and action["name"] == "run_tests" and isinstance(result.data, dict) and result.data.get("returncode") == 0 and any(o.name=="write_file" and o.ok for o in state.observations):
                state.state = "REFLECT"  # will produce final next
            else:
                state.state = "SELECT_TOOL"
            continue
        state.state = "FAILED"; print("Unknown action"); return state
    state.state = "FAILED"; print("FAILED: max steps reached (infinite-loop prevention)")
    return state

if __name__ == "__main__":
    base = os.path.dirname(__file__)
    work = os.path.join(base, "_work_calc")
    if os.path.exists(work): shutil.rmtree(work)
    os.makedirs(work)
    shutil.copy(os.path.join(base, "sample_project_calc.py"), os.path.join(work, "calc.py"))
    shutil.copy(os.path.join(base, "sample_project_test_calc.py"), os.path.join(work, "test_calc.py"))
    final = agent_loop("Fix the failing add() bug and verify tests.", work, auto_approve=True)
    print("\nSTATE=", final.state, "steps=", final.step)
