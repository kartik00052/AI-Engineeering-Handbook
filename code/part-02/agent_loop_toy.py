# agent_loop_toy.py
# Shows the difference between a single LLM-style answer and a tool-using agent loop.
from dataclasses import dataclass

@dataclass
class ToolResult:
    name: str
    output: str

def fake_llm(messages):
    """Toy 'model': decides to use tool, then answers from observation."""
    last = messages[-1]["content"]
    if "tool_result" not in last.lower() and "failing" in last.lower():
        return {"type": "tool_call", "name": "run_tests", "args": {"target": "tests/test_calc.py"}}
    if "tool_result" in last.lower():
        return {"type": "final", "content": "The bug is in add(); it subtracts. Change `a-b` to `a+b`."}
    return {"type": "final", "content": "I need more info."}

def run_tests(target):
    return f"FAILED {target}::test_add - assert add(2,3)==5 got -1"

TOOLS = {"run_tests": run_tests}

def agent_loop(user_goal):
    messages = [{"role": "user", "content": user_goal}]
    for step in range(5):
        action = fake_llm(messages)
        print(f"step={step} action={action}")
        if action["type"] == "final":
            return action["content"]
        result = TOOLS[action["name"]](**action["args"])
        messages.append({"role": "tool", "content": f"tool_result name={action['name']} output={result}"})
    return "stopped: max steps"

if __name__ == "__main__":
    print(agent_loop("Find why tests are failing and suggest a fix."))
