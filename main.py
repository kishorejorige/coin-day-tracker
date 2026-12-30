import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse

app = FastAPI()
BASE = Path(__file__).parent


@app.get("/")
def home():
    return FileResponse(BASE / "index.html")


@app.get("/validation-key.txt", response_class=PlainTextResponse)
def validation_key():
    key = os.getenv("VALIDATION_KEY")
    if not key:
        raise HTTPException(404, "VALIDATION_KEY is not set")
    return key
