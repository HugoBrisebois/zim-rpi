import sqlite3

from pydantic.types import NonNegativeFloat


class SQL:
    @staticmethod
    def create_db(db: str = "tasks.db"):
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
    def insert(name: str, description: str, finished: bool, db: str = "tasks.db"):
        with sqlite3.connect(db) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO tasks(name, description, finished) VALUES (?, ?, ?)
                """,
                (
                    name,
                    description,
                    finished,
                ),
            )

    @staticmethod
    def run_query(sql: str, db: str = "tasks.db"):
        with sqlite3.connect(db) as conn:
            cursor = conn.cursor()
            cursor.execute(sql)

    @staticmethod
    def read_db(db: str = "tasks.db"):
        with sqlite3.connect(db) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT name, description FROM tasks")
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_by_id(task_id: int, db: str = "tasks.db") -> dict | None:
        with sqlite3.connect(db) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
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
        db: str = "tasks.db",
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
