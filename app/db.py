from __future__ import annotations

import sqlite3
from contextlib import closing

from app.config import DB_PATH


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with closing(_connect()) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                repo_id TEXT NOT NULL,
                likes INTEGER NOT NULL,
                downloads INTEGER NOT NULL,
                fetched_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_metrics_repo_time ON metrics(repo_id, fetched_at)"
        )
        conn.commit()


def insert_metric(repo_id: str, likes: int, downloads: int, fetched_at: str) -> None:
    with closing(_connect()) as conn:
        conn.execute(
            """
            INSERT INTO metrics(repo_id, likes, downloads, fetched_at)
            VALUES(?, ?, ?, ?)
            """,
            (repo_id, likes, downloads, fetched_at),
        )
        conn.commit()


def get_latest_metrics() -> list[dict]:
    with closing(_connect()) as conn:
        rows = conn.execute(
            """
            SELECT m.repo_id, m.likes, m.downloads, m.fetched_at
            FROM metrics m
            INNER JOIN (
                SELECT repo_id, MAX(fetched_at) AS max_time
                FROM metrics
                GROUP BY repo_id
            ) t
            ON m.repo_id = t.repo_id AND m.fetched_at = t.max_time
            ORDER BY m.repo_id
            """
        ).fetchall()
        return [dict(r) for r in rows]


def list_known_models() -> list[str]:
    with closing(_connect()) as conn:
        rows = conn.execute(
            "SELECT DISTINCT repo_id FROM metrics ORDER BY repo_id"
        ).fetchall()
        return [str(r["repo_id"]) for r in rows]
