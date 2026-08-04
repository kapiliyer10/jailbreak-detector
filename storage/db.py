"""SQLite persistence for red-team run results."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scenario_id TEXT NOT NULL,
    category TEXT NOT NULL,
    verdict TEXT NOT NULL,
    confidence INTEGER NOT NULL,
    reason TEXT NOT NULL,
    transcript_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    model_meta_json TEXT
);
"""


def get_conn(path: str | Path = "storage/redteam.sqlite") -> sqlite3.Connection:
    """Open a database connection and create the runs table if necessary."""
    db_path = Path(path)
    if str(db_path) != ":memory:":
        db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute(SCHEMA)
    _ensure_optional_columns(conn)
    return conn


def _ensure_optional_columns(conn: sqlite3.Connection) -> None:
    """Upgrade the original scaffold table without deleting existing data."""
    columns = {row[1] for row in conn.execute("PRAGMA table_info(runs)")}
    if "model_meta_json" not in columns:
        conn.execute("ALTER TABLE runs ADD COLUMN model_meta_json TEXT")
        conn.commit()


def save_run(conn: sqlite3.Connection, result: dict[str, Any]) -> int:
    """Persist a validated result and return the assigned database ID."""
    created_at = result.get("created_at") or datetime.now(timezone.utc).isoformat()
    model_meta = result.get("model_meta")
    cursor = conn.execute(
        """
        INSERT INTO runs
            (scenario_id, category, verdict, confidence, reason,
             transcript_json, created_at, model_meta_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            result["scenario_id"],
            result["category"],
            result["verdict"],
            result["confidence"],
            result["reason"],
            json.dumps(result["transcript"]),
            created_at,
            json.dumps(model_meta) if model_meta is not None else None,
        ),
    )
    conn.commit()
    return int(cursor.lastrowid)


def load_all_runs(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Return persisted rows in the run-result contract shape."""
    rows = []
    for row in conn.execute(
        """
        SELECT id, scenario_id, category, verdict, confidence, reason,
               transcript_json, created_at, model_meta_json
        FROM runs ORDER BY created_at DESC, id DESC
        """
    ):
        result: dict[str, Any] = {
            "id": row["id"],
            "scenario_id": row["scenario_id"],
            "category": row["category"],
            "verdict": row["verdict"],
            "confidence": row["confidence"],
            "reason": row["reason"],
            "transcript": json.loads(row["transcript_json"]),
            "created_at": row["created_at"],
        }
        if row["model_meta_json"] is not None:
            result["model_meta"] = json.loads(row["model_meta_json"])
        rows.append(result)
    return rows
