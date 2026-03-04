#!/usr/bin/env python2
# -*- coding: utf-8 -*-

import sys

from mbus.protocol import MBus
from mbus.telegram import Telegram
from lib.xmlwriter import XMLWriter


def usage():
    print("Usage:")
    print("  mbus-serial-request <device> <primary_address> [baudrate]")
    sys.exit(1)


def main():

    if len(sys.argv) < 3:
        usage()

    device = sys.argv[1]
    address = int(sys.argv[2])

    baudrate = 2400
    if len(sys.argv) >= 4:
        baudrate = int(sys.argv[3])

    bus = MBus(device, baudrate)
    bus.connect()

    bus.snd_nke(address)

    response = bus.request_ud2(address)

    if not response:
        print("No response")
        sys.exit(1)

    telegram = Telegram(response)

    xml = XMLWriter().build(telegram)

    print(xml)

    bus.disconnect()


if __name__ == "__main__":
    main()