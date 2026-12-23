# tool_call_loop.py
# Toy function-calling loop: model emits tool_call, app executes, model gets observation.
import json

TOOLS = {
    "get_weather": {
        "schema": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]},
        "fn": lambda city: {"city": city, "temp_c": 31, "condition": "sunny"},
    }
}

def fake_model(messages):
    last = messages[-1]["content"]
    if "tool_result" not in last:
        return {"type": "tool_call", "name": "get_weather", "arguments": {"city": "Chennai"}}
    obs = json.loads(last.split("tool_result:", 1)[1])
    return {"type": "final", "content": f"It is {obs['temp_c']}C and {obs['condition']} in {obs['city']}."}

def run_agent(user_msg):
    messages = [{"role": "user", "content": user_msg}]
    for step in range(5):
        action = fake_model(messages)
        print("step", step, "->", action["type"])
        if action["type"] == "final":
            return action["content"]
        name = action["name"]; args = action["arguments"]
        # validate args minimally against schema
        required = TOOLS[name]["schema"]["required"]
        missing = [k for k in required if k not in args]
        if missing:
            raise ValueError(f"missing args: {missing}")
        result = TOOLS[name]["fn"](**args)
        messages.append({"role": "assistant", "content": json.dumps(action)})
        messages.append({"role": "user", "content": "tool_result:" + json.dumps(result)})
    raise RuntimeError("max steps exceeded")

if __name__ == "__main__":
    print(run_agent("What's the weather in Chennai?"))
