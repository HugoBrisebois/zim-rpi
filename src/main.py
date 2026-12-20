import threading
import time
from pathlib import Path

import uvicorn
from PIL import Image, ImageDraw, ImageFont

from core import sql
from core.api import create_api
from core.spi import Waveshare2inch

DB_PATH = str(Path(__file__).resolve().parent / "tasks.db")


class App:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.db_lock = threading.Lock()
        self.spi_lock = threading.Lock()
        self.refresh_event = threading.Event()
        self.stop_event = threading.Event()

        sql.SQL.create_db(self.db_path)

        print("starting the api server")
        api_app = create_api()
        api_app.state.db_path = self.db_path
        api_app.state.db_lock = self.db_lock
        api_app.state.notify_display = self.refresh_event.set

        self.api_server = uvicorn.Server(
            uvicorn.Config(api_app, host="0.0.0.0", port=8000, log_level="info")
        )
        self.api_thread = threading.Thread(
            target=self.api_server.run,
            name="Zim API",
            daemon=True,
        )
        self.api_thread.start()

        print("starting the display server")
        self.display = Waveshare2inch()
        self.display_thread = threading.Thread(
            target=self.display_loop,
            name="Zim Display",
            daemon=True,
        )
        self.display_thread.start()

    def _active_tasks(self) -> list[dict]:
        with self.db_lock:
            tasks = sql.SQL.read_db(self.db_path)
        active = [t for t in tasks if not t.get("finished")]
        return active[:6]  # Fits cleanly on 240x320

    def render_tasks_image(self, tasks: list[dict]) -> Image.Image:
        width, height = Waveshare2inch.WIDTH, Waveshare2inch.HEIGHT
        image = Image.new("RGB", (width, height), "#001147")
        draw = ImageDraw.Draw(image)

        title_font = ImageFont.load_default(size=22)
        body_font = ImageFont.load_default(size=15)

        draw.rectangle((0, 0, width, 38), fill="#1d4ed8")
        draw.text((12, 8), "ZIM TASKS", fill="white", font=title_font)

        y = 50
        if not tasks:
            draw.text((12, y), "No active tasks", fill="#cbd5e1", font=body_font)
            return image

        for task in tasks:
            if y > height - 42:
                break
            title = str(task.get("name", ""))[:24]
            desc = str(task.get("description", ""))[:28]

            draw.text((12, y), f"• {title}", fill="#ffffff", font=body_font)
            y += 18
            if desc:
                draw.text((24, y), desc, fill="#93c5fd", font=body_font)
                y += 24
            else:
                y += 10

        return image

    def display_loop(self):
        while not self.stop_event.is_set():
            tasks = self._active_tasks()
            image = self.render_tasks_image(tasks)

            with self.spi_lock:
                self.display.display(image)

            # Redraw immediately if woken by an API write, otherwise poll every 5s
            self.refresh_event.wait(timeout=5)
            self.refresh_event.clear()

    def close(self):
        self.stop_event.set()
        self.refresh_event.set()

        if hasattr(self, "display_thread"):
            self.display_thread.join(timeout=2)

        with self.spi_lock:
            self.display.close()


if __name__ == "__main__":
    app = App()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        app.close()
