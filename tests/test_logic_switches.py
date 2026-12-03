"""Logic-module universal switches: scan names, picker group, read-only import.

Copyright (c) 2026 Marsh - AR Smart Home (arsmarthome.co.za).

    python3 tests/test_logic_switches.py

Covers logic_switch.py (taken from HDL Studio V1.9.65's DeviceCommon.Logic:
0xDA28 [n] -> 0xDA29 with the 20-byte name at payload[2..21], n = 1-254),
the scan phase that reads them, the "Logic switches" group in the scan picker
(new / already in config), and the import as read-only universal-switch
binary sensors that poll every 30 s and never send a command. Also the sensor
state: any non-zero status is on (HDL writes 255) and it is unknown until the
module first answers.
"""
import asyncio
import importlib
import os
import sys
import types

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import stub_ha  # noqa: E402

PKG_DIR = os.path.abspath(os.path.join(HERE, "..", "custom_components", "ar_hdl_buspro"))
PKG = stub_ha.install(PKG_DIR)
const = importlib.import_module(f"{PKG}.const")
ls = importlib.import_module(f"{PKG}.logic_switch")
discovery = importlib.import_module(f"{PKG}.discovery")
cf = importlib.import_module(f"{PKG}.config_flow")
sensor_mod = importlib.import_module(f"{PKG}.pybuspro.devices.sensor")
FAILS = []

LOGIC_CODE = 0x0455  # HDL logic module (const.HDL_NO_ENTITY_ROLES)
NAMES = {1: "Night mode", 2: "Away", 12: "Garden lights auto", 200: "All off armed"}


