# -*- coding: utf-8 -*-

def checksum(data):
    """
    Calculate M-Bus checksum (8-bit sum)
    """
    s = 0
    for b in data:
        if isinstance(b, str):
            b = ord(b)
        s = (s + b) & 0xFF
    return s