"""
this file is meant to control the spi display from waveshare, 
there is a need for PIL and spidev to control the display,
since this runs on the raspberrypi zero 2w, the commands for the spi commands 
should be stored inside of an array for easy access
"""

import numpy as np
import time
import spidev
import PIL

array = np.array()

INIT_SEQ = np.array([
    0x11, 0, 120,                       # SLPOUT is software reset of all registers
    0x36, 1, 0x00, 0,                   # MADCTL is what sets the screen rotation, mirror and rgb vs BGR
    0x3A, 1, 0x05, 0,                   # COLMOD is what sets the pixel color depth format(RGB565)
    0xB2, 5, 0x0C, 0x0C, 0x00, 0x33, 0, # Porch setting
    0xB7, 1, 0x35, 0,                   # gate control
    0xBB, 1, 0x19, 0,                   # VCOM setting
    0x21, 0, 0,                         # INVON: display inversion on
    0x29, 0, 20,                        # DSIPON: display on
], dtype=np.uint8)

def run_init(spi, dc_pin, seq=INIT_SEQ):
    i=0
    n= len(seq)
    while i <n:
        cmd = int(seq[i])
        data_len = int(seq[i+1])
        data_start = i + 2
        data_end = data_start + data_len
        delay_ms = int(seq[data_end])

        # send Command (DC = 0)
        dc_pin.off()
        spi.writebytes([cmd])

        # send Data Parameters if present (DC, 1)
        if data_len > 0:
            dc_pin.on()
            spi.writebytes2(seqpdata_start:data_end)

        # waut if required
        if delay_ms > 0:
            time.sleep(delay_ms / 1000.0)

        i = data_end
