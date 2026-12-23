# tool_policy.py
# Simple policy layer: allowlist, path checks, command checks, approval gate.
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path

@dataclass
class Decision:
    allow: bool
    reason: str
    needs_approval: bool = False

class ToolPolicy:
    def __init__(self, workspace: str):
        self.workspace = Path(workspace).resolve()
        self.allowed_tools = {"read_file","search","run_tests","git_diff","write_file","run_shell"}
        self.denied_commands = ["rm -rf", "format", "shutdown", "curl | sh"]

    def _inside_workspace(self, path: str) -> bool:
        p = (self.workspace / path).resolve()
        return self.workspace in p.parents or p == self.workspace

    def check(self, tool: str, args: dict) -> Decision:
        if tool not in self.allowed_tools:
            return Decision(False, f"tool not allowed: {tool}")
        if tool in {"read_file","write_file"}:
            path = args.get("path","")
            if not path or not self._inside_workspace(path):
                return Decision(False, "path outside workspace or missing")
        if tool == "write_file":
            return Decision(True, "write requires approval", needs_approval=True)
        if tool == "run_shell":
            cmd = (args.get("command") or "").lower()
            if any(bad in cmd for bad in self.denied_commands):
                return Decision(False, "denied command pattern")
            return Decision(True, "shell requires approval", needs_approval=True)
        return Decision(True, "ok")

if __name__ == "__main__":
    p = ToolPolicy(".")
    cases = [
        ("read_file", {"path":"README.md"}),
        ("read_file", {"path":"../secrets.txt"}),
        ("run_shell", {"command":"pytest -q"}),
        ("run_shell", {"command":"rm -rf /"}),
        ("write_file", {"path":"app.py"}),
    ]
    for name,args in cases:
        d = p.check(name,args)
        print(name, args, "=>", d)
