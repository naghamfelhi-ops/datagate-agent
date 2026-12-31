import io
import logging
import time

import pandas as pd
from fastapi import FastAPI, HTTPException, Request, UploadFile
from prometheus_client import Counter, Histogram, make_asgi_app

from app import observability
from app.agent import run_agent

MAX_BYTES = 5_000_000
REQUESTS = Counter("http_requests_total", "HTTP requests", ["path", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Response time", ["path"])
DECISIONS = Counter("datagate_decisions_total", "Agent decisions", ["decision"])

app = FastAPI(title="DataGate Agent")
observability.setup(app)
app.mount("/metrics", make_asgi_app())


@app.middleware("http")
async def measure(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    route = request.scope.get("route")
    path = getattr(route, "path", "other")
    REQUESTS.labels(path, response.status_code).inc()
    LATENCY.labels(path).observe(time.perf_counter() - start)
    logging.info("%s %s -> %s", request.method, request.url.path, response.status_code)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    return response


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/validate")
def validate(file: UploadFile):
    content = file.file.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise HTTPException(413, "File too large")
    try:
        df = pd.read_csv(io.BytesIO(content))
    except ValueError:
        raise HTTPException(400, "Invalid CSV file")
    if df.empty:
        raise HTTPException(400, "Empty CSV file")
    result = run_agent(df)
    DECISIONS.labels(result["decision"]).inc()
    return result
