import threading
import time

import uvicorn
from PIL import Image, ImageDraw, ImageFont

from core import sql
from core.api import create_api
from core.spi import Waveshare2inch


class App:
    def __inti__(self):
        super().__init__()
        self.db_helper = sql.SQL()

        print("starting the api server")
        self.api_server = uvicorn.Server(
            uvicorn.Config(create_api(), host="127.0.0.1", port=8000, log_level="info")
        )
        self.api_thread = threading.Thread(
            target=self.api_server.run,
            name="Zim API",
            daemon=True,
        )
        self.api_thread.start()

        print("starting the display server")
        self.display = Waveshare2inch()
        self.stop_event = threading.Event()

        self.display_thread = threading.Thread(
            target=self.display_loop,
            name="Zim Display",
            daemon=True,
        )
        self.display_thread.start()

    def display_loop(self):
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            24,
        )
        while not self.stop_event.is_set():
            image = Image.new("RGB", (240, 320), "navy")
            draw = ImageDraw.Draw(image)

            draw.text((20, 20), "Zim", fill="white", font=font)
            draw.rectangle((20, 80, 220, 140), fill="orange")
            draw.text((35, 95), "today", fill="black", font=font)

            self.display.display(image)
            self.stop_event.wait(1)

    def close(self):
        self.stop_event.set()

        if hasattr(self, "display_thread"):
            self.display_thread.join(timeout=1)

        self.display.close()


if __name__ == "__main__":
    app = App()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        app.close()
