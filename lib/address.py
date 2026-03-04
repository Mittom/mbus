# -*- coding: utf-8 -*-


def decode_manufacturer(m_id):

    c1 = ((m_id >> 10) & 0x1F) + 64
    c2 = ((m_id >> 5) & 0x1F) + 64
    c3 = (m_id & 0x1F) + 64

    return chr(c1) + chr(c2) + chr(c3)


def decode_medium(medium):

    table = {
        0x00: "Other",
        0x02: "Electricity",
        0x03: "Gas",
        0x04: "Heat",
        0x07: "Water"
    }

    return table.get(medium, "Unknown")