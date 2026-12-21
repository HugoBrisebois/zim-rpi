import sqlite3
import os
from pathlib import Path


def default_db_path() -> str:
    configured = os.environ.get("ZIM_DB_PATH")
    if configured:
        path = Path(configured).expanduser()
    else:
        data_home = Path(
            os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local" / "share"))
        ).expanduser()
        path = data_home / "zim-rpi" / "tasks.db"
    path.parent.mkdir(parents=True, exist_ok=True)
    return str(path)


DEFAULT_DB = default_db_path()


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
        with SQL._connect(db) as conn:
            conn.execute("""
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
    def read_db(db: str = DEFAULT_DB, finished: bool | None = None) -> list[dict]:
        with SQL._connect(db) as conn:
            if finished is None:
                cursor = conn.execute(
                    "SELECT id, name, description, finished FROM tasks ORDER BY finished ASC, id ASC"
                )
            else:
                cursor = conn.execute(
                    "SELECT id, name, description, finished FROM tasks WHERE finished = ? ORDER BY id ASC",
                    (finished,),
                )
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_by_id(task_id: int, db: str = DEFAULT_DB) -> dict | None:
        with SQL._connect(db) as conn:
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

        with SQL._connect(db) as conn:
            cursor = conn.execute(
                f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?",
                params,
            )
            if cursor.rowcount == 0:
                return None

        return SQL.get_by_id(task_id, db)

    @staticmethod
    def delete(task_id: int, db: str = DEFAULT_DB) -> bool:
        with SQL._connect(db) as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            return cursor.rowcount > 0
