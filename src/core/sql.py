import sqlite3


class SQL:
    def create_db(self, db: str = "tasks.db"):
        with sqlite3.connect(db) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name VARCHAR 255 NOT NULL,
                    description TEXT NOT NULL,
                    finished BOOLEAN NOT NULL DEFAULT FALSE,
                    )
             """)

    def insert(self, name: str, description: str, finished: bool, db: str = "tasks.db"):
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

    def run_query(self, sql: str, db: str = "tasks.db"):
        with sqlite3.connect(db) as conn:
            cursor = conn.cursor()
            cursor.execute(sql)

    def read_db(self, db: str = "tasks.db"):
        with sqlite3.connect(db) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name, description FROM tasks WHERE *")
            rows = cursor.fetchall()
            for row in rows:
                rows = f"{row['name']}: {row['description']}"
                return rows