def check(label, cond, detail=""):
    print(("ok  " if cond else "FAIL") + f" {label}" + (f" -- {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(label)


def name_reply(no, name=None):
    raw = (name or "").encode()[:20]
    return [no, 0] + list(raw) + [0] * (20 - len(raw))


def test_parse():
    check("named reply", ls.parse_name_reply(name_reply(12, "Garden lights auto")) == (12, "Garden lights auto"))
    check("unnamed reply -> None name", ls.parse_name_reply(name_reply(3)) == (3, None))
    check("FF-filled name -> None", ls.parse_name_reply([4, 0] + [0xFF] * 20) == (4, None))
    check("switch 254 accepted", ls.parse_name_reply(name_reply(254, "Last"))[0] == 254)
    check("switch 0 / 255 rejected", ls.parse_name_reply(name_reply(0, "x")) is None
          and ls.parse_name_reply(name_reply(255, "x")) is None)
    check("junk rejected", ls.parse_name_reply(None) is None and ls.parse_name_reply([]) is None)
    check("logic module recognised", ls.is_logic_module("0x0455"))
    check("relay is not a logic module", not ls.is_logic_module("0x01C1"))


class Tg:
    def __init__(self, op_hex, payload, src=(1, 50), code=LOGIC_CODE):
        self.operate_code = None
        self.payload = payload
        self.source_address = src
        udp = [0] * 30
        udp[19], udp[20] = code >> 8, code & 0xFF
        udp[21], udp[22] = int(op_hex[2:4], 16), int(op_hex[4:6], 16)
        self.udp_data = udp
        self.source_device_type = None


class FakeLogic:
    """Answers 0xDA28 like a logic module with a few named switches."""

    def __init__(self, scanner, answers=True, drop_first=()):
        self.scanner, self.answers, self.sent = scanner, answers, []
        self.drop = set(drop_first)
        self.network_interface = self
        self.allowed_source_ips = None

    async def send_telegram(self, t):
        op = bytes(t.operate_code)
        self.sent.append((op, list(t.payload)))
        if not self.answers or op != ls.READ_NAME_OP:
            return
        no = t.payload[0]
        if no in self.drop:  # lost on the first pass, answers the retry
            self.drop.discard(no)
            return
        self.scanner._on_telegram(Tg("0xDA29", name_reply(no, NAMES.get(no))))


def _scan(answers=True, drop_first=()):
    scanner = discovery.BusScanner.__new__(discovery.BusScanner)
    scanner._found = {}
    bus = FakeLogic(scanner, answers, drop_first)
    scanner._buspro = bus
    dev = discovery.DiscoveredDevice(subnet_id=1, device_id=50, type_code="0x0455",
                                     type_name="Unknown", remark="Logic timer")
    scanner._found[(1, 50)] = dev
    old = discovery._FRAME_GAP, discovery._LOGIC_LISTEN
    discovery._FRAME_GAP, discovery._LOGIC_LISTEN = 0, 0.01
    try:
        asyncio.run(scanner._read_logic_switch_names())
    finally:
        discovery._FRAME_GAP, discovery._LOGIC_LISTEN = old
    return dev, bus


def test_scan():
    dev, bus = _scan(drop_first={12, 200})
    check("every switch 1-254 answered (after retry)", len(dev.logic_uv_names) == 254, str(len(dev.logic_uv_names)))
    check("only named switches offered", dev.logic_switches == NAMES, str(dev.logic_switches))
    check("read payload is Studio's [n]", (ls.READ_NAME_OP, [254]) in bus.sent
          and all(len(p) == 1 for _op, p in bus.sent))
    check("dropped replies were asked again", sum(1 for _o, p in bus.sent if p == [12]) == 2)
    silent, sbus = _scan(answers=False)
    check("silent module: only the 10-switch probe is sent", len(sbus.sent) == 10 and not silent.logic_switches,
          str(len(sbus.sent)))
    return dev


# --- picker and import ---------------------------------------------------
cf.vol = types.SimpleNamespace(Schema=lambda d: d, Optional=lambda k, default=None: k,
                               Required=lambda k, default=None: k)
cf.section = lambda schema, opts=None: schema
cf.selector = types.SimpleNamespace(
    SelectOptionDict=lambda **kw: kw, SelectSelector=lambda cfg: cfg,
    SelectSelectorConfig=lambda **kw: kw,
    SelectSelectorMode=types.SimpleNamespace(LIST="list", DROPDOWN="dropdown"),
    BooleanSelector=lambda *a, **k: "bool", TextSelector=lambda *a, **k: "text",
)


def make_flow(dev, existing):
    class Entry:
        entry_id = "e1"
        options = {const.CONF_DEVICES: existing}

    flow = cf.ARHDLOptionsFlow.__new__(cf.ARHDLOptionsFlow)
    flow.hass = None
    flow._entry = Entry()
    flow._scan_results = [dev]
    flow._pending_scan_options = None
    flow._climate_limit_queue = []
    flow.async_create_entry = lambda title="", data=None: data
    flow.async_show_form = lambda **kw: kw
    return flow


async def test_picker_and_import(dev):
    # Switch 1 was imported before; switch 2 was added by hand as a control.
    existing = [
        {"id": "a", const.CONF_DEVICE_TYPE: const.DEVICE_TYPE_BINARY_SENSOR, const.CONF_NAME: "Night mode",
         const.CONF_SUBNET_ID: 1, const.CONF_DEVICE_ID: 50,
         const.CONF_BINARY_KIND: const.BINARY_KIND_UNIVERSAL_SWITCH, const.CONF_SUB_NUMBER: 1},
        {"id": "b", const.CONF_DEVICE_TYPE: const.DEVICE_TYPE_UNIVERSAL_SWITCH, const.CONF_NAME: "Away",
         const.CONF_SUBNET_ID: 1, const.CONF_DEVICE_ID: 50, const.CONF_SUB_NUMBER: 2},
    ]
    form = await make_flow(dev, existing).async_step_scan_results(None)
    group = form["data_schema"].get(cf.SCAN_CAT_LOGIC_SWITCHES)
    check("Logic switches group shown", group is not None, list(form["data_schema"]))
    if group is None:
        return
    new = [o["value"] for o in group[const.CONF_DISCOVERED]["options"]]
    done = [o["value"] for o in group[cf.CONF_DISCOVERED_CONFIGURED]["options"]]
    labels = [o["label"] for o in group[const.CONF_DISCOVERED]["options"]]
    check("new: switches 12 and 200", new == ["1-50|logic_uv:12", "1-50|logic_uv:200"], str(new))
    check("already in config: 1 and 2", done == ["1-50|logic_uv:1", "1-50|logic_uv:2"], str(done))
    check("label carries the Studio name", any('switch 12  ·  "Garden lights auto"' in l for l in labels), str(labels))
    gw = form["data_schema"].get(cf.SCAN_CAT_GATEWAYS) or {}
    gw_labels = [o["label"] for k in gw for o in (gw[k]["options"] if isinstance(gw[k], dict) else [])]
    check("logic module line points at the group", any("under Logic switches" in l for l in gw_labels), str(gw_labels))

    r = await make_flow(dev, [dict(d) for d in existing]).async_step_scan_results({
        cf.SCAN_CAT_LOGIC_SWITCHES: {cf.CONF_SELECT_ALL: True,
                                      cf.CONF_DISCOVERED_CONFIGURED: ["1-50|logic_uv:1"]},
        const.CONF_SPLIT_CHANNELS: True, const.CONF_DIMMER_CODES: ""})
    devs = r[const.CONF_DEVICES]
    added = [d for d in devs if d["id"] not in ("a", "b")]
    check("select-all imports the two new ones only", sorted(d[const.CONF_SUB_NUMBER] for d in added) == [12, 200],
          str(added))
    g = next((d for d in added if d[const.CONF_SUB_NUMBER] == 12), {})
    check("imported read-only: binary sensor, universal switch kind",
          g.get(const.CONF_DEVICE_TYPE) == const.DEVICE_TYPE_BINARY_SENSOR
          and g.get(const.CONF_BINARY_KIND) == const.BINARY_KIND_UNIVERSAL_SWITCH, str(g))
    check("at the logic module's address", (g.get(const.CONF_SUBNET_ID), g.get(const.CONF_DEVICE_ID)) == (1, 50))
    check("named after Studio", g.get(const.CONF_NAME) == "Garden lights auto", str(g))
    check("status read every 30 s", g.get(const.CONF_SCAN_INTERVAL) == 30, str(g))
    check("re-ticking a configured one adds nothing", len(devs) == 4, str(len(devs)))
    check("Home Assistant's own universal switch untouched",
          next(d for d in devs if d["id"] == "b") == existing[1])


def test_sensor_state():
    s = sensor_mod.Sensor.__new__(sensor_mod.Sensor)
    s._universal_switch_number = 12
    s._universal_switch_status = 0
    s._universal_switch_known = False
    check("unknown before any reply", s.universal_switch_is_on is None)
    s._universal_switch_known = True
    for status, want in ((0, False), (1, True), (255, True)):
        s._universal_switch_status = status
        check(f"status {status} -> {'on' if want else 'off'}", s.universal_switch_is_on is want)


test_parse()
scanned = test_scan()
asyncio.run(test_picker_and_import(scanned))
test_sensor_state()
print("FAILED:", FAILS) if FAILS else print("all ok")
sys.exit(1 if FAILS else 0)
