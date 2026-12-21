import signal
import textwrap
import threading
import time
from pathlib import Path

import uvicorn
from PIL import Image, ImageDraw, ImageFont

from core import sql
from core.api import create_api
from core.spi import Waveshare2inch

import os

def db_path() -> str:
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


DB_PATH = db_path()


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


class App:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.db_lock = threading.Lock()
        self.spi_lock = threading.Lock()
        self.refresh_event = threading.Event()
        self.stop_event = threading.Event()
        self._last_rendered_snapshot: tuple | None = None

        sql.SQL.create_db(self.db_path)

        api_app = create_api(self.db_path)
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

        self.display = None
        self.display_thread = None
        try:
            self.display = Waveshare2inch()
        except Exception as exc:
            print(f"[display] LCD unavailable; starting web API only: {exc}")
        else:
            self.display_thread = threading.Thread(
                target=self.display_loop,
                name="Zim Display",
                daemon=True,
            )
            self.display_thread.start()

    def _active_tasks(self) -> list[dict]:
        with self.db_lock:
            return sql.SQL.read_db(self.db_path, finished=False)

    def render_tasks_image(self, tasks: list[dict]) -> Image.Image:
        width, height = Waveshare2inch.WIDTH, Waveshare2inch.HEIGHT
        image = Image.new("RGB", (width, height), "#001147")
        draw = ImageDraw.Draw(image)

        title_font = _load_font(18)
        name_font = _load_font(14)
        desc_font = _load_font(12)

        draw.rectangle((0, 0, width, 36), fill="#1d4ed8")
        draw.text((10, 8), f"ZIM TASKS ({len(tasks)})", fill="white", font=title_font)

        y = 46
        if not tasks:
            draw.text((12, y), "All caught up!", fill="#cbd5e1", font=name_font)
            return image

        for task in tasks:
            if y > height - 34:
                break

            wrapped_title = textwrap.wrap(str(task.get("name", "")), width=23)[:2]
            for idx, line in enumerate(wrapped_title):
                prefix = "• " if idx == 0 else "  "
                draw.text((10, y), f"{prefix}{line}", fill="#ffffff", font=name_font)
                y += 17

            desc = str(task.get("description", "")).strip()
            if desc and y <= height - 22:
                short_desc = textwrap.shorten(desc, width=28, placeholder="...")
                draw.text((22, y), short_desc, fill="#93c5fd", font=desc_font)
                y += 18

            y += 6

        return image

    def display_loop(self):
        while not self.stop_event.is_set():
            try:
                tasks = self._active_tasks()
                snapshot = tuple(
                    (t["id"], t["name"], t["description"], bool(t["finished"]))
                    for t in tasks
                )

                if snapshot != self._last_rendered_snapshot:
                    image = self.render_tasks_image(tasks)
                    with self.spi_lock:
                        self.display.display(image)
                    self._last_rendered_snapshot = snapshot
            except Exception as exc:
                print(f"[display_loop] error: {exc}")

            self.refresh_event.wait(timeout=5)
            self.refresh_event.clear()

    def close(self):
        self.stop_event.set()
        self.refresh_event.set()
        self.api_server.should_exit = True

        if self.display_thread is not None:
            self.display_thread.join(timeout=2)

        if self.display is not None:
            with self.spi_lock:
                self.display.close()


if __name__ == "__main__":
    app = App()

    def _handle_signal(_signum, _frame):
        app.close()

    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)

    try:
        while not app.stop_event.is_set():
            time.sleep(0.5)
    finally:
        app.close()
