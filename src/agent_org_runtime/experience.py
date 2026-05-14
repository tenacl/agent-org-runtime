from __future__ import annotations

from pathlib import Path
import sqlite3

from .models import ExperienceSummary


class ExperienceStore:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _init(self) -> None:
        with self._connect() as con:
            con.execute(
                """
                CREATE TABLE IF NOT EXISTS experience (
                    agent_id TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    success INTEGER NOT NULL,
                    verifier_score REAL NOT NULL,
                    revision_loops INTEGER NOT NULL,
                    policy_violations INTEGER NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY(agent_id, task_id)
                )
                """
            )

    def record_result(self, agent_id: str, task_id: str, success: bool, verifier_score: float, revision_loops: int, policy_violations: int) -> None:
        with self._connect() as con:
            con.execute(
                """
                INSERT OR REPLACE INTO experience
                (agent_id, task_id, success, verifier_score, revision_loops, policy_violations)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (agent_id, task_id, int(success), verifier_score, revision_loops, policy_violations),
            )

    def summarize(self, agent_id: str) -> ExperienceSummary:
        with self._connect() as con:
            row = con.execute(
                """
                SELECT COUNT(*), AVG(success), COALESCE(SUM(policy_violations), 0),
                       COALESCE(AVG(revision_loops), 0), COALESCE(AVG(verifier_score), 0)
                FROM experience WHERE agent_id = ?
                """,
                (agent_id,),
            ).fetchone()
        completed, success_rate, violations, avg_loops, avg_score = row
        return ExperienceSummary(
            completed_tasks=int(completed or 0),
            success_rate=float(success_rate or 0),
            policy_violations=int(violations or 0),
            avg_revision_loops=float(avg_loops or 0),
            avg_verifier_score=float(avg_score or 0),
        )
