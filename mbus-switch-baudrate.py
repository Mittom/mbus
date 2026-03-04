#!/usr/bin/env python2
# -*- coding: utf-8 -*-

import sys
from mbus.protocol import MBus
from lib.constants import CI_SET_BAUDRATE


BAUD_MAP = {
    300: 0x01,
    600: 0x02,
    1200: 0x03,
    2400: 0x04,
    4800: 0x05,
    9600: 0x06,
    19200: 0x07
}


def usage():
    print("Usage:")
    print("  mbus-serial-set-baudrate <device> <primary_address> <new_baudrate> [current_baudrate]")
    sys.exit(1)


def main():

    if len(sys.argv) < 4:
        usage()

    device = sys.argv[1]
    address = int(sys.argv[2])
    new_baudrate = int(sys.argv[3])

    current_baudrate = 2400
    if len(sys.argv) >= 5:
        current_baudrate = int(sys.argv[4])

    if new_baudrate not in BAUD_MAP:
        print("Unsupported baudrate")
        sys.exit(1)

    bus = MBus(device, current_baudrate)
    bus.connect()

    print("Switching slave %d to baudrate %d..." % (address, new_baudrate))

    payload = chr(BAUD_MAP[new_baudrate])

    response = bus.send_user_data(address,
                                  CI_SET_BAUDRATE,
                                  payload)

    if response:
        print("Baudrate change command sent.")
        print("Reconnect using new baudrate.")
    else:
        print("No response from device.")

    bus.disconnect()


if __name__ == "__main__":
    main()