#!/usr/bin/env python2
# -*- coding: utf-8 -*-

import sys
from mbus.protocol import MBus
from lib.constants import CI_SET_PRIMARY_ADDRESS


def usage():
    print("Usage:")
    print("  mbus-serial-set-address <device> <current_address> <new_address> [baudrate]")
    sys.exit(1)


def main():

    if len(sys.argv) < 4:
        usage()

    device = sys.argv[1]
    current_address = int(sys.argv[2])
    new_address = int(sys.argv[3])

    baudrate = 2400
    if len(sys.argv) >= 5:
        baudrate = int(sys.argv[4])

    if new_address < 0 or new_address > 250:
        print("Invalid new address (0–250)")
        sys.exit(1)

    bus = MBus(device, baudrate)
    bus.connect()

    print("Setting primary address from %d to %d..." % (current_address, new_address))

    payload = chr(new_address)

    response = bus.send_user_data(current_address,
                                  CI_SET_PRIMARY_ADDRESS,
                                  payload)

    if response:
        print("Address successfully changed.")
    else:
        print("No response from device.")

    bus.disconnect()


if __name__ == "__main__":
    main()