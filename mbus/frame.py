# -*- coding: utf-8 -*-

from lib.constants import *
from lib.crc import checksum


class FrameParser(object):

    STATE_IDLE = 0
    STATE_SHORT = 1
    STATE_LONG = 2

    def __init__(self):
        self.reset()

    def reset(self):
        self.state = self.STATE_IDLE
        self.buffer = ""

    def feed(self, byte):

        b = ord(byte)

        # ACK frame
        if b == 0xE5:
            return {"type": "ack"}

        if self.state == self.STATE_IDLE:

            if b == MBUS_FRAME_SHORT_START:
                self.buffer = byte
                self.state = self.STATE_SHORT
                return None

            elif b == MBUS_FRAME_LONG_START:
                self.buffer = byte
                self.state = self.STATE_LONG
                return None

            return None

        self.buffer += byte

        if self.state == self.STATE_SHORT and len(self.buffer) == 5:
            frame = self._parse_short(self.buffer)
            self.reset()
            return frame

        if self.state == self.STATE_LONG:

            if len(self.buffer) >= 6:
                length = ord(self.buffer[1])
                full_len = length + 6
                if len(self.buffer) == full_len:
                    frame = self._parse_long(self.buffer)
                    self.reset()
                    return frame

        return None

    def _parse_short(self, raw):

        if ord(raw[4]) != MBUS_FRAME_STOP:
            return None

        if checksum(raw[1:3]) != ord(raw[3]):
            return None

        return {
            "type": "short",
            "control": ord(raw[1]),
            "address": ord(raw[2])
        }

    def _parse_long(self, raw):

        if ord(raw[-1]) != MBUS_FRAME_STOP:
            return None

        length = ord(raw[1])
        data_end = 4 + length

        if checksum(raw[4:data_end]) != ord(raw[data_end]):
            return None

        return {
            "type": "long",
            "control": ord(raw[4]),
            "address": ord(raw[5]),
            "ci": ord(raw[6]),
            "data": raw[7:data_end]
        }