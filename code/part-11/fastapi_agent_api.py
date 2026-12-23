# fastapi_agent_api.py
# Single-process demo agent API (in-memory sessions/jobs, dev-key auth, BackgroundTasks).
# Production: persist in Postgres/Redis, real auth, and durable queue workers (Celery/RQ).
from fastapi import FastAPI, Header, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from uuid import uuid4
import asyncio, json, time

app = FastAPI()
SESSIONS: dict[str, dict] = {}
JOBS: dict[str, dict] = {}

def require_api_key(x_api_key: str | None):
    if x_api_key != "dev-key":  # demo only; use real auth in production
        raise HTTPException(status_code=401, detail="unauthorized")

class ChatRequest(BaseModel):
    session_id: str | None = None
    message: str

@app.post("/v1/chat")
def chat(req: ChatRequest, x_api_key: str | None = Header(default=None)):
    require_api_key(x_api_key)
    sid = req.session_id or str(uuid4())
    sess = SESSIONS.setdefault(sid, {"messages": []})
    sess["messages"].append({"role": "user", "content": req.message})
    # fake assistant response
    answer = f"Echo: {req.message}"
    sess["messages"].append({"role": "assistant", "content": answer})
    return {"session_id": sid, "answer": answer, "message_count": len(sess["messages"])}

@app.get("/v1/chat/stream")
async def chat_stream(message: str, x_api_key: str | None = Header(default=None)):
    require_api_key(x_api_key)
    async def gen():
        for tok in ["Thinking", "...", " done:", " ", message]:
            yield f"data: {json.dumps({'type':'delta','text':tok})}\n\n"
            await asyncio.sleep(0.01)
        yield "data: {\"type\":\"done\"}\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream")

def long_job(job_id: str, task: str):
    JOBS[job_id] = {"status": "running", "task": task}
    time.sleep(0.1)  # simulate work
    JOBS[job_id] = {"status": "done", "task": task, "result": f"completed: {task}"}

@app.post("/v1/jobs")
def create_job(task: str, bg: BackgroundTasks, x_api_key: str | None = Header(default=None)):
    require_api_key(x_api_key)
    job_id = str(uuid4())
    JOBS[job_id] = {"status": "queued", "task": task}
    bg.add_task(long_job, job_id, task)  # real prod: queue/worker (Celery/Redis/SQS)
    return {"job_id": job_id, "status": "queued"}

@app.get("/v1/jobs/{job_id}")
def get_job(job_id: str, x_api_key: str | None = Header(default=None)):
    require_api_key(x_api_key)
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="not found")
    return {"job_id": job_id, **JOBS[job_id]}
