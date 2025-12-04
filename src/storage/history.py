"""SQLite-backed history store for ingested and selected articles."""

from __future__ import annotations

from typing import List, Dict, Any
from pathlib import Path
import json
import sqlite3
from datetime import datetime

from ..models import Article


class HistoryStore:
    """Persist every run's articles (all + selected) to a local SQLite DB.

    This keeps:
      - a runs table: one row per pipeline run
      - an articles table: one row per article per run, with a `selected` flag
    """

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.config = config or {}
        db_path = self.config.get("db_path", "data/history.db")
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def record_run(
        self,
        run_started_at: datetime,
        all_articles: List[Article],
        selected_articles: List[Article],
    ) -> None:
        """Record a pipeline run and all associated articles."""
        conn = sqlite3.connect(self.db_path)
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO runs(run_date, created_at) VALUES(?, ?)",
                (run_started_at.isoformat(), datetime.utcnow().isoformat()),
            )
            run_id = cur.lastrowid

            selected_ids = {a.id for a in selected_articles}

            rows = []
            for a in all_articles:
                metadata_json = json.dumps(a.metadata or {}, ensure_ascii=False)
                rows.append(
                    (
                        run_id,
                        a.id,
                        a.title,
                        a.url,
                        a.date,
                        a.source,
                        a.content,
                        a.score if a.score is not None else None,
                        1 if a.id in selected_ids else 0,
                        metadata_json,
                    )
                )

            cur.executemany(
                """
                INSERT INTO articles(
                    run_id, article_id, title, url, date,
                    source, content, score, selected, metadata_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                rows,
            )

            conn.commit()
        finally:
            conn.close()

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #
    def _init_db(self) -> None:
        conn = sqlite3.connect(self.db_path)
        try:
            cur = conn.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_date TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id INTEGER NOT NULL,
                    article_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    date TEXT,
                    source TEXT,
                    content TEXT,
                    score REAL,
                    selected INTEGER NOT NULL DEFAULT 0,
                    metadata_json TEXT,
                    FOREIGN KEY(run_id) REFERENCES runs(id)
                )
                """
            )
            conn.commit()
        finally:
            conn.close()


