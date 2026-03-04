# -*- coding: utf-8 -*-

import xml.etree.ElementTree as ET


class XMLWriter(object):

    def build(self, telegram):

        root = ET.Element("MBusData")

        header = ET.SubElement(root, "SlaveInformation")

        ET.SubElement(header, "Id").text = str(telegram.id)
        ET.SubElement(header, "Manufacturer").text = telegram.manufacturer
        ET.SubElement(header, "Version").text = str(telegram.version)
        ET.SubElement(header, "Medium").text = telegram.medium
        ET.SubElement(header, "AccessNumber").text = str(telegram.access_number)
        ET.SubElement(header, "Status").text = str(telegram.status)
        ET.SubElement(header, "Signature").text = str(telegram.signature)

        data = ET.SubElement(root, "DataRecords")

        for rec in telegram.records:

            r = ET.SubElement(data, "DataRecord")

            ET.SubElement(r, "Function").text = \
                telegram.FUNCTION_MAP.get(rec.function, "Instantaneous value")

            ET.SubElement(r, "StorageNumber").text = str(rec.storage)
            ET.SubElement(r, "Tariff").text = str(rec.tariff)
            ET.SubElement(r, "Device").text = str(rec.device)

            ET.SubElement(r, "Unit").text = rec.vif_info.get("unit", "")
            ET.SubElement(r, "Value").text = str(rec.value)
            ET.SubElement(r, "Type").text = rec.vif_info.get("name", "Unknown")

        return ET.tostring(root)