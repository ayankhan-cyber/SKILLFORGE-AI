"""HTTP API for SkillForge AI. Also serves the built web app when present."""
import threading
import uuid
from collections import defaultdict
from pathlib import Path

import pymupdf
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

load_dotenv(Path(__file__).parents[1] / ".env")

from . import agents, llm, store  # noqa: E402  (the .env file must load first)

MAX_UPLOAD = 5 * 1024 * 1024
MAX_PAGES = 60

app = FastAPI(title="SkillForge AI")
# The app runs student code, so it only answers requests made to this computer.
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])
locks: dict[str, threading.Lock] = defaultdict(threading.Lock)


class Topics(BaseModel):
    topics: list[str] = Field(max_length=20)


class Quiz(BaseModel):
    answers: list[int] = Field(max_length=100)


class Submission(BaseModel):
    stage: str = Field(max_length=20)
    answer: str = Field(max_length=20_000)


class HintRequest(BaseModel):
    question: str = Field("", max_length=500)
    code: str = Field("", max_length=20_000)


def read_syllabus(data: bytes, filename: str) -> str:
    if data[:5] == b"%PDF-":
        try:
            with pymupdf.open(stream=data, filetype="pdf") as pdf:
                if pdf.needs_pass:
                    raise HTTPException(400, "This PDF has a password. Upload an unlocked copy.")
                return "\n".join(pdf[i].get_text() for i in range(min(len(pdf), MAX_PAGES)))
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(400, "This PDF could not be read. Try another file or paste the text.")
    if filename.lower().endswith((".txt", ".md")):
        return data.decode("utf-8", errors="replace")
    raise HTTPException(400, "Upload a PDF or a .txt file.")


def act(session_id: str, event: str, payload: dict) -> dict:
    if store.load(session_id) is None:
        raise HTTPException(404, "This session was not found. Start a new one.")
    with locks[session_id]:
        try:
            state = agents.handle(store.load(session_id), event, payload)
        except agents.UserError as exc:
            raise HTTPException(409, str(exc))
        store.save(session_id, state)
    return agents.public_view(state)


@app.get("/api/health")
def health():
    return {"ok": True, "ai": bool(llm.api_key()), "model": llm.model() if llm.api_key() else None,
            "ai_error": llm.last_error}


@app.post("/api/sessions")
def create_session(file: UploadFile | None = File(None), text: str = Form("")):
    if file is not None:
        data = file.file.read(MAX_UPLOAD + 1)
        if len(data) > MAX_UPLOAD:
            raise HTTPException(413, "The file is larger than 5 MB.")
        text = read_syllabus(data, file.filename or "")
        if len(text.strip()) < 20:
            raise HTTPException(400, "No text was found in this file. If it is a scan, paste the text instead.")
    text = text.strip()[:100_000]
    if len(text) < 20:
        raise HTTPException(400, "Paste a little more of the syllabus.")
    state = agents.handle({"id": uuid.uuid4().hex}, "analyse", {"text": text})
    store.save(state["id"], state)
    return agents.public_view(state)


@app.get("/api/sessions/{session_id}")
def get_session(session_id: str):
    state = store.load(session_id)
    if state is None:
        raise HTTPException(404, "This session was not found. Start a new one.")
    return agents.public_view(state)


@app.post("/api/sessions/{session_id}/topics")
def confirm_topics(session_id: str, body: Topics):
    return act(session_id, "topics", body.model_dump())


@app.post("/api/sessions/{session_id}/quiz")
def answer_quiz(session_id: str, body: Quiz):
    return act(session_id, "quiz", body.model_dump())


@app.post("/api/sessions/{session_id}/submit")
def submit(session_id: str, body: Submission):
    return act(session_id, "submit", body.model_dump())


@app.post("/api/sessions/{session_id}/hint")
def hint(session_id: str, body: HintRequest):
    return act(session_id, "hint", body.model_dump())


@app.post("/api/sessions/{session_id}/next")
def next_challenge(session_id: str):
    return act(session_id, "next", {})


web = Path(__file__).parents[2] / "frontend" / "dist"
if web.is_dir():
    app.mount("/", StaticFiles(directory=web, html=True), name="web")
