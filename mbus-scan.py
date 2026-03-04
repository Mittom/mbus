#!/usr/bin/env python2
# -*- coding: utf-8 -*-

import sys
from mbus.protocol import MBus


def usage():
    print("Usage:")
    print("  mbus-serial-scan <device> [baudrate]")
    sys.exit(1)


def main():

    if len(sys.argv) < 2:
        usage()

    device = sys.argv[1]

    baudrate = 2400
    if len(sys.argv) >= 3:
        baudrate = int(sys.argv[2])

    bus = MBus(device, baudrate)
    bus.connect()

    print("Scanning primary addresses...")

    found = bus.scan()

    for addr in found:
        print("Found device at primary address: %d" % addr)

    if not found:
        print("No devices found.")

    bus.disconnect()


if __name__ == "__main__":
    main()