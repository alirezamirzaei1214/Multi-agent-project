"""Memory — stores past research reports in a small SQLite database.
If a similar topic was researched before, the report is reused (no re-research)."""
import hashlib
import json
import os
import sqlite3

import config

DB_PATH = os.path.join(config.DATA_DIR, "memory.db")


def _connect():
    os.makedirs(config.DATA_DIR, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def _init_db():
    with _connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            topic_key TEXT UNIQUE NOT NULL,
            report_json TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")


def _topic_key(topic: str) -> str:
    """normalize the topic so 'rag' and 'RAG!' match."""
    norm = " ".join(topic.lower().split())
    norm = "".join(c for c in norm if c.isalnum() or c == " ")
    return hashlib.md5(norm.encode()).hexdigest()


def find_similar(topic: str) -> dict | None:
    """return the stored report dict if this topic was researched before."""
    _init_db()
    with _connect() as con:
        row = con.execute(
            "SELECT report_json, created_at FROM reports WHERE topic_key = ?",
            (_topic_key(topic),)).fetchone()
    if row:
        return {"report": json.loads(row[0]), "created_at": row[1]}
    return None


def save_report(topic: str, report: dict) -> None:
    """store (or replace) the final report for this topic."""
    _init_db()
    with _connect() as con:
        con.execute(
            """INSERT INTO reports (topic, topic_key, report_json)
               VALUES (?, ?, ?)
               ON CONFLICT(topic_key) DO UPDATE SET
                 report_json = excluded.report_json,
                 created_at = CURRENT_TIMESTAMP""",
            (topic, _topic_key(topic), json.dumps(report, ensure_ascii=False)))


def stats() -> dict:
    _init_db()
    with _connect() as con:
        n = con.execute("SELECT COUNT(*) FROM reports").fetchone()[0]
    return {"saved_reports": n}
