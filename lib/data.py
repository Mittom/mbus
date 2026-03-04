# -*- coding: utf-8 -*-

import struct


def decode_int(data, signed=False):

    value = 0
    for i in range(len(data)):
        value |= ord(data[i]) << (8 * i)

    if signed:
        bits = len(data) * 8
        if value & (1 << (bits - 1)):
            value -= (1 << bits)

    return value


def decode_bcd(data):

    result = ""

    for b in data:
        v = ord(b)
        low = v & 0x0F
        high = (v >> 4) & 0x0F
        result = str(high) + str(low) + result

    return int(result)


def decode_float(data):
    if len(data) != 4:
        return 0.0
    return struct.unpack('<f', data)[0]