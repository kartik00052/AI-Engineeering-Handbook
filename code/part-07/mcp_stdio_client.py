# mcp_stdio_client.py
# Minimal MCP-style JSON-RPC stdio client. Spawns server process and calls it.
import subprocess, sys, json, os

SERVER = os.path.join(os.path.dirname(__file__), "mcp_stdio_server.py")

class MCPClient:
    def __init__(self, server_path=SERVER):
        self.proc = subprocess.Popen([sys.executable, server_path], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self._id = 0
    def request(self, method, params=None):
        self._id += 1
        msg = {"jsonrpc":"2.0","id":self._id,"method":method,"params":params or {}}
        assert self.proc.stdin and self.proc.stdout
        self.proc.stdin.write(json.dumps(msg) + "\n"); self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        return json.loads(line)
    def close(self):
        if self.proc.poll() is None:
            self.proc.terminate()
            try: self.proc.wait(timeout=2)
            except Exception: self.proc.kill()

if __name__ == "__main__":
    c = MCPClient()
    try:
        print("initialize:", c.request("initialize", {"clientInfo":{"name":"demo-client"}})["result"]["serverInfo"])
        tools = c.request("tools/list")["result"]["tools"]
        print("tools:", [t["name"] for t in tools])
        print("add:", c.request("tools/call", {"name":"add","arguments":{"a":2,"b":3}})["result"]["content"][0]["text"])
        print("note:", c.request("tools/call", {"name":"get_note","arguments":{"name":"welcome"}})["result"]["content"][0]["text"])
        print("resources:", c.request("resources/list")["result"]["resources"][0]["uri"])
    finally:
        c.close()
