# mcp_stdio_server.py
# Minimal MCP-style JSON-RPC server over stdio (line-delimited JSON).
# Educational demo (MCP-style JSON-RPC subset pinned to 2024-11-05; not the official MCP SDK):
# implements initialize, tools/list, tools/call, resources/list.
import sys, json

TOOLS = {
    "add": {
        "name": "add",
        "description": "Add two numbers",
        "inputSchema": {"type":"object","properties":{"a":{"type":"number"},"b":{"type":"number"}},"required":["a","b"]}
    },
    "get_note": {
        "name": "get_note",
        "description": "Read a note by name",
        "inputSchema": {"type":"object","properties":{"name":{"type":"string"}},"required":["name"]}
    }
}
NOTES = {"welcome": "MCP connects models to external tools/data."}
RESOURCES = [{"uri":"note://welcome","name":"welcome note","mimeType":"text/plain"}]

def handle(req):
    method = req.get("method")
    id_ = req.get("id")
    params = req.get("params", {})
    if method == "initialize":
        result = {"protocolVersion":"2024-11-05","capabilities":{"tools":{},"resources":{}},"serverInfo":{"name":"demo-mcp","version":"0.1"}}
    elif method == "tools/list":
        result = {"tools": list(TOOLS.values())}
    elif method == "tools/call":
        name = params.get("name"); args = params.get("arguments", {})
        if name == "add":
            result = {"content":[{"type":"text","text": str(args["a"] + args["b"])}], "isError": False}
        elif name == "get_note":
            note = NOTES.get(args["name"])
            if note is None:
                result = {"content":[{"type":"text","text":"note not found"}], "isError": True}
            else:
                result = {"content":[{"type":"text","text": note}], "isError": False}
        else:
            return {"jsonrpc":"2.0","id":id_,"error":{"code":-32601,"message":f"unknown tool {name}"}}
    elif method == "resources/list":
        result = {"resources": RESOURCES}
    elif method == "resources/read":
        uri = params.get("uri","")
        name = uri.split("://",1)[-1]
        text = NOTES.get(name, "")
        result = {"contents":[{"uri":uri,"mimeType":"text/plain","text":text}]}
    else:
        return {"jsonrpc":"2.0","id":id_,"error":{"code":-32601,"message":f"method not found: {method}"}}
    return {"jsonrpc":"2.0","id":id_,"result":result}

def main():
    for line in sys.stdin:
        line=line.strip()
        if not line: continue
        try:
            req = json.loads(line)
            resp = handle(req)
        except Exception as e:
            resp = {"jsonrpc":"2.0","id":None,"error":{"code":-32000,"message":str(e)}}
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()

if __name__ == "__main__":
    main()
