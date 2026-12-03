"""Scan results: each group lists new devices first, ones in config underneath."""
import asyncio
import importlib
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import stub_ha  # noqa: E402

PKG_DIR = os.path.abspath(os.path.join(HERE, "..", "custom_components", "ar_hdl_buspro"))
PKG = stub_ha.install(PKG_DIR)
const = importlib.import_module(f"{PKG}.const")
cf = importlib.import_module(f"{PKG}.config_flow")
FAILS = []

# The stubs make voluptuous/selectors opaque; record the form shape instead.
import types  # noqa: E402

cf.vol = types.SimpleNamespace(
    Schema=lambda d: d,
    Optional=lambda k, default=None: k,
    Required=lambda k, default=None: k,
)
cf.section = lambda schema, opts=None: schema
cf.selector = types.SimpleNamespace(
    SelectOptionDict=lambda **kw: kw,
    SelectSelector=lambda cfg: cfg,
    SelectSelectorConfig=lambda **kw: kw,
    SelectSelectorMode=types.SimpleNamespace(LIST="list", DROPDOWN="dropdown"),
    BooleanSelector=lambda *a, **k: "bool",
    TextSelector=lambda *a, **k: "text",
)


def check(label, cond, detail=""):
    print(("ok  " if cond else "FAIL") + f" {label}" + (f" -- {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(label)


class Disc:
    def __init__(self, code, dev_id, channels):
        self.type_code = code
        self.type_name = "Unknown"
        self.subnet_id, self.device_id = 1, dev_id
        self.remark = None
        self.address = f"1.{dev_id}"
        self.key = f"1-{dev_id}"
        self.op_codes = {"ReadStatusOfChannelsResponse"}
        self.channel_count = channels
        self.self_functions = None
        self.dimmer_evidence = False
        self.looks_like_keypad = False
        self.dali_channel_types = None
        self.payloads = {}


def section_fields(form, cat):
    """{field key: [option values] or None} for one section, in order."""
    inner = form["data_schema"].get(cat)
    if inner is None:
        return None
    return {k: ([o["value"] for o in v["options"]] if isinstance(v, dict) else None)
            for k, v in inner.items()}


async def main():
    # 1.13 is already configured (one channel), 1.14 and 1.15 are new relays.
    old = Disc("0x01C1", 13, 12)
    new1 = Disc("0x01C1", 14, 12)
    new2 = Disc("0x01C1", 15, 12)
    existing = [{"id": "x", const.CONF_DEVICE_TYPE: "switch", const.CONF_NAME: "Old",
                 const.CONF_SUBNET_ID: 1, const.CONF_DEVICE_ID: 13, const.CONF_CHANNEL: 1}]

    class Entry:
        entry_id = "e1"
        options = {const.CONF_DEVICES: existing}

    def make():
        flow = cf.ARHDLOptionsFlow.__new__(cf.ARHDLOptionsFlow)
        flow.hass = None
        flow._entry = Entry()
        flow._scan_results = [old, new1, new2]
        flow._pending_scan_options = None
        flow._climate_limit_queue = []
        flow.async_create_entry = lambda title="", data=None: data
        flow.async_show_form = lambda **kw: kw
        return flow

    form = await make().async_step_scan_results(None)
    relays = section_fields(form, cf.SCAN_CAT_RELAYS)
    check("relays section exists", relays is not None, list(form["data_schema"]))
    if relays is None:
        return
    keys = list(relays)
    check("new list first, config list after",
          keys.index(const.CONF_DISCOVERED) < keys.index(cf.CONF_DISCOVERED_CONFIGURED), keys)
    check("new list = 1.14, 1.15", relays[const.CONF_DISCOVERED] == ["1-14", "1-15"], relays)
    check("config list = 1.13", relays[cf.CONF_DISCOVERED_CONFIGURED] == ["1-13"], relays)
    check("no ✓ marker left in labels",
          "in config" not in make()._discovery_label(old, "switch", False))
    check("counts in description", form["description_placeholders"] == {"found": "3", "new": "2"},
          form["description_placeholders"])

    def saved_addrs(result):
        return sorted({(d[const.CONF_DEVICE_ID]) for d in result.get(const.CONF_DEVICES, [])})

    # Select-all ticks only the new ones.
    r = await make().async_step_scan_results({
        cf.SCAN_CAT_RELAYS: {cf.CONF_SELECT_ALL: True},
        const.CONF_SPLIT_CHANNELS: True, const.CONF_DIMMER_CODES: ""})
    devs = r[const.CONF_DEVICES]
    check("select-all imports 1.14 and 1.15, leaves 1.13 alone",
          sum(1 for d in devs if d[const.CONF_DEVICE_ID] == 13) == 1
          and sum(1 for d in devs if d[const.CONF_DEVICE_ID] == 14) == 12
          and sum(1 for d in devs if d[const.CONF_DEVICE_ID] == 15) == 12, saved_addrs(r))

    # Ticking a configured one fills its missing channels only.
    r = await make().async_step_scan_results({
        cf.SCAN_CAT_RELAYS: {cf.CONF_DISCOVERED_CONFIGURED: ["1-13"]},
        const.CONF_SPLIT_CHANNELS: True, const.CONF_DIMMER_CODES: ""})
    ch13 = sorted(d[const.CONF_CHANNEL] for d in r[const.CONF_DEVICES] if d[const.CONF_DEVICE_ID] == 13)
    check("config line fills gaps, no duplicate", ch13 == list(range(1, 13)), ch13)

    # A group with nothing new shows only the config list (no select-all).
    flow = make()
    flow._scan_results = [old]
    only = section_fields(await flow.async_step_scan_results(None), cf.SCAN_CAT_RELAYS)
    check("nothing new: just the config list",
          only is not None and list(only) == [cf.CONF_DISCOVERED_CONFIGURED], only)

    for f in ("strings.json", "translations/en.json", "translations/no.json"):
        import json
        d = json.load(open(os.path.join(PKG_DIR, f), encoding="utf-8"))
        secs = d["options"]["step"]["scan_results"]["sections"]
        check(f"{f}: both list names in every group",
              all("discovered_configured" in s["data"] and "discovered" in s["data"] for s in secs.values()))


asyncio.run(main())
print("FAILED:", FAILS) if FAILS else print("all ok")
sys.exit(1 if FAILS else 0)
