"""Scan progress: animation image, live device count, frozen confirm text."""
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
cf = importlib.import_module(f"{PKG}.config_flow")
FAILS = []


def check(label, cond, detail=""):
    print(("ok  " if cond else "FAIL") + f" {label}" + (f" -- {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(label)


class FakeScanner:
    found_count = 0


class Flow(cf.ARHDLOptionsFlow):
    def __init__(self, hass):
        self.hass = hass
        self._scan_results = []
        self._scan_task = None
        self._scan_started = 0.0
        self._scan_duration = 10
        self._scan_error = None
        self._scanner = None
        self._scan_confirm_count = None
        self._scan_art_version = None
        self.progress = []
        self.shown = []

    def async_update_progress(self, value):
        self.progress.append(value)

    def async_show_progress(self, **kw):
        self.shown.append(kw)
        return kw


async def main():
    now = [0.0]
    loop = asyncio.get_running_loop()

    async def executor(fn, *a):
        return fn(*a)

    hass = types.SimpleNamespace(
        loop=types.SimpleNamespace(time=lambda: now[0]),
        async_create_task=lambda coro, **kw: loop.create_task(coro),
        async_add_executor_job=executor,
    )
    flow = Flow(hass)
    flow._scanner = FakeScanner()
    never = asyncio.Event()
    flow._scan_task = loop.create_task(never.wait())

    now[0] = 3.0
    flow._scanner.found_count = 4
    r = await flow.async_step_scan_bus()
    ph = r["description_placeholders"]
    check("phase 1 action", r["progress_action"] == "bus_scan")
    check("phase 1 countdown", ph["seconds_left"] == "7", ph)
    check("phase 1 live count", ph["devices_heard"] == "4", ph)
    check("phase 1 image", "/bus_scan.svg?v=" in ph["scan_image"] and ph["scan_image"].startswith("<img"), ph)
    check("ring at 30%", abs(flow.progress[-1] - 0.3) < 1e-9, flow.progress)

    now[0] = 11.0
    flow._scanner.found_count = 9
    r1 = await flow.async_step_scan_bus()
    flow._scanner.found_count = 10  # a late reply must not change the text
    now[0] = 12.0
    r2 = await flow.async_step_scan_bus()
    check("phase 2 action", r1["progress_action"] == "bus_scan_confirming")
    check("phase 2 image", "/bus_confirm.svg?v=" in r1["description_placeholders"]["scan_image"])
    check("phase 2 count frozen", r1["description_placeholders"] == r2["description_placeholders"]
          and r1["description_placeholders"]["devices_found"] == "9", r2)
    check("ring full in phase 2", flow.progress[-1] == 1.0, flow.progress)

    # Older HA without async_update_progress still works.
    del Flow.async_update_progress
    flow2 = Flow(hass)
    flow2._update_scan_progress(0.5)
    check("no progress API is fine", True)
    flow._scan_task.cancel()


asyncio.run(main())
for f in ("strings.json", "translations/en.json", "translations/no.json"):
    import json
    data = json.load(open(os.path.join(PKG_DIR, f), encoding="utf-8"))
    prog = data["options"]["progress"] if "progress" in data.get("options", {}) else data["config"]["progress"]
    check(f"{f}: placeholders", "{scan_image}" in prog["bus_scan"] and "{devices_heard}" in prog["bus_scan"]
          and "{devices_found}" in prog["bus_scan_confirming"])
for svg in ("bus_scan.svg", "bus_confirm.svg"):
    check(f"{svg} shipped", os.path.exists(os.path.join(PKG_DIR, "frontend", svg)))
print("FAILED:", FAILS) if FAILS else print("all ok")
sys.exit(1 if FAILS else 0)
