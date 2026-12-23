# mcp_fastapi_server.py
# Educational MCP-style JSON-RPC simulation over HTTP POST /mcp (pinned to protocolVersion 2024-11-05).
# Not a spec-complete MCP server: no notifications/initialized, Streamable HTTP session id,
# OAuth 2.1 authorization, official mcp SDK, or sampling/elicitation/roots.
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Any

app = FastAPI(title="Demo MCP-over-HTTP")

TOOLS = {
    "add": {
        "name": "add",
        "description": "Add two numbers",
        "inputSchema": {"type":"object","properties":{"a":{"type":"number"},"b":{"type":"number"}},"required":["a","b"]},
    },
    "uppercase": {
        "name": "uppercase",
        "description": "Uppercase text",
        "inputSchema": {"type":"object","properties":{"text":{"type":"string"}},"required":["text"]},
    },
}
NOTES = {"welcome": "MCP connects models to external tools/data."}

class RPCRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: int | str | None = None
    method: str
    params: dict[str, Any] = {}

@app.post("/mcp")
def mcp_rpc(req: RPCRequest):
    m = req.method
    p = req.params
    if m == "initialize":
        result = {"protocolVersion":"2024-11-05","capabilities":{"tools":{},"resources":{}},"serverInfo":{"name":"demo-fastapi-mcp","version":"0.1"}}
    elif m == "tools/list":
        result = {"tools": list(TOOLS.values())}
    elif m == "tools/call":
        name = p.get("name"); args = p.get("arguments", {})
        if name == "add":
            result = {"content":[{"type":"text","text": str(args["a"] + args["b"])}], "isError": False}
        elif name == "uppercase":
            result = {"content":[{"type":"text","text": args["text"].upper()}], "isError": False}
        else:
            return {"jsonrpc":"2.0","id":req.id,"error":{"code":-32601,"message":"unknown tool"}}
    elif m == "resources/list":
        result = {"resources":[{"uri":"note://welcome","name":"welcome"}]}
    elif m == "resources/read":
        name = p.get("uri","").split("://")[-1]
        result = {"contents":[{"uri":p.get("uri"),"mimeType":"text/plain","text":NOTES.get(name,"")}]}
    else:
        return {"jsonrpc":"2.0","id":req.id,"error":{"code":-32601,"message":"method not found"}}
    return {"jsonrpc":"2.0","id":req.id,"result":result}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8765)
