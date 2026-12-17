from sql import Sqlite3 as sql


class app:
    def __inti__(self):
        self.db_helper = sql()
