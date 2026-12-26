import io

import pandas as pd
from fastapi import FastAPI, HTTPException, UploadFile

from app.agent import run_agent

MAX_BYTES = 5_000_000

app = FastAPI(title="DataGate Agent")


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
    return run_agent(df)