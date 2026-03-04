#!/usr/bin/env python2
# -*- coding: utf-8 -*-

import sys
import time

from mbus.protocol import MBus
from mbus.telegram import Telegram


def usage():
    print("Usage:")
    print("  mbus-serial-scan-secondary <device> <secondary_id> [baudrate]")
    print("")
    print("Example:")
    print("  mbus-serial-scan-secondary /dev/ttyS0 12345678 2400")
    print("  mbus-serial-scan-secondary /dev/ttyS0 1234FFFF 9600")
    sys.exit(1)


def wildcard_match(device_id, pattern):

    device_id = "%08d" % device_id

    for i in range(8):
        if pattern[i] == 'F':
            continue
        if pattern[i] != device_id[i]:
            return False

    return True


def main():

    if len(sys.argv) < 3:
        usage()

    device = sys.argv[1]
    pattern = sys.argv[2]

    if len(pattern) != 8:
        print("Secondary ID must be 8 characters")
        sys.exit(1)

    baudrate = 2400
    if len(sys.argv) >= 4:
        baudrate = int(sys.argv[3])

    bus = MBus(device, baudrate)
    bus.connect()

    print("Scanning secondary addresses...")

    found = []

    for addr in range(0, 251):

        try:
            bus.snd_nke(addr)
            response = bus.request_ud2(addr)

            if not response:
                continue

            if response["type"] != "long":
                continue

            telegram = Telegram(response)

            if wildcard_match(telegram.id, pattern):
                print("Match found:")
                print("  Primary: %d" % addr)
                print("  Secondary ID: %08d" % telegram.id)
                found.append((addr, telegram.id))

        except:
            pass

    if not found:
        print("No matching device found.")

    bus.disconnect()


if __name__ == "__main__":
    main()