# -*- coding: utf-8 -*-

from lib.constants import *
from lib.data import decode_int, decode_bcd, decode_float
from lib.address import decode_manufacturer, decode_medium
from lib.vif import decode_vif_chain


class DataRecord(object):

    def __init__(self):

        self.function = 0
        self.storage = 0
        self.tariff = 0
        self.device = 0

        self.dif = 0
        self.dife = []

        self.vif_info = None

        self.value = None
        self.raw = ""


class Telegram(object):

    FUNCTION_MAP = {
        0: "Instantaneous value",
        1: "Maximum value",
        2: "Minimum value",
        3: "Value during error state"
    }

    def __init__(self, frame_dict):

        self.records = []

        self.id = None
        self.manufacturer = ""
        self.version = 0
        self.medium = ""
        self.access_number = 0
        self.status = 0
        self.signature = 0

        self.ci = frame_dict.get("ci")
        self.data = frame_dict.get("data")

        self._parse()

    # ------------------------------------------------------------
    # Main parser
    # ------------------------------------------------------------
    def _parse(self):

        if self.ci == CI_RESPONSE_VARIABLE:
            self._parse_variable()

        elif self.ci == CI_RESPONSE_FIXED:
            self._parse_fixed()

        else:
            raise Exception("Unsupported CI")

    # ------------------------------------------------------------
    # VARIABLE DATA (0x72)
    # ------------------------------------------------------------
    def _parse_variable(self):

        data = self.data

        if len(data) < 12:
            return

        self.id = decode_bcd(data[0:4])
        man_raw = decode_int(data[4:6])
        self.manufacturer = decode_manufacturer(man_raw)
        self.version = ord(data[6])
        self.medium = decode_medium(ord(data[7]))

        self.access_number = ord(data[8])
        self.status = ord(data[9])
        self.signature = decode_int(data[10:12])

        index = 12

        while index < len(data):

            record = DataRecord()

            dif = ord(data[index])
            index += 1

            record.dif = dif

            if dif == 0x0F or dif == 0x1F:
                break

            # Function field
            record.function = (dif >> 4) & 0x03

            # Data length
            data_field = dif & 0x0F

            # Extension bit
            if dif & 0x80:
                while index < len(data):
                    dife = ord(data[index])
                    index += 1
                    record.dife.append(dife)

                    # Storage number
                    record.storage |= (dife & 0x0F) << (4 * len(record.dife))

                    # Tariff
                    record.tariff |= ((dife >> 4) & 0x03) << (2 * len(record.dife))

                    # Device
                    record.device |= ((dife >> 6) & 0x01) << len(record.dife)

                    if not (dife & 0x80):
                        break

            # VIF chain
            vif_info, index = decode_vif_chain(data, index)
            record.vif_info = vif_info

            # Length resolution
            length_table = {
                0x00: 0,
                0x01: 1,
                0x02: 2,
                0x03: 3,
                0x04: 4,
                0x05: 4,
                0x06: 6,
                0x07: 8,
            }

            length = length_table.get(data_field, 0)

            raw = data[index:index+length]
            index += length

            record.raw = raw

            signed = bool(dif & 0x08)

            if data_field <= 4:
                record.value = decode_int(raw, signed)
            elif data_field == 0x05:
                record.value = decode_float(raw)
            else:
                record.value = decode_bcd(raw)

            self.records.append(record)

    # ------------------------------------------------------------
    # FIXED DATA (0x73)
    # ------------------------------------------------------------
    def _parse_fixed(self):

        data = self.data

        if len(data) < 16:
            return

        self.id = decode_bcd(data[0:4])
        man_raw = decode_int(data[4:6])
        self.manufacturer = decode_manufacturer(man_raw)
        self.version = ord(data[6])
        self.medium = decode_medium(ord(data[7])

)
        self.access_number = ord(data[8])
        self.status = ord(data[9])
        self.signature = decode_int(data[10:12])

        # Two fixed counters
        counter1 = decode_int(data[12:16])
        counter2 = decode_int(data[16:20])

        r1 = DataRecord()
        r1.value = counter1
        r1.function = 0
        r1.vif_info = {"name": "Counter 1", "unit": "", "exponent": 0}

        r2 = DataRecord()
        r2.value = counter2
        r2.function = 0
        r2.vif_info = {"name": "Counter 2", "unit": "", "exponent": 0}

        self.records.append(r1)
        self.records.append(r2)