"""
this file is meant to control the spi display from waveshare,
there is a need for PIL and spidev to control the display,
since this runs on the raspberrypi zero 2w, the commands for the spi commands
should be stored inside of an array for easy access
"""

import time
import spidev
import numpy as np
from gpiozero import DigitalOutputDevice
from PIL import Image, ImageDraw, ImageFont

class Waveshare2inch:
    WIDTH = 240
    HEIGHT = 320

    def __init__(self, dc_pin=25, rst_pin=27, spi_bus=0, spi_device=0):
        self.dc = DigitalOutputDevice(dc_pin)
        self.rst = DigitalOutputDevice(rst_pin)

        self.spi = spidev.SpiDev()
        self.spi.open(spi_bus, spi_device)
        self.spi.max_speed_hz = 24_000_000
        self.spi.mode = 0
        self.spi.bits_per_word = 8
        self.reset()
        self.init_display()

    def reset(self):
        self.rst.off()
        time.sleep(0.01)
        self.rst.on()
        time.sleep(0.12)

    def command(self, value):
        self.dc.off()
        self.spi.writebytes([value])

    def data(self, values):
        self.dc.on()
        values = list(values)

        # SPI writes are split into small chunks for reliability
        for start in range(0, len(values), 4096):
            self.spi.writebytes(values[start:start + 4096])


    def init_display(self):
        self.command(0x11) # software reset and exit sleep mode for sending any other commands
        time.sleep(0.12)

        # MADCTL: configure orientation and pixel-row order
        self.command(0x36)
        self.data([0x00])

        # COLMOD: use 16-bit RGB565 color( 65536 posiible colors)
        self.command(0x3A)
        self.data([0x05]) 

        # INVON: enable color inversion required for the 2inch lcd module from waveshare
        self.command(0x21)

        # DISPON: enable the display output
        self.command(0x29)
        time.sleep(0.02)

    def set_window(self, x0, y0, x1, y1):
        self.command(0x2A)
        self.data([x0 >> 8, x0 & 0xFF, x1 >> 8, x1 & 0xFF])

        self.command(0x2B)
        self.data([y0 >> 8, y0 & 0xFF, y1 >> 8, y1 & 0xFF])

        self.command(0x2c)


    def display(self, image):
        image = image.convert("RGB").resize((self.WIDTH, self.HEIGHT))
        pixels = np.asarray(image, dtype=np.uint16)

        # RGB565 packs 8-bit channels into 16buts
        # RRRRR GGGGG BBBBB
        red = (pixels[:, :, 0] & 0xF8) << 8
        green = (pixels[:, :, 1] & 0xFC) << 3
        blue = pixels[:, :, 2] >> 3
        rgb565 = (red | green | blue).astype(">u2")

        self.set_window(0, 0, self.WIDTH - 1, self.HEIGHT -1)
        self.data(rgb565.tobytes())

    def close(self):
        self.spi.close()