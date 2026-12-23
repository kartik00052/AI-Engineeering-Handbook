# test_fastapi_agent_api.py
from fastapi.testclient import TestClient
from fastapi_agent_api import app

c = TestClient(app)
H = {"x-api-key":"dev-key"}

def main():
    r = c.post("/v1/chat", json={"message":"hello"}, headers=H)
    print(r.status_code, r.json()["answer"])
    sid = r.json()["session_id"]
    r2 = c.post("/v1/chat", json={"session_id":sid,"message":"again"}, headers=H)
    print(r2.json()["message_count"])
    r3 = c.get("/v1/chat/stream", params={"message":"hi"}, headers=H)
    print("stream status", r3.status_code, "has done", "done" in r3.text)
    job = c.post("/v1/jobs", params={"task":"index repo"}, headers=H).json()
    # background task runs in TestClient context
    j = c.get(f"/v1/jobs/{job['job_id']}", headers=H).json()
    print(j["status"])

if __name__ == "__main__":
    main()
