"""Edit/add device forms: sections, clear picker labels, polling note.

Copyright (c) 2026 Marsh - AR Smart Home (arsmarthome.co.za).

    python3 tests/test_device_form_sections.py

The picker must say what each entry is (Motion / Light level / Temperature,
not three identical "binary_sensor" rows) and keep a physical sensor's
entities together. The form's fields are grouped into sections, the
handler flattens them back, fields that don't apply to the entry's kind are
hidden and kept as stored, and the polling note says who keeps a sensor up
to date.
"""
import asyncio
import importlib
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import stub_ha  # noqa: E402

PKG_DIR = os.path.abspath(os.path.join(HERE, "..", "custom_components", "ar_hdl_buspro"))
PKG = stub_ha.install(PKG_DIR)
c = importlib.import_module(f"{PKG}.const")
cf = importlib.import_module(f"{PKG}.config_flow")
FAILS = []


def check(label, cond, detail=""):
    print(("ok  " if cond else "FAIL") + f" {label}" + (f" -- {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(label)


def msp(name, sub, dev, ids):
    base = {c.CONF_NAME: name, c.CONF_SUBNET_ID: sub, c.CONF_DEVICE_ID: dev,
            c.CONF_DEVICE_HW_KIND: "sensors_in_one"}
    return [
        {**base, "id": ids + "m", c.CONF_DEVICE_TYPE: c.DEVICE_TYPE_BINARY_SENSOR,
         c.CONF_BINARY_KIND: c.BINARY_KIND_MOTION, c.CONF_SUB_NUMBER: 0,
         c.CONF_SCAN_INTERVAL: 2, c.CONF_MOTION_BYTE_INDEX: 6},
        {**base, "id": ids + "l", c.CONF_DEVICE_TYPE: c.DEVICE_TYPE_SENSOR,
         c.CONF_SENSOR_KIND: c.SENSOR_KIND_ILLUMINANCE, c.CONF_SCAN_INTERVAL: 60},
        {**base, "id": ids + "t", c.CONF_DEVICE_TYPE: c.DEVICE_TYPE_SENSOR,
         c.CONF_SENSOR_KIND: c.SENSOR_KIND_TEMPERATURE, c.CONF_SCAN_INTERVAL: 0,
         c.CONF_TEMP_OFFSET: -1},
    ]


DEVICES = msp("Passage MSP07M", 1, 21, "p") + msp("Lounge MSP07M", 1, 20, "l") + [
    {"id": "r1", c.CONF_DEVICE_TYPE: c.DEVICE_TYPE_SWITCH, c.CONF_NAME: "Kitchen",
     c.CONF_SUBNET_ID: 1, c.CONF_DEVICE_ID: 12, c.CONF_CHANNEL: 3},
]


def test_labels():
    labels = [o["label"] for o in cf._device_picker_options(DEVICES)]
    check("motion labelled by what it is", "Lounge MSP07M · Motion · 1.20 · polls every 2 s" in labels, str(labels))
    check("light level labelled", "Lounge MSP07M · Light level · 1.20 · polls every 60 s" in labels, str(labels))
    check("push-only shown", "Lounge MSP07M · Temperature · 1.20 · push only" in labels, str(labels))
    check("relay keeps its channel", "Kitchen · Relay switch · 1.12.3" in labels, str(labels))
    check("no two labels alike", len(set(labels)) == len(labels))
    order = [lab.split(" · ")[0] + "/" + lab.split(" · ")[1] for lab in labels]
    check("one sensor's entities together, motion first", order[:4] == [
        "Kitchen/Relay switch", "Lounge MSP07M/Motion", "Lounge MSP07M/Temperature",
        "Lounge MSP07M/Light level"], str(order))
    pres = {**DEVICES[0], c.CONF_PRESENCE: True}
    check("presence sensor says Presence", " · Presence · " in cf._device_label(pres))


def test_sections():
    fields = {k: k for k in (c.CONF_NAME, c.CONF_SUBNET_ID, c.CONF_DEVICE_ID, c.CONF_SENSOR_KIND,
                             c.CONF_DEVICE_HW_KIND, c.CONF_TEMP_OFFSET, c.CONF_SCAN_INTERVAL)}
    groups = cf._group_fields(fields)
    check("address section", list(groups["address"]) == [c.CONF_NAME, c.CONF_SUBNET_ID, c.CONF_DEVICE_ID])
    check("settings section", list(groups["settings"]) == [c.CONF_SENSOR_KIND, c.CONF_TEMP_OFFSET])
    check("polling section", list(groups["polling"]) == [c.CONF_SCAN_INTERVAL])
    check("hardware variant in advanced", list(groups["advanced"]) == [c.CONF_DEVICE_HW_KIND])
    check("empty sections left out", cf._group_fields({c.CONF_NAME: 1}).keys() == {"address"})
    flat = cf._flatten_sections({"address": {c.CONF_NAME: "x"}, "polling": {c.CONF_SCAN_INTERVAL: 5}})
    check("sections flatten back", flat == {c.CONF_NAME: "x", c.CONF_SCAN_INTERVAL: 5}, str(flat))
    check("flat input passes through", cf._flatten_sections({c.CONF_NAME: "y"}) == {c.CONF_NAME: "y"})


def test_hidden():
    lux, temp, motion = DEVICES[4], DEVICES[5], DEVICES[3]
    check("light level hides temperature fields",
          {c.CONF_TEMP_OFFSET, c.CONF_TEMP_FAHRENHEIT, c.CONF_TEMP_CHANNEL} <= cf._hidden_fields(lux))
    check("temperature keeps offset", c.CONF_TEMP_OFFSET not in cf._hidden_fields(temp))
    check("temperature channel only on touch panels", c.CONF_TEMP_CHANNEL in cf._hidden_fields(temp)
          and c.CONF_TEMP_CHANNEL not in cf._hidden_fields({**temp, c.CONF_DEVICE_HW_KIND: "panel"}))
    check("motion hides sub number", cf._hidden_fields(motion) == {c.CONF_SUB_NUMBER})
    dry = {**motion, c.CONF_BINARY_KIND: c.BINARY_KIND_DRY_CONTACT_1}
    check("dry contact hides motion fields",
          cf._hidden_fields(dry) == {c.CONF_MOTION_UV_SWITCH, c.CONF_MOTION_BYTE_INDEX})


def test_polling_note():
    motion, lux, temp = DEVICES[3], DEVICES[4], DEVICES[5]
    n = cf._polling_note(motion, DEVICES)
    check("poller says what it also updates", "every 2 s" in n and "Light level, Temperature" in n, n)
    check("poller warns about extra pollers", "one poller per sensor is enough" in n, n)
    n = cf._polling_note(temp, DEVICES)
    check("push-only sibling: 0 is fine", "Motion on this sensor asks every 2 s" in n and "0 is fine" in n, n)
    quiet = [{**d, c.CONF_SCAN_INTERVAL: 0} for d in DEVICES[3:6]]
    n = cf._polling_note(quiet[1], quiet)
    check("nothing polls: says so", "nothing on this sensor polls" in n, n)
    check("no note for relays", cf._polling_note(DEVICES[6], DEVICES) == "")


class Flow(cf.ARHDLOptionsFlow):
    def __init__(self, devices):
        self._devs = [dict(d) for d in devices]
        self.saved = None
        self.shown = None

    @property
    def devices(self):
        return [dict(d) for d in self._devs]

    def _save_devices(self, devices):
        self.saved = devices
        return "saved"

    def async_show_form(self, **kw):
        self.shown = kw
        return "form"

    def _purge_registry_for_device(self, target):
        pass


def test_edit_keeps_hidden_values():
    flow = Flow(DEVICES)
    flow._editing_device_id = "lt"  # Lounge temperature
    asyncio.run(flow.async_step_edit_device_form())
    ph = flow.shown["description_placeholders"]
    check("form describes the entry", ph["device_type"] == "temperature sensor", ph["device_type"])
    check("form carries the polling note", "Motion on this sensor" in ph["polling_note"])
    flow._editing_device_id = "ll"  # Lounge light level: temp fields hidden
    stored = next(d for d in DEVICES if d["id"] == "ll")
    stored_with_offset = {**stored, c.CONF_TEMP_OFFSET: 3}
    flow._devs = [stored_with_offset if d["id"] == "ll" else d for d in flow._devs]
    user = {
        "address": {c.CONF_NAME: "Lounge lux", c.CONF_SUBNET_ID: 1.0, c.CONF_DEVICE_ID: 20.0},
        "settings": {c.CONF_SENSOR_KIND: c.SENSOR_KIND_ILLUMINANCE},
        "polling": {c.CONF_SCAN_INTERVAL: 0.0},
        "advanced": {c.CONF_DEVICE_HW_KIND: "sensors_in_one"},
    }
    r = asyncio.run(flow.async_step_edit_device_form(user))
    got = next(d for d in (flow.saved or []) if d["id"] == "ll") if flow.saved else {}
    check("sectioned input saved", r == "saved" and got.get(c.CONF_NAME) == "Lounge lux"
          and got.get(c.CONF_SCAN_INTERVAL) == 0, str(got))
    check("hidden field kept as stored", got.get(c.CONF_TEMP_OFFSET) == 3, str(got))
    check("no section keys stored", not set(got) & set(cf.DEVICE_FORM_SECTIONS), str(got))


if __name__ == "__main__":
    test_labels()
    test_sections()
    test_hidden()
    test_polling_note()
    test_edit_keeps_hidden_values()
    print("ALL PASSED" if not FAILS else f"{len(FAILS)} FAILED")
    sys.exit(1 if FAILS else 0)
