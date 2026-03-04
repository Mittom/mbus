# -*- coding: utf-8 -*-

VIF_PRIMARY = {
    0x00: ("Energy", "Wh", 0),
    0x01: ("Energy", "Wh", 1),
    0x02: ("Energy", "Wh", 2),
    0x03: ("Energy", "Wh", 3),
    0x04: ("Energy", "Wh", 4),
    0x08: ("Energy", "J", 0),
    0x10: ("Volume", "m3", 0),
    0x11: ("Volume", "m3", 1),
    0x12: ("Volume", "m3", 2),
    0x18: ("Mass", "kg", 0),
    0x20: ("On time", "s", 0),
    0x28: ("Power", "W", 0),
    0x30: ("Volume flow", "m3/h", 0),
    0x38: ("Flow temperature", "C", 0),
    0x39: ("Return temperature", "C", 0),
    0x40: ("Pressure", "bar", 0),
}


def decode_vif_chain(data, index):

    vif = ord(data[index])
    index += 1

    vif_info = {
        "name": "Unknown",
        "unit": "",
        "exponent": 0,
        "raw_vif": vif,
        "vife": []
    }

    base = vif & 0x7F

    if base in VIF_PRIMARY:
        name, unit, exponent = VIF_PRIMARY[base]
        vif_info["name"] = name
        vif_info["unit"] = unit
        vif_info["exponent"] = exponent

    # Extension chain
    if vif & 0x80:
        while index < len(data):
            vife = ord(data[index])
            index += 1
            vif_info["vife"].append(vife)

            if not (vife & 0x80):
                break

    return vif_info, index