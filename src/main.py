import uvicorn

import core.api
import core.sql as sql


class app:
    def __inti__(self):
        self.db_helper = sql()
        self.api = core.api.create_api()
