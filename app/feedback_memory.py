"""Optional, isolated human review memory for generic LLM answers.

This store never touches the read-only claims database. It is disabled unless
FEEDBACK_DB_PATH is configured. Only an exact question/role/evidence match that
has been explicitly approved by a reviewer can be reused.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
from contextlib import contextmanager
import uuid
from datetime import datetime, timezone
from pathlib import Path

def _path() -> str | None:
    value = os.environ.get("FEEDBACK_DB_PATH", "").strip()
    return value or None

def enabled() -> bool:
    return bool(_path())

def _connect() -> sqlite3.Connection:
    path = _path()
    if not path:
        raise RuntimeError("Feedback memory is disabled")
    if path != ":memory:":
        Path(path).expanduser().parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=5)
    db.row_factory = sqlite3.Row
    db.execute("""
        CREATE TABLE IF NOT EXISTS answer_memory (
            answer_id TEXT PRIMARY KEY,
            question TEXT NOT NULL,
            normalized_question TEXT NOT NULL,
            role TEXT NOT NULL,
            context_hash TEXT NOT NULL,
            evidence_context TEXT NOT NULL,
            answer_json TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected')),
            user_feedback TEXT,
            user_comment TEXT,
            created_by TEXT NOT NULL DEFAULT '',
            conversation_id TEXT,
            reviewer_note TEXT,
            reviewer_id TEXT,
            created_at TEXT NOT NULL,
            reviewed_at TEXT
        )
    """)
    columns = {row[1] for row in db.execute("PRAGMA table_info(answer_memory)")}
    if "created_by" not in columns:
        db.execute("ALTER TABLE answer_memory ADD COLUMN created_by TEXT NOT NULL DEFAULT ''")
    if "conversation_id" not in columns:
        db.execute("ALTER TABLE answer_memory ADD COLUMN conversation_id TEXT")
    db.execute("""CREATE INDEX IF NOT EXISTS answer_memory_match
        ON answer_memory(status, normalized_question, role, context_hash)""")
    db.commit()
    return db

@contextmanager
def _database():
    db = _connect()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def normalize_question(question: str) -> str:
    return " ".join(question.casefold().split())

def evidence_snapshot(chunks) -> tuple[str, str]:
    fingerprint_rows = []
    stored_rows = []
    for chunk in chunks:
        text = getattr(chunk, "text", "")
        source = getattr(chunk, "source", "")
        if isinstance(chunk, dict):
            text = chunk.get("text", text)
            source = chunk.get("source", source)
        source, text = str(source), str(text)
        fingerprint_rows.append({"source": source, "text": text})
        stored_rows.append({"source": source[:500], "text": text[:1600]})
    canonical = json.dumps(fingerprint_rows, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    snapshot = json.dumps(stored_rows, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return digest, snapshot[:24000]

def _safe_question(question: str) -> bool:
    q = question.strip()
    if not q or len(q) > 1000:
        return False
    # Keep personally identifying and record-specific requests out of this store.
    if re.search(r"\bCL[- ]?\d{2}[- ]?\d{4,}\b|\bPOL[- ]?\d{4,}\b", q, re.I):
        return False
    if re.search(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", q, re.I):
        return False
    if re.search(r"(?<!\d)(?:\+?91[- ]?)?[6-9]\d{9}(?!\d)", q):
        return False
    if re.search(r"\b\d{12}\b", q):
        return False
    return True

def lookup_approved(question: str, role: str, context_hash: str) -> tuple[dict | None, str | None]:
    if not enabled() or not _safe_question(question):
        return None, None
    with _database() as db:
        row = db.execute("""
            SELECT answer_id, answer_json FROM answer_memory
            WHERE status='approved' AND normalized_question=? AND role=? AND context_hash=?
            ORDER BY reviewed_at DESC LIMIT 1
        """, (normalize_question(question), role, context_hash)).fetchone()
    if not row:
        return None, None
    try:
        answer = json.loads(row["answer_json"])
    except (TypeError, ValueError):
        return None, None
    if not isinstance(answer, dict) or set(answer) != {"answer", "value", "sources", "refused"}:
        return None, None
    return answer, row["answer_id"]

def remember_pending(question: str, role: str, user_id: str, conversation_id: str | None,
                     context_hash: str, evidence_context: str, answer: dict) -> str | None:
    if not enabled() or not _safe_question(question):
        return None
    if answer.get("refused") or answer.get("value") == "not_found":
        return None
    if not isinstance(answer.get("answer"), str) or not answer["answer"].strip():
        return None
    if not isinstance(answer.get("sources"), list) or not answer["sources"]:
        return None
    # Keep the existing API answer shape in storage; internal metadata is excluded.
    payload = {key: answer.get(key) for key in ("answer", "value", "sources", "refused")}
    answer_id = uuid.uuid4().hex
    now = datetime.now(timezone.utc).isoformat()
    with _database() as db:
        db.execute("""
            INSERT INTO answer_memory
                (answer_id,question,normalized_question,role,context_hash,evidence_context,
                 answer_json,status,created_at,created_by,conversation_id)
            VALUES (?,?,?,?,?,?,?,'pending',?,?,?)
        """, (answer_id, question[:1000], normalize_question(question),
              role[:40], context_hash, evidence_context[:24000],
              json.dumps(payload, ensure_ascii=False, separators=(",", ":")), now,
              user_id[:80], (conversation_id or "")[:150] or None))
    return answer_id

def record_user_feedback(answer_id: str, user_id: str, helpful: bool,
                         comment: str | None = None) -> bool:
    if not enabled() or not re.fullmatch(r"[0-9a-f]{32}", answer_id or ""):
        return False
    with _database() as db:
        cursor = db.execute("""
            UPDATE answer_memory
            SET user_feedback=?, user_comment=?,
                status=CASE WHEN ?='needs_review' AND status='approved' THEN 'pending' ELSE status END
            WHERE answer_id=? AND created_by=?
        """, ("helpful" if helpful else "needs_review",
              (comment or "").strip()[:500] or None,
              "needs_review" if not helpful else "helpful", answer_id, user_id[:80]))
        return cursor.rowcount == 1

def pending_items(limit: int = 50) -> list[dict]:
    if not enabled():
        raise RuntimeError("Feedback memory is disabled")
    limit = max(1, min(int(limit), 100))
    with _database() as db:
        rows = db.execute("""
            SELECT answer_id, question, role, context_hash, evidence_context,
                   answer_json, user_feedback, user_comment, created_at
            FROM answer_memory WHERE status='pending'
            ORDER BY created_at ASC LIMIT ?
        """, (limit,)).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["answer"] = json.loads(item.pop("answer_json"))
        result.append(item)
    return result

def review_answer(answer_id: str, decision: str, reviewer_id: str,
                  note: str | None = None) -> bool:
    if not enabled() or decision not in ("approve", "reject"):
        return False
    now = datetime.now(timezone.utc).isoformat()
    with _database() as db:
        cursor = db.execute("""
            UPDATE answer_memory
            SET status=?, reviewer_id=?, reviewer_note=?, reviewed_at=?
            WHERE answer_id=?
        """, ("approved" if decision == "approve" else "rejected",
              reviewer_id[:80], (note or "").strip()[:500] or None, now, answer_id))
        return cursor.rowcount == 1
