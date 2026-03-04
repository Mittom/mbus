#!/usr/bin/env python2
# -*- coding: utf-8 -*-

import sys

from mbus.protocol import MBus
from mbus.telegram import Telegram
from lib.xmlwriter import XMLWriter


def main():

    if len(sys.argv) < 3:
        print("Usage: mbus-xml /dev/ttyS0 <primary_address>")
        sys.exit(1)

    device = sys.argv[1]
    address = int(sys.argv[2])

    bus = MBus(device)
    bus.connect()

    bus.snd_nke(address)

    frame = bus.request_ud2(address)

    if not frame:
        print("No response")
        sys.exit(1)

    telegram = Telegram(frame)

    writer = XMLWriter()
    print(writer.build(telegram))

    bus.disconnect()


if __name__ == "__main__":
    main()