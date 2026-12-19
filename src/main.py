import threading

import uvicorn

from core import sql
from core.api import create_api


class App:
    def __inti__(self):
        super().__init__()
        self.db_helper = sql.SQL()
        self.api_server = uvicorn.Server(
            uvicorn.Config(create_api(), host="127.0.0.1", port=8000, log_level="info")
        )
        self.api_thread = threading.Thread(
            target=self.api_server.run,
            name="Zim API",
            daemon=True,
        )
        self.api_thread.start()


if __name__ == "__main__":
    app = App()
