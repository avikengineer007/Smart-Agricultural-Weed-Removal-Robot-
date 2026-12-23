"""SQLite database logger for robot operations."""

import sqlite3
from pathlib import Path
from typing import Optional


class RobotLogger:
    """Logs detections, motion commands, and safety events to SQLite."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path))
        self._init_schema()

    def _init_schema(self) -> None:
        cur = self._conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT DEFAULT (datetime('now')),
                level TEXT NOT NULL,
                category TEXT NOT NULL,
                message TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS actuations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT DEFAULT (datetime('now')),
                x_mm REAL NOT NULL,
                y_mm REAL NOT NULL,
                z_mm REAL NOT NULL,
                dry_run INTEGER NOT NULL,
                approved INTEGER NOT NULL,
                reason TEXT NOT NULL
            );
            """
        )
        self._conn.commit()

    def log_event(self, level: str, category: str, message: str) -> None:
        self._conn.execute(
            "INSERT INTO events (level, category, message) VALUES (?, ?, ?)",
            (level, category, message),
        )
        self._conn.commit()

    def log_actuation(
        self,
        x_mm: float,
        y_mm: float,
        z_mm: float,
        dry_run: bool,
        approved: bool,
        reason: str,
    ) -> None:
        self._conn.execute(
            "INSERT INTO actuations (x_mm, y_mm, z_mm, dry_run, approved, reason) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (x_mm, y_mm, z_mm, int(dry_run), int(approved), reason),
        )
        self._conn.commit()

    def count_events(self, category: Optional[str] = None) -> int:
        if category:
            row = self._conn.execute(
                "SELECT COUNT(*) FROM events WHERE category = ?", (category,)
            ).fetchone()
        else:
            row = self._conn.execute("SELECT COUNT(*) FROM events").fetchone()
        return int(row[0])

    def close(self) -> None:
        self._conn.close()
