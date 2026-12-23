# test_mcp_fastapi.py
from fastapi.testclient import TestClient
from mcp_fastapi_server import app

client = TestClient(app)

def rpc(method, params=None, id=1):
    r = client.post("/mcp", json={"jsonrpc":"2.0","id":id,"method":method,"params":params or {}})
    assert r.status_code == 200
    return r.json()

if __name__ == "__main__":
    print(rpc("initialize")["result"]["serverInfo"])
    print([t["name"] for t in rpc("tools/list")["result"]["tools"]])
    print(rpc("tools/call", {"name":"add","arguments":{"a":10,"b":5}})["result"]["content"][0]["text"])
    print(rpc("tools/call", {"name":"uppercase","arguments":{"text":"mcp works"}})["result"]["content"][0]["text"])
