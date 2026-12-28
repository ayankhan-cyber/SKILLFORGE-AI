"""SQLite storage for student sessions and cached syllabus analyses."""
import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path


def _connect():
    path = os.getenv("SKILLFORGE_DB") or str(Path(__file__).parents[1] / "skillforge.db")
    db = sqlite3.connect(path, timeout=10)
    db.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, state TEXT NOT NULL, "
               "updated TEXT DEFAULT CURRENT_TIMESTAMP)")
    db.execute("CREATE TABLE IF NOT EXISTS syllabus_cache (hash TEXT PRIMARY KEY, result TEXT NOT NULL)")
    return db


def save(session_id: str, state: dict) -> None:
    with closing(_connect()) as db, db:
        db.execute("INSERT INTO sessions (id, state) VALUES (?, ?) ON CONFLICT(id) DO UPDATE "
                   "SET state = excluded.state, updated = CURRENT_TIMESTAMP", (session_id, json.dumps(state)))


def load(session_id: str) -> dict | None:
    with closing(_connect()) as db:
        row = db.execute("SELECT state FROM sessions WHERE id = ?", (session_id,)).fetchone()
    return json.loads(row[0]) if row else None


def cache_get(key: str) -> dict | None:
    with closing(_connect()) as db:
        row = db.execute("SELECT result FROM syllabus_cache WHERE hash = ?", (key,)).fetchone()
    return json.loads(row[0]) if row else None


def cache_put(key: str, result: dict) -> None:
    with closing(_connect()) as db, db:
        db.execute("INSERT OR REPLACE INTO syllabus_cache VALUES (?, ?)", (key, json.dumps(result)))
