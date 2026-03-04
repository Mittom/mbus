# -*- coding: utf-8 -*-

import os
import termios
import fcntl
import select
import time


class SerialPort(object):

    def __init__(self, device, baudrate=2400, timeout=1.0):
        self.device = device
        self.baudrate = baudrate
        self.timeout = timeout
        self.fd = None

    # ------------------------------------------------------------
    # Open serial port (8E1 default for M-Bus)
    # ------------------------------------------------------------
    def open(self):

        self.fd = os.open(self.device, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)

        attrs = termios.tcgetattr(self.fd)

        # iflag
        attrs[0] = 0

        # oflag
        attrs[1] = 0

        # cflag
        attrs[2] = termios.CREAD | termios.CLOCAL | termios.PARENB
        attrs[2] |= termios.CS8

        # lflag
        attrs[3] = 0

        # set baud
        baud = self._baud_to_flag(self.baudrate)
        termios.cfsetispeed(attrs, baud)
        termios.cfsetospeed(attrs, baud)

        termios.tcsetattr(self.fd, termios.TCSANOW, attrs)

        # blocking mode
        fl = fcntl.fcntl(self.fd, fcntl.F_GETFL)
        fcntl.fcntl(self.fd, fcntl.F_SETFL, fl & ~os.O_NONBLOCK)

    def close(self):
        if self.fd:
            os.close(self.fd)
            self.fd = None

    def write(self, data):
        os.write(self.fd, data)

    def read(self, size=256):

        ready, _, _ = select.select([self.fd], [], [], self.timeout)
        if not ready:
            return ""

        return os.read(self.fd, size)

    # ------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------
    def _baud_to_flag(self, baud):
        table = {
            300: termios.B300,
            600: termios.B600,
            1200: termios.B1200,
            2400: termios.B2400,
            4800: termios.B4800,
            9600: termios.B9600,
            19200: termios.B19200,
        }
        return table.get(baud, termios.B2400)