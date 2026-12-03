"""HDL logic modules (HDL-ML01 / HDL-MCLog family): their universal switches.

Copyright (c) 2026 Marsh - AR Smart Home (arsmarthome.co.za).

A logic module keeps universal switches of its own, numbered 1-254, which its
logic tables and the keypads programmed against it switch on and off. These
are NOT Home Assistant's own universal switches (the 250.250 virtual device
in virtual_device.py, or the universal_switch device type): this module only
reads the ones that live on a logic module, so the scan can offer them by the
names the installer gave them in HDL Studio.

Everything here is taken from HDL Studio V1.9.65 (DeviceCommon.dll,
DeviceCommon.Logic.ReadUVList / SaveUVList / LogicUVInfo.TestChannel):

* 0xDA28 [switch_no] -> 0xDA29: the name of one universal switch. Studio
  asks for every switch 1-254 in turn and reads the 20-byte name from
  payload[2..21]. It never uses payload[1], so neither does this.
* 0xDA2A [switch_no, name x20]: Studio's save of the same name (not used).
* The logic page's test button sends the ordinary UniversalSwitchControl
  (0xE01C) [switch_no, 255 | 0] to the logic module itself, so the switches
  live at the logic module's own address and the standard universal-switch
  status read (0xE018 -> 0xE019) and control reply (0xE01D) apply to them.

Studio's logic page never reads the switches' live on/off state and has no
handling for the module announcing a change its own logic made, so imported
switches also get a light periodic status read (see LOGIC_SWITCH_SCAN_INTERVAL).
The reply operate code is the request + 1, like every other HDL read/reply
pair this integration uses; it has not been confirmed on a live bus yet, so a
module that answers nothing just imports no logic switches.
"""
from __future__ import annotations

from typing import Final

from .classify import catalog_family
from .const import HDL_NO_ENTITY_ROLES
from .ir_library import decode_name

READ_NAME_OP: Final = b"\xda\x28"
READ_NAME_REPLY: Final = "0xDA29"
# Studio's ReadUVList loops 1..254 inclusive.
LOGIC_UV_MIN: Final = 1
LOGIC_UV_MAX: Final = 254
# Seconds between status reads of an imported logic switch. Keypad changes
# arrive at once (the module answers each 0xE01C on the bus); this only
# catches changes the module's own logic makes, if it doesn't announce them.
LOGIC_SWITCH_SCAN_INTERVAL: Final = 30


def is_logic_module(type_code: str | None) -> bool:
    """True for a logic module (by catalogue family or the built-in list)."""
    if not type_code:
        return False
    return (
        catalog_family(type_code) == "logic"
        or HDL_NO_ENTITY_ROLES.get(type_code) == "logic"
    )


def parse_name_reply(payload) -> tuple[int, str | None] | None:
    """0xDA29 -> (switch_no, name or None if unnamed), or None if unusable."""
    try:
        p = [int(b) & 0xFF for b in payload]
    except (TypeError, ValueError):
        return None
    if not p or not LOGIC_UV_MIN <= p[0] <= LOGIC_UV_MAX:
        return None
    return p[0], decode_name(p[2:22]) if len(p) > 2 else None
