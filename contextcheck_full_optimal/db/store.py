from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Dict

DB_PATH = Path(__file__).resolve().parent / "contextcheck.db"

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exercise_id TEXT NOT NULL,
            learner_verdict TEXT NOT NULL,
            correct_verdict TEXT NOT NULL,
            learner_source_index INTEGER NOT NULL,
            strongest_source_index INTEGER NOT NULL,
            score INTEGER NOT NULL
        )
        """)
        conn.commit()

def save_attempt(result: Dict[str, Any], exercise_id: str, learner_verdict: str, learner_source_index: int):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO attempts
            (exercise_id, learner_verdict, correct_verdict, learner_source_index, strongest_source_index, score)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                exercise_id,
                learner_verdict,
                result["final_verdict"],
                learner_source_index,
                result["strongest_source_index"],
                result["learning_score"],
            ),
        )
        conn.commit()
