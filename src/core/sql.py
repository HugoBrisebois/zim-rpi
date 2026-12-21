import sqlite3
from pathlib import Path

DEFAULT_DB = str(Path(__file__).resolve().parents[1] / "tasks.db")


class SQL:
    @staticmethod
    def _connect(db: str = DEFAULT_DB) -> sqlite3.Connection:
        conn = sqlite3.connect(db, timeout=5.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    @staticmethod
    def create_db(db: str = DEFAULT_DB) -> None:
        with sqlite3.connect(db) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name VARCHAR(255) NOT NULL,
                    description TEXT NOT NULL,
                    finished BOOLEAN NOT NULL DEFAULT FALSE
                    )
             """)

    @staticmethod
    def insert(
        name: str, description: str, finished: bool = False, db: str = DEFAULT_DB
    ) -> dict:
        with SQL._connect(db) as conn:
            cursor = conn.execute(
                "INSERT INTO tasks (name, description, finished) VALUES (?, ?, ?)",
                (name, description, finished),
            )
            task_id = cursor.lastrowid
        return SQL.get_by_id(task_id, db)

    @staticmethod
    def read_db(db: str = DEFAULT_DB, finished: bool | None = None):
        with sqlite3.connect(db) as conn:
            if finished is None:
                cursor = conn.execute(
                    "SELECT id, name, description, finished FROM tasks WHERE finished ORDER BY finished ASC, id ASC",
                )
            else:
                cursor = conn.execute(
                    "SELECT id, name, description, finished FROM tasks WHERE finished = ? ORDER BY id ASC",
                    (finished,),
                )
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_by_id(task_id: int, db: str = DEFAULT_DB) -> dict | None:
        with sqlite3.connect(db) as conn:
            cursor = conn.execute(
                "SELECT id, name, description, finished FROM tasks WHERE id = ?",
                (task_id,),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def update(
        task_id: int,
        name: str | None = None,
        description: str | None = None,
        finished: bool | None = None,
        db: str = DEFAULT_DB,
    ) -> dict | None:
        fields: list[str] = []
        params: list[object] = []

        if name is not None:
            fields.append("name = ?")
            params.append(name)
        if description is not None:
            fields.append("description = ?")
            params.append(description)
        if finished is not None:
            fields.append("finished = ?")
            params.append(finished)

        if not fields:
            return SQL.get_by_id(task_id, db)

        params.append(task_id)

        with sqlite3.connect(db) as conn:
            cursor = conn.cursor()
            cursor.execute(
                f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?",
                params,
            )
            if cursor.rowcount == 0:
                return None

        return SQL.get_by_id(task_id, db)

    @staticmethod
    def delete(task_id: int, db: str = "tasks.db"):
        with sqlite3.connect(db) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            return cursor.rowcount > 0
