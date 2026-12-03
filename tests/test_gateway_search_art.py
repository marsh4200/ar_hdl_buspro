"""Gateway detection runs as a progress step with the magnifying glass.

Copyright (c) 2026 Marsh - AR Smart Home (arsmarthome.co.za).

    python3 tests/test_gateway_search_art.py

Both places that search the network for gateways (first setup, and "Detect
gateway on the network" in a hub's options) now show a progress step with
frontend/gateway_search.svg while the 3 s UDP probe runs, then carry on to
the same pick list as before. "Scan again" searches again.
"""
import asyncio
import importlib
import json
import os
import sys
import types

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import stub_ha  # noqa: E402

PKG_DIR = os.path.abspath(os.path.join(HERE, "..", "custom_components", "ar_hdl_buspro"))
PKG = stub_ha.install(PKG_DIR)
const = importlib.import_module(f"{PKG}.const")
cf = importlib.import_module(f"{PKG}.config_flow")
gd = importlib.import_module(f"{PKG}.gateway_discovery")
FAILS = []


def check(label, cond, detail=""):
    print(("ok  " if cond else "FAIL") + f" {label}" + (f" -- {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(label)


class GW:
    def __init__(self, ip):
        self.ip = ip
        self.label = f"HDL gateway {ip}"


def make_hass(loop):
    async def executor(fn, *a):
        return fn(*a)

    return types.SimpleNamespace(
        async_create_task=lambda coro, **kw: loop.create_task(coro),
        async_add_executor_job=executor,
        data={},
        config_entries=types.SimpleNamespace(async_entries=lambda *a, **k: []),
    )


def record(flow):
    flow.calls = []

    def progress(**kw):
        flow.calls.append(("progress", kw))
        return ("progress", kw)

    def done(**kw):
        flow.calls.append(("done", kw))
        return ("done", kw)

    def form(**kw):
        flow.calls.append(("form", kw))
        return ("form", kw)

    flow.async_show_progress = progress
    flow.async_show_progress_done = done
    flow.async_show_form = form
    flow.async_abort = lambda **kw: ("abort", kw)


async def main():
    loop = asyncio.get_running_loop()
    hass = make_hass(loop)
    searches = []

    async def fake_discover(hass_, timeout=3.0):
        searches.append(timeout)
        await asyncio.sleep(0.05)
        return [GW("192.168.1.50")]

    gd.async_discover_gateways = fake_discover
    cf._configured_gateways = lambda hass_: {}

    # --- first setup -----------------------------------------------------
    flow = cf.ARHDLConfigFlow.__new__(cf.ARHDLConfigFlow)
    cf.ARHDLConfigFlow.__init__(flow)
    flow.hass = hass
    flow._license_seen = True
    record(flow)
    kind, kw = await flow.async_step_user()
    check("setup: search shows a progress step", kind == "progress" and kw["step_id"] == "gateway_search"
          and kw["progress_action"] == "gateway_search", kw)
    check("setup: magnifying glass image", "/gateway_search.svg?v=" in kw["description_placeholders"]["search_image"])
    await kw["progress_task"]
    kind, kw = await flow.async_step_gateway_search()
    check("setup: done -> back to the pick list", kind == "done" and kw["next_step_id"] == "user", kw)
    kind, kw = await flow.async_step_user()
    check("setup: pick list lists the gateway", kind == "form" and kw["step_id"] == "user", kw)
    kind, kw = await flow.async_step_user({cf.CONF_GATEWAY_CHOICE: cf.CHOICE_RESCAN})
    await kw["progress_task"]
    check("setup: Scan again searches again", kind == "progress" and len(searches) == 2, (kind, searches))

    # --- options: detect gateway ------------------------------------------
    class Entry:
        entry_id = "e1"
        data = {const.CONF_GATEWAY_HOST: "192.168.1.10"}
        options = {const.CONF_DEVICES: []}

    opt = cf.ARHDLOptionsFlow.__new__(cf.ARHDLOptionsFlow)
    opt.hass = hass
    opt._entry = Entry()
    opt._gateway_search = None
    opt._found_gateways = None
    record(opt)
    kind, kw = await opt.async_step_detect_gateway()
    check("options: search shows a progress step", kind == "progress"
          and kw["step_id"] == "detect_gateway_search", kw)
    check("options: magnifying glass image", "/gateway_search.svg?v=" in kw["description_placeholders"]["search_image"])
    await kw["progress_task"]
    kind, kw = await opt.async_step_detect_gateway_search()
    check("options: done -> detect_gateway", kind == "done" and kw["next_step_id"] == "detect_gateway", kw)
    kind, kw = await opt.async_step_detect_gateway()
    check("options: pick list shown", kind == "form" and kw["step_id"] == "detect_gateway", kw)

    async def nothing(hass_, timeout=3.0):
        return []

    gd.async_discover_gateways = nothing
    opt2 = cf.ARHDLOptionsFlow.__new__(cf.ARHDLOptionsFlow)
    opt2.hass, opt2._entry, opt2._gateway_search, opt2._found_gateways = hass, Entry(), None, None
    record(opt2)
    _k, kw = await opt2.async_step_detect_gateway()
    await kw["progress_task"]
    await opt2.async_step_detect_gateway_search()
    kind, kw = await opt2.async_step_detect_gateway()
    check("options: nothing found still aborts as before", kind == "abort"
          and kw.get("reason") == "no_gateways_found", (kind, kw))


asyncio.run(main())
for f in ("strings.json", "translations/en.json", "translations/no.json"):
    d = json.load(open(os.path.join(PKG_DIR, f), encoding="utf-8"))
    check(f"{f}: search text in setup and options",
          "{search_image}" in d["config"]["progress"]["gateway_search"]
          and "{search_image}" in d["options"]["progress"]["gateway_search"])
check("gateway_search.svg shipped", os.path.exists(os.path.join(PKG_DIR, "frontend", "gateway_search.svg")))
print("FAILED:", FAILS) if FAILS else print("all ok")
sys.exit(1 if FAILS else 0)
