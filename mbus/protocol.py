# -*- coding: utf-8 -*-

import time

from lib.constants import *
from lib.serialport import SerialPort
from mbus.frame import FrameParser


class MBus(object):

    def __init__(self, device, baudrate=2400, timeout=1.0, retries=3):

        self.serial = SerialPort(device, baudrate, timeout)
        self.parser = FrameParser()
        self.timeout = timeout
        self.retries = retries
        self.fcb = 0

    def connect(self):
        self.serial.open()

    def disconnect(self):
        self.serial.close()

    # ------------------------------------------------------------
    # Send frame raw
    # ------------------------------------------------------------
    def _send(self, data):
        self.serial.write(data)

    # ------------------------------------------------------------
    # Receive state machine based
    # ------------------------------------------------------------
    def _receive(self):

        start = time.time()

        while time.time() - start < self.timeout:

            chunk = self.serial.read(1)
            if not chunk:
                continue

            frame = self.parser.feed(chunk)
            if frame:
                return frame

        return None

    # ------------------------------------------------------------
    # Build short frame
    # ------------------------------------------------------------
    def _build_short(self, control, address):

        frame = [
            MBUS_FRAME_SHORT_START,
            control,
            address
        ]

        cs = (control + address) & 0xFF

        frame.append(cs)
        frame.append(MBUS_FRAME_STOP)

        return "".join([chr(b) for b in frame])

    # ------------------------------------------------------------
    # Toggle FCB
    # ------------------------------------------------------------
    def _toggle_fcb(self):
        self.fcb ^= 1

    # ------------------------------------------------------------
    # SND_NKE
    # ------------------------------------------------------------
    def snd_nke(self, address):

        control = MBUS_CONTROL_SND_NKE

        frame = self._build_short(control, address)

        self._send(frame)

        return self._receive()

    # ------------------------------------------------------------
    # REQ_UD2 with FCB retry logic
    # ------------------------------------------------------------
    def request_ud2(self, address):

        for _ in range(self.retries):

            control = MBUS_CONTROL_REQ_UD2

            if self.fcb:
                control |= MBUS_CONTROL_MASK_FCB

            control |= MBUS_CONTROL_MASK_FCV

            frame = self._build_short(control, address)

            self._send(frame)

            response = self._receive()

            if response:
                self._toggle_fcb()
                return response

        return None

    def send_user_data(self, address, ci, payload):
        # Build long frame manually
        data = payload
        length = len(data) + 3

        frame = [
            MBUS_FRAME_LONG_START,
            length,
            length,
            MBUS_FRAME_LONG_START,
            MBUS_CONTROL_SND_UD,
            address,
            ci
        ]

        for b in data:
            frame.append(ord(b))

        cs = 0
        for b in frame[4:]:
            cs = (cs + b) & 0xFF

        frame.append(cs)
        frame.append(MBUS_FRAME_STOP)

        raw = "".join([chr(b) for b in frame])

        self._send(raw)

        return self._receive()  