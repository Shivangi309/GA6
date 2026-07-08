from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from collections import deque
import time
import uuid

app = FastAPI()

start_time = time.time()
logs = deque(maxlen=1000)

REQUEST_COUNTER = Counter(
    "http_requests_total",
    "Total HTTP requests"
)

@app.middleware("http")
async def middleware(request: Request, call_next):
    REQUEST_COUNTER.inc()

    request_id = str(uuid.uuid4())

    response = await call_next(request)

    logs.append({
        "level": "INFO",
        "ts": time.time(),
        "path": request.url.path,
        "request_id": request_id
    })

    return response

@app.get("/work")
def work(n: int):
    for _ in range(n):
        pass
    return {
        "email": "your_email@example.com",
        "done": n
    }

@app.get("/metrics")
def metrics():
    return PlainTextResponse(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )

@app.get("/healthz")
def healthz():
    return {
        "status": "ok",
        "uptime_s": time.time() - start_time
    }

@app.get("/logs/tail")
def logs_tail(limit: int = 10):
    return list(logs)[-limit:]