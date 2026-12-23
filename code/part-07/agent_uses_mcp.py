# agent_uses_mcp.py
# Agent discovers MCP tools and uses them (no external LLM). Shows MCP-as-tool-provider pattern.
import json, os, sys
from mcp_stdio_client import MCPClient

def fake_model(messages, tools):
    # choose tool based on user text; real system would send tool schemas to LLM
    user = messages[-1]["content"].lower()
    if "tool_result" in user:
        return {"type":"final","content":"Result: " + user.split("tool_result:",1)[1].strip()}
    if "add" in user or "+" in user:
        # naive parse
        nums = [int(x) for x in user.replace("+"," ").split() if x.isdigit()]
        if len(nums) >= 2:
            return {"type":"tool_call","name":"add","arguments":{"a":nums[0],"b":nums[1]}}
    if "note" in user or "welcome" in user:
        return {"type":"tool_call","name":"get_note","arguments":{"name":"welcome"}}
    return {"type":"final","content":"No matching tool. Available: " + ", ".join(t["name"] for t in tools)}

def run():
    client = MCPClient()
    try:
        client.request("initialize", {"clientInfo":{"name":"agent-demo"}})
        tools = client.request("tools/list")["result"]["tools"]  # DISCOVERY
        print("discovered tools:", [t["name"] for t in tools])

        for user_msg in ["Please add 7 + 8", "Read the welcome note"]:
            messages = [{"role":"user","content":user_msg}]
            for step in range(3):
                action = fake_model(messages, tools)
                print(f"\nuser={user_msg!r} step={step} action={action['type']}")
                if action["type"] == "final":
                    print(action["content"]); break
                # validate tool exists (MCP discovery result)
                names = {t["name"] for t in tools}
                if action["name"] not in names:
                    print("tool not allowed"); break
                res = client.request("tools/call", {"name":action["name"], "arguments":action["arguments"]})
                text = res["result"]["content"][0]["text"]
                messages.append({"role":"user","content":"tool_result: " + text})
    finally:
        client.close()

if __name__ == "__main__":
    run()
