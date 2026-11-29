<p align="center">
  <img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/readme/hero.svg?sanitize=true" width="100%" alt="AR HDL BUSPRO: Home Assistant and an HDL Buspro bus connected by a live data line">
</p>

<h1 align="center">HDL Buspro &amp; Wireless Buspro for Home Assistant</h1>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=marsh4200&repository=ar_hdl_buspro&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open your Home Assistant instance and add this repository to HACS"></a>
</p>

<p align="center">
  <a href="https://hacs.xyz"><img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg?style=for-the-badge" alt="HACS Custom"></a>
  <a href="https://github.com/marsh4200/ar_hdl_buspro/releases"><img src="https://img.shields.io/github/v/release/marsh4200/ar_hdl_buspro?style=for-the-badge&color=9B1FB5" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/Home%20Assistant-2024.6%2B-18BCF2.svg?style=for-the-badge" alt="Home Assistant 2024.6 or newer">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-proprietary-8C00AA.svg?style=for-the-badge" alt="Proprietary licence"></a>
</p>

<p align="center">
  <b>Point it at your gateway, press <i>Scan bus</i>, tick what you want. Done.</b><br>
  Lights, relays, curtains, floor heating, AC, sensors, keypads, IR remotes and wireless panels, all from the Home Assistant UI.<br>
  No YAML. No address hunting. No HDL software on site.
</p>

<p align="center">
  <a href="#-install"><b>Install</b></a> ·
  <a href="#-set-up-in-7-steps"><b>Set up</b></a> ·
  <a href="#-guides"><b>Guides</b></a> ·
  <a href="#-reference"><b>Reference</b></a> ·
  <a href="#-troubleshooting"><b>Troubleshooting</b></a> ·
  <a href="#-faq"><b>FAQ</b></a> ·
  <a href="#-licensing"><b>Licensing</b></a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/overview-dashboard.png" width="100%" alt="Lights, relays, curtains, floor heating, AC and sensors from an HDL Buspro bus in Home Assistant">
</p>

---

## 🆕 What's new in 6.0

<table>
<tr>
<td width="50%" valign="top">

### 📺 IR remotes become named buttons
The scan reads your HDL IR module's stored devices and names a button for every action: *Lounge TV Power*, *Cinema ON*. Press once and the code fires.
<br>→ [IR modules guide](#-ir-modules-tv-projector-and-more)

</td>
<td width="50%" valign="top">

### 🔆 Keypad brightness
The AR HDL Manager now sets each keypad's **status LEDs** and **backlight**, with a live preview that dims as you drag.
<br>→ [AR HDL Manager guide](#-ar-hdl-manager-keypad-colours-and-brightness)

</td>
</tr>
<tr>
<td valign="top">

### 💡 LEDs that keep up with *All off*
Keypad LED updates now go out through one paced queue, so switching 20 lights at once no longer leaves LEDs lit over dark rooms.
<br>→ [Keypad LED sync guide](#-keypad-led-sync)

</td>
<td valign="top">

### 🧭 Clearer device editing
Every entry says what it is (*Lounge MSP07M · Motion · 1.20 · polls every 2 s*), and the form is split into tidy sections with polling advice.
<br>→ [Editing guide](#%EF%B8%8F-adding-and-editing-devices)

</td>
</tr>
</table>

Also: Home Assistant 2026.11 climate compatibility, and no more startup "blocking call" warning. Full notes on the [releases page](https://github.com/marsh4200/ar_hdl_buspro/releases).

---

## ✨ Why AR HDL BUSPRO

| Feature | What it does |
|---|---|
| 🔍 **One scan finds everything** | Every device on the bus is found, named and classified. Self-describing hardware reports its own type and channel layout; everything else is matched against a built-in catalogue of **~1,800 HDL device types**. |
| 📡 **Finds your gateway** | A broadcast probe on UDP 6000 lists every HDL gateway on the network, even across IP subnets on the same switch. |
| ✂️ **One entity per channel** | A 12-channel relay becomes 12 switches, a 6-channel dimmer 6 lights, a 2-curtain module 2 covers, ready to rename. |
| 💡 **Keypad LEDs stay in step** | Button LEDs follow their relays, even when the relay is switched from Home Assistant, and even on *All off*. |
| 🎨 **AR HDL Manager** | Set every keypad button's LED colours and brightness from a sidebar page, and save them to the keypad itself. |
| 🔘 **Spare buttons become triggers** | Point a free keypad button at Home Assistant and use it in any automation. |
| 📺 **IR remotes as buttons** | TV, projector, set-top box and AC codes stored in an HDL IR module, named and one press away. |
| 🛡️ **Ignores the neighbours** | Only telegrams from *your* gateway are used, so another HDL system on a shared network never leaks in. |
| 🔁 **Self-healing** | Automatic reconnect with backoff; quiet devices aren't polled forever. |

Part of the **1PM-HDL** suite · [1pm.co.za](https://www.1pm.co.za/)

<p align="center">
  <img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/readme/how-it-works.svg?sanitize=true" width="100%" alt="Home Assistant talks UDP on port 6000 to your HDL IP gateway, which drives the Buspro bus; a neighbour's gateway is ignored by the source-IP filter">
</p>

## 🧩 Supported hardware

| Platform | HDL hardware | You get |
|---|---|---|
| 💡 **Light** | Dimmer modules (MDT0601, MD0602, MRDA06 0-10V, …), MRCU dimmer channels, relay channels, DALI / DALI-2 controllers | Dimmable or on/off, ramp time, keypad LED sync, [colour lights](#-colour-lights-rgb-groups-and-dali-2) |
| 🔌 **Switch** | Relay modules (MR0410, MR0816, MR1210, MR1616, …), MRCU relays, Buspro wireless panels with built-in relays | One entity per relay channel, keypad LED sync |
| 🪟 **Cover** | Curtain modules (MW02 / MWM / MVSM families) **and** relay-pair curtains | Open / close / stop plus position: real on HDL curtain motors, estimated elsewhere |
| 🌡️ **Climate** | Floor heating (DLP panels and MFH06 modules), AC via an IR module, a touch panel or a DLP panel | See [Air conditioning and floor heating](#%EF%B8%8F-air-conditioning-and-floor-heating) |
| 📈 **Sensor** | 12-in-1, 8-in-1, 7-in-1 / MSP07M, HDL presence sensors (MSMW24BP), temperature sensors, touch-panel temperature and humidity | Broadcast plus optional polling |
| 🚶 **Binary sensor** | Motion and presence, dry-contact zones, universal switches, channel status | One entity per dry-contact zone |
| 🎛️ **Universal switch** | Any universal-switch number, including IR modules (HDL-MIRC04.40) | An on/off switch, or a press-once **button** |
| 🔘 **Keypad button** | Any spare keypad button sending a universal switch to Home Assistant | An on/off switch plus a press event |

---

## 📦 Install

**HACS (recommended)**

1. Press the **Add to HACS** button at the top of this page, or in HACS open ⋮ → **Custom repositories** and add `https://github.com/marsh4200/ar_hdl_buspro` as an **Integration**.
2. Install **AR HDL BUSPRO**.
3. Restart Home Assistant.

**Manual:** copy `custom_components/ar_hdl_buspro` into your `config/custom_components/` folder and restart Home Assistant.

**You'll need:** Home Assistant 2024.6 or newer, an HDL Buspro IP gateway (for example HDL-MBUS01IP) on the same network, and a licence (requested from inside the integration; see [Licensing](#-licensing)).

## 🚀 Set up in 7 steps

From nothing to a working system in about five minutes.

### 1. Add the hub

**Settings → Devices & Services → Add Integration → AR HDL BUSPRO**, then **Add hub**. There's nothing to fill in; the next screen finds the gateway for you.

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/setup-1-add-hub.png" width="760" alt="AR HDL BUSPRO integration page with the Add hub button"></p>

### 2. Pick your gateway

Every HDL gateway that answers on UDP 6000 is listed with the number of bus devices it heard, so on a site with several gateways the busy one is obvious. Use **Scan again** if the gateway was still booting, or **Enter address manually** if broadcasts are blocked.

On the next screen the port is normally `6000`, and *Local IP* stays blank unless you need to bind to a specific network interface.

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/setup-2-gateway.png" width="520" alt="Gateway picker listing detected HDL Buspro gateways with bus device counts"></p>

### 3. Open Configure

The hub appears straight away under **Hubs**. Click the ⚙️ **gear**: everything else lives there.

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/setup-3-hub.png" width="760" alt="AR HDL BUSPRO hub entry with the configure gear icon"></p>

### 4. Choose *Scan bus for devices*

<table>
<tr>
<td width="50%"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/setup-4-menu.png" alt="AR HDL BUSPRO configuration menu"></td>
<td>

| Option | What it's for |
|---|---|
| **Licence** | Server ID, licence status and key |
| **Gateway settings** | Change host, port or local IP |
| **Detect gateway on the network** | Re-run the probe (new DHCP lease, moved VLAN) |
| **Scan bus for devices** | ⬅️ **Start here** |
| **Add a device** | Manual entry for anything the scan can't reach |
| **Edit a device** | Rename, channel, polling, keypad LEDs, button or switch… |
| **Remove devices** | Tick and remove several at once (hardware untouched) |

</td>
</tr>
</table>

### 5. Pick how long to listen

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/setup-5-duration.png" width="520" alt="Bus scan listen duration slider"></p>

| Duration | When to use it |
|---|---|
| **10–15 s** | Quick re-scan after adding a module or two (15 s is the default) |
| **30 s** | First scan on a normal house |
| **45–60 s** | Large sites. Press a few keypad buttons and dim some lights while it runs |

Longer is never wrong, it just costs you the wait.

### 6. Let it work

A live countdown runs while the bus is listened to. At `0s` it switches to **confirming**: every device found is asked directly for its channel count, identity, keypad programming and IR actions. That takes a few extra seconds and is time-capped on very large buses.

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/setup-6-progress.png" width="780" alt="Bus scan countdown, then confirming channel counts"></p>

### 7. Tick and import

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/setup-7-results.png" width="660" alt="Scan results with type, HDL type code, channels and model for each device"></p>

Each line shows the **bus address** (subnet.device), **type**, **HDL type code**, **channels** and **model**. `✓ in config` means it's already set up; re-importing only fills gaps.

- **Wall panels** (DLP, Granite, Enviro) get one extra line per feature underneath: tick the temperature sensor, floor heating or AC that's actually installed.
- **Gateways, logic modules and plain keypads** are labelled and import nothing.
- **Split channels** (on by default) turns each channel into its own entity so you can name every load.
- **Dimmer type codes**: if a dimmer came in as a switch, put its code here (e.g. `0x0269`). It's remembered for good.

Submit, and your HDL system is in Home Assistant. 🎉 Nothing is overwritten or deleted, so you can re-scan any time.

> **Next:** set up the [AR HDL Manager](#-ar-hdl-manager-keypad-colours-and-brightness) for keypad colours, and check your [sensor polling](#-sensors-and-polling).

---

## 📚 Guides

| | Guide | |
|---|---|---|
| 🔍 | [The bus scan](#-the-bus-scan) | How devices are found and identified |
| ✏️ | [Adding and editing devices](#%EF%B8%8F-adding-and-editing-devices) | Manual entries, the edit form, removing |
| 📈 | [Sensors and polling](#-sensors-and-polling) | Motion, temperature, lux, humidity, and how often to ask |
| 🎨 | [AR HDL Manager](#-ar-hdl-manager-keypad-colours-and-brightness) | Keypad LED colours and brightness |
| 💡 | [Keypad LED sync](#-keypad-led-sync) | LEDs that follow their lights |
| 🔘 | [Keypad buttons in Home Assistant](#-keypad-buttons-in-home-assistant) | Spare buttons as automation triggers |
| 📺 | [IR modules](#-ir-modules-tv-projector-and-more) | TV, projector and AC codes as buttons |
| 🌡️ | [Air conditioning and floor heating](#%EF%B8%8F-air-conditioning-and-floor-heating) | DLP, IR module, touch panel, MFH06 |
| 🪟 | [Curtains](#-curtains) | Position, travel timer, relay pairs |
| 🌈 | [Colour lights](#-colour-lights-rgb-groups-and-dali-2) | RGB / RGBW groups and DALI-2 |
| 📶 | [Wireless panels](#-buspro-wireless-panels) | Panels with built-in relays |
| 📡 | [Finding your gateway](#-finding-your-gateway) | Detection, VLANs, neighbours |

### 🔍 The bus scan

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/readme/bus-scan.svg?sanitize=true" width="100%" alt="The four scan phases tick off while discovered devices appear in the results list"></p>

No need to walk the site writing down subnet, device and channel numbers: the integration asks the bus for you. The scan only sends **read** requests, runs in four time-capped phases, and changes nothing on your system.

| Phase | What happens |
|---|---|
| **1. Broadcast discovery** | Every 2.5 s a round of read requests covers every device class (channel status, sensors, motion, panel temperature, floor heating, dry contacts, universal switches, curtains, device name, and HDL's "read device module" `0xE548`). All other traffic in the window is harvested too. |
| **2. Directed follow-up** | Most relay and dimmer modules only answer a channel-status read sent to their own address, so each device found is asked for its channel count. |
| **3. Identification** | Anything that hasn't described itself is asked what it is, and its name (the device's own remark) and channel names are read, so entities carry real names. |
| **4. Keypads and IR modules** | Keypads and panels are asked what each button does, so relays can be linked for [LED sync](#-keypad-led-sync). IR modules are asked for their stored devices and actions, for [named buttons](#-ir-modules-tv-projector-and-more). |

Results are grouped: Dimmers, Colour lights, Relays, Curtains, Climate, Sensors, Dry contact inputs, Keypads and panels, Gateways and logic. Open a group and tick what to import, or switch on *Select everything in this group*.

**Channel names from HDL Studio** are read during the scan and shown in brackets: in the picker, in each switch and light's name (e.g. `2.2 Channel 2 (Entrance light)`), and as a read-only `channel_remark` attribute. The entity ID stays on the base name (e.g. `switch.2_2_channel_2`) and never carries the remark.

<details>
<summary><b>🔬 How a device is identified</b></summary>

<br>

Each device is classified using the most reliable information available, in this order:

| Priority | Source | Example |
|---|---|---|
| 1 | **Confirmed codes** pinned in the integration (from real installations) | `0x01BD` → 8-channel relay |
| 2 | **The device's own description** (its reply to `0xE548`) | "2 buttons + 1 relay" |
| 3 | **HDL device catalogue** (~1,800 type codes: model, family, channel layout) | `0x01C0` → HDL-MR0810, 8 relays |
| 4 | **What the device answered** during the scan | Answered a curtain read → cover |

A device that answers a channel-status read is never overruled by the catalogue, so real hardware always wins over a lookup. Panels follow what they answer: one that reports floor heating becomes a climate device, one that reports an onboard temperature becomes a sensor.

| The device answered… | Classified as |
|---|---|
| Sensor / sensors-in-one status | Sensor (temperature + lux + motion, humidity where fitted) |
| Floor-heating status | Climate |
| Panel temperature only | Sensor (temperature, plus humidity on touch panels) |
| Dry-contact status | Binary sensor (one per zone) |
| Curtain status | Cover |
| Channel status, with dimmer evidence or a dimmer type code | Light |
| Channel status, otherwise | Switch |
| Only ever *sent* commands | Keypad (labelled, not imported) |

Unknown hardware falls back to a switch on channel 1: never lost, always editable afterwards.

</details>

<details>
<summary><b>📋 Reading the results list</b></summary>

<br>

```
1.13  switch  ·  0x01C1  ·  12ch  ·  Relay module                          ✓ in config
1.21  light   ·  0x026D  ·  6ch   ·  Dimmer module (6ch)
1.37  switch  ·  0x0DCE  ·  18 relay + 4 dimmer  ·  Home control unit (HDL-MRCU)
2.1   switch  ·  "Lounge"  ·  0x13C3  ·  3ch  ·  Wireless relay panel (3 relays)
2.51  cover   ·  0x02C9  ·  2ch   ·  Curtain module (2ch, HDL-MW02.431)
2.60  keypad  ·  0x00AF  ·  Wall keypad  ·  buttons only, no entities
1.38  gateway ·  0x1209  ·  IP gateway (HDL-MBUS01IP.431)  ·  no entities
```

Left to right: **bus address** (subnet.device), **classified type**, the device's **name** if it has one, **HDL type code**, **channels**, and the **model**. Where a device described itself, its own function list is shown in brackets, e.g. `[2 button + 1 relay]`.

**Wall panels with more than buttons** (DLP, Enviro, Granite Display, "with temperature" panels…) get one extra line per feature:

```
2.60  keypad  ·  "Lounge DLP" · 0x00AF · Wall keypad  ·  buttons — tick its features below
2.60  temperature sensor  ·  Lounge DLP
2.60  floor heating       ·  Lounge DLP
2.60  air conditioner     ·  Lounge DLP
```

Each feature imports as its own entity and shows `✓ in config` once it's in.

</details>

<details>
<summary><b>✂️ Split channels, dimmers, keypads and re-scanning</b></summary>

<br>

**Split channels** (on by default) turns a `12ch` relay into 12 switches named `HDL 1.13 ch1` … `HDL 1.13 ch12`, ready to rename. It applies to lights, switches and covers. Mixed modules come in per channel with the right type each: an HDL-MRCU imports channels 1–17 and 22 as switches and 18–21 as dimmable lights. Turn it off to import a single entity per physical module.

**Dimmer imported as a switch?** Most dimmers are recognised from the catalogue. If one still lands as a switch, copy its type code from the results (e.g. `0x0269`) into **Dimmer type codes** (comma-separated for several: `0x0269, 0x0602`) and import. The codes are remembered permanently for every future scan on this entry.

**Plain keypads** are labelled `buttons only, no entities`. Their presses act on the loads you *did* import, and their LEDs are kept in step by [Keypad LED sync](#-keypad-led-sync). **Buspro wireless panels** are the exception: they have relays built in, so they import as switches. **Gateways and logic modules** are labelled `no entities`.

**Re-scanning is always safe.** Import never deletes or overwrites a device. Existing (subnet, device, channel) combinations are skipped, and each scan refreshes keypad LED links for the keypads it could read.

</details>

### ✏️ Adding and editing devices

Everything the scan does you can do by hand, and everything it imports you can refine, under **Configure**.

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/readme/edit-device.svg?sanitize=true" width="100%" alt="The Edit a device list naming every entry by what it is, and the edit form split into sections with a polling note"></p>

**Edit a device, step by step**

1. **Configure → Edit a device.** Every entry is labelled by what it is, its address and, for sensors, its polling: `Lounge MSP07M · Motion · 1.20 · polls every 2 s`. A physical device's entities sit together, motion first, so the three or four entities of one multisensor are easy to tell apart.
2. **Pick one.** The form opens in sections:
   - **Name and address**: friendly name, subnet, device, channel or number.
   - **Settings**: what this entity does (sensor kind, dimmable, curtain mode, show as switch or button, keypad LED buttons…).
   - **Polling**: the scan interval, for sensors and binary sensors.
   - **Advanced** (folded): hardware variant, motion byte, temperature channel and similar fine-tuning.
3. **Only what applies is shown.** A light-level sensor doesn't show the temperature offset or Fahrenheit option; a motion sensor doesn't show a sub number. Hidden values are kept, not lost.
4. **Read the polling note** at the top of a sensor's form. It tells you which entity keeps that sensor up to date, and warns when several poll or none do. See [Sensors and polling](#-sensors-and-polling).
5. **Submit.** The integration reloads with the change.

**Add a device** offers light, RGB / RGBW light, switch, universal switch, cover, climate, sensor, binary sensor and keypad button, each with its own form. **Remove devices** lets you tick several and remove them together; the hardware is never touched.

### 📈 Sensors and polling

Multisensors import as a **bundle** of entities under one device:

| Hardware | Readings |
|---|---|
| 12-in-1 (HDL-MS12.2C) | Temperature, lux, motion |
| 8-in-1 (HDL-MS08M.2C) | Temperature, lux, motion |
| 7-in-1 / MSP07M sensors-in-one | Temperature, lux, motion, humidity (when reported) |
| HDL presence sensor (MSMW24BP family) | Temperature, lux, presence (occupancy) |
| Granite Display / 4" touch panels | Temperature and **humidity** |
| HDL-MTS04 temperature sensor | Temperature |

Touch panels report humidity through HDL's analog-value read, the same way HDL's own software does; importing a Granite Display adds both sensors. By hand: *Add a device → Sensor*, sensor kind **humidity**, hardware variant **panel**. Every sensor exposes `last_telegram` and `raw_payload` attributes so you can see exactly what the hardware sent.

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/readme/sensor-polling.svg?sanitize=true" width="100%" alt="The motion entity polls every 2 seconds and one reply updates motion, temperature, light level and humidity"></p>

**How polling works.** The 7-in-1, 8-in-1 and MSP07M don't report a motion trip the moment it happens, so one entity asks the sensor for its status on a timer: the **scan interval**. The reply carries motion, temperature, light level and humidity together and updates **every** entity of that sensor. So one poller per physical sensor is all you need.

| Entity | A scan sets | Recommended | Why |
|---|---|---|---|
| **Motion** (the poller) | 2 s | **2–5 s** | This is how quickly motion is seen |
| **Temperature, light level, humidity** | 60 s | **0** (push only) | Already updated by the motion entity's reply; their own poll is extra bus traffic |
| **Added by hand** | 0 | Set one on the Motion entity | With nothing polling, a sensor only updates when it reports by itself |

> ⚠️ **Never set every entity of a multisensor to 0.** Nothing would poll, and motion would only move when the sensor happens to report.

**Many sensors?** Each poll is a request and a reply on the same 9600-baud bus that carries your switching and keypad LEDs. Roughly, for 11 multisensors:

| Motion interval | Bus frames per second | Share of the bus (approx.) | Slowest motion response |
|---|---|---|---|
| 2 s | ~11 | ~22 % | 2 s |
| 3 s | ~7 | ~15 % | 3 s |
| 5 s | ~4 | ~9 % | 5 s |

A good mix: **2 s** where motion switches lights (hallways, stairs, bathrooms), **5 s** where the sensor mainly gives presence, temperature or light level. Set it per sensor under **Edit a device → the Motion entity → Polling**.

### 🎨 AR HDL Manager: keypad colours and brightness

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/readme/manager.svg?sanitize=true" width="100%" alt="The AR HDL Manager page: a keypad drawn with its buttons, a button's on colour changing, and brightness sliders dimming the preview"></p>

A sidebar page for Home Assistant admins that sets each keypad button's LED colours and the keypad's brightness, and saves them **to the keypad itself**, so they stay even without Home Assistant.

**Add your keypads**

1. Open **AR HDL Manager** in the Home Assistant sidebar.
2. Press **Scan bus for keypads**. It finds the keypads that have adjustable colours. This scan is separate from the hub's device scan and adds no entities.
3. Tick the keypads you want and press **Add to manager**. They stay there after a restart. Use **Rename** to give each one a friendly name, or **Remove** to take it off the list.

**Set button colours**

1. Pick a keypad, then click a button on the drawing. **Read from keypad** loads what the keypad holds now.
2. Give the button a **Name** (shown on the drawing), then choose its **On colour** and **Off colour** with the picker, a hex code or a swatch.
3. **Show on, on the keypad** / **Show off, on the keypad** lights that LED on the wall in either colour so you can check it in the room. It switches nothing.
4. **Copy to all buttons** applies this button's colours to every button (on a DLP, to every button on this page).
5. **Preview all on** / **Preview all off** changes only the on-screen drawing.
6. Press **Save to keypad**. Nothing is written until you do; the button shows how many changes are waiting.

**Set brightness**

1. Under **Brightness**, drag **Status LEDs** and **Backlight** (0–100 %). The drawing dims as you drag.
2. Press **Save brightness**, or **Undo** to go back.
3. Press **Read from keypad** afterwards to confirm the panel kept the new levels.

> Brightness uses the same setting as HDL Studio. Only the two levels change: the panel's other settings in the same block (such as its button lock) are written back exactly as read. Panels without a backlight show only the status-LED slider; a panel that doesn't report a brightness setting shows none. Keypads without a colour setting are listed by the scan but can't be added.

### 💡 Keypad LED sync

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/readme/led-sync.svg?sanitize=true" width="100%" alt="Before 6.0 two keypad LEDs stay lit after All off; now every LED follows its light"></p>

An HDL keypad's button LED shows the button's own state, not the relay's. Switch the relay from Home Assistant, another keypad or HDL logic, and the LED goes out of step. AR HDL BUSPRO fixes that automatically:

- **The bus scan reads each keypad's button programming** (wired keypads and wireless panels) and links every button that switches a **single** relay or dimmer channel to that entity.
- **Whenever the channel changes**, from anywhere, the linked LEDs are set to match.
- **All on / all off stays in step.** Every LED update on a hub goes through one paced queue: one frame at a time, after the relay commands, always with each button's latest state. A burst of 20 lights can no longer overrun the gateway.
- **A button linked to two lights** stays lit while either is on.
- Buttons that drive **several** channels (an "all lights" button) are left unlinked. A wireless panel whose buttons can't be read falls back to button N = relay N.

**Check or change a link**

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/keypad-led-buttons.png" width="520" alt="Edit a device with the Keypad LED buttons field"></p>

1. **Configure → Edit a device →** the light or relay.
2. In **Keypad LED buttons**, enter `subnet.device:button`, comma-separated. Leave it empty to turn sync off for that entity.

```
2.1:2              # button 2 on the panel at 2.1
2.1:2, 1.50:4      # two keypads (two-way switching)
```

`2.8.3` is also accepted and saved as `2.8:3`. **DLP buttons** are numbered across pages: page 1 is buttons 1–8, page 2 is 9–16, and so on.

> **LED sync runs in Home Assistant.** If Home Assistant is off, panels go back to plain HDL behaviour.

### 🔘 Keypad buttons in Home Assistant

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/readme/keypad-trigger.svg?sanitize=true" width="100%" alt="A spare keypad button sends a universal switch to Home Assistant at 250.250, an event fires and an automation runs a scene"></p>

A keypad often has more buttons than loads. A spare button can become a **trigger for Home Assistant**: it shows up as an on/off switch, toggles with each press, and fires an event for your automations. Home Assistant answers on the bus at its own address, **`250.250`**.

**Set it up**

1. **On the keypad**, the spare button needs to send a **Universal Switch** to **`250.250`** with a free switch number, e.g. **200** (a different number per button). Ask whoever programmed your HDL system to set this up.
2. **In Home Assistant**, run **Scan bus for devices**. The scan reads the button's programming and creates a **keypad button** entity, already linked to its LED. Or add it by hand: *Add a device → Keypad button*, switch number `200`, Keypad LED buttons `2.1:4`.
3. **Not sure of the keypad's address and button?** Open **Developer Tools → Events**, listen to `ar_hdl_buspro_keypad_button` and press it: the event shows `keypad` (e.g. `2.8`) and `button` (e.g. `3`), so the link is `2.8:3`. The **Keypad LED buttons** field is the keypad's own address, not `250.250`.

**What you get**

- **Press the button** → the entity toggles, the LED behaves normally (Home Assistant confirms the command so the keypad doesn't flash), and `ar_hdl_buspro_keypad_button` fires. DLPs send their real state and are followed exactly; panels that always send the same status toggle on each press.
- **Toggle the entity in Home Assistant** → the button's LED follows.
- The state survives a restart. Several keypads can share one switch number and stay in step.

Nothing is switched on the bus. It's a trigger, so wire it to anything:

```yaml
triggers:
  - trigger: event
    event_type: ar_hdl_buspro_keypad_button
    event_data:
      switch_number: 200
      state: "on"        # the new state; leave out to fire on every press
actions:
  - action: scene.turn_on
    target:
      entity_id: scene.movie_night
```

> If the LED **flashes three times and goes off**, the keypad isn't getting Home Assistant's confirmation: check the target is `250.250`, the integration is running and licensed, and the gateway is reachable.

### 📺 IR modules: TV, projector and more

<p align="center"><img src="https://raw.githubusercontent.com/marsh4200/ar_hdl_buspro/main/images/readme/ir-buttons.svg?sanitize=true" width="100%" alt="Pressing a named IR button in Home Assistant makes the HDL IR module fire its code and the TV and projector switch on"></p>

An HDL IR module (HDL-MIRC04.40 family) fires a stored IR code when one of its universal switches is sent. It keeps no state, so its universal switches import as **buttons**: press one and the code fires once.

**Import your IR remotes**

1. Run **Configure → Scan bus for devices** and tick the IR module (it's listed as `universal_switch`).
2. The scan reads the module the way HDL Studio does: its **24 stored devices** with the names you gave them, and what each universal switch does on **ON** and on **OFF** (the module stores the two separately).
3. Every configured action becomes its own button, named after the device and the key:

| Button | Sends | Attribute `ir_action` |
|---|---|---|
| *Lounge IR Lounge TV Power* | universal switch 1 ON | Lounge TV Power (universal switch 1 ON) |
| *Lounge IR Cinema ON* / *Lounge IR Cinema OFF* | universal switch 3 ON / OFF | Cinema ON (universal switch 3 ON) … |

Key names come from HDL's own IR library (TV, projector, set-top box, DVD, fan, AC). The scan takes up to about 12 seconds longer per IR module. If a module doesn't answer these reads, you get one button for switch 1 and add the rest by hand.

**Switch or button, your choice.** Any universal switch can be either: *Edit a device* → **Show as** *Switch* or *Button*, and for a button **Button sends** *ON* or *OFF*. Existing universal switches stay switches until you change them.

### 🌡️ Air conditioning and floor heating

**DLP panels.** The scan imports a DLP's AC as *Air conditioner on a DLP panel*, using the AC protocol HDL Studio uses for that panel: classic DLPs `0xE0EC` / `0xE0EE`, OLED TILE DLPs `0x19AE` / `0x19B0`, `0x08DF` the HVAC protocol. All five modes (Cool, Heat, Fan, Auto, Dry), fan speed, setpoint and the panel's room temperature. DLP entries imported by older versions find the right protocol by themselves at startup (the `ac_protocol` attribute shows what was found). Floor heating on a DLP imports as its own climate entity.

**Floor heating modules** (HDL-MFH06 family) import one climate entity per heating channel; by hand, choose *Floor heating module channel* and set HVAC No. to the channel (1–6).

**AC via an IR module or a touch panel** isn't found by the scan; add it under **Configure → Add a device → Climate**:

| | Via an IR module | Via a touch panel |
|---|---|---|
| **Hardware** | HDL-MIRC04.40 (4 "live AC panel" channels) | HDL-MPTL4C.48 Granite Display, HDL-MPTLC43.46-A Enviro and family |
| **Address** | the **module's** subnet/device | the **panel's** subnet/device |
| **Climate protocol** | *Air conditioner via IR module* | *Air conditioner via touch panel* |
| **HVAC No.** | 1–4, one entity per AC | the panel's AC slot (AC 1 = 1, …) |
| **Modes** | Cool, Heat, Fan only, Auto, Dry | Cool, Heat |
| **Fan** | Auto, Low, Medium, High | Auto, Low, Medium, High |
| **Notes** | Narrow **AC HVAC modes to offer** for cooling-only units | Room temperature from the panel (temperature channel `1`, or `0` for none). Setpoint 16–30 °C. Screen changes show up straight away |

Swing and the panel's own setpoint limits aren't supported yet. If something misbehaves, please open an issue with a [debug log](#-debug-logging).

### 🪟 Curtains

Curtain modules (MW02, MWM and MVSM) import as **covers** with open / close / stop; a two-curtain module splits into two covers.

Each curtain has a **Use travel timer** toggle (under *Add a device* / *Edit a device*):

- **Off (default): the HDL system decides.** HDL curtain and roller motors (MWM / MVSM families) report their own position, so the **position slider** sends a real percentage and shows where the curtain actually is, including after a keypad or remote moves it and after a restart. This is detected automatically. Curtain controllers without a position report (MW02 / MW04) get plain open / close / stop with no slider, and the module's own limit switches decide where it stops.
- **On: travel timer.** A second screen asks for the full travel time (default 15 s). The slider is then an *estimate* worked out from that time, and **Recalibrate via nearest endpoint before repositioning** (off by default) runs to the nearer endpoint first.

**Relay-pair curtains** (a motor on two relay channels plus a travel timer) are added by hand: *Add a device → Cover → mode: relay pair*.

### 🌈 Colour lights: RGB groups and DALI-2

**LED dimmer wired as RGB / RGBW.** A dimmer module doesn't know its channels are colours; HDL Studio keeps that in its own project. For HDL LED dimmer modules (MDLED0407 4-ch, MDLED0605 / MLED0605 / ADLED0605 6-ch) the scan therefore offers extra lines you can tick: **RGBW light with colour wheel (ch 1-4)** and **RGB light with colour wheel** (ch 1-3, plus 4-6 on a 6-channel module). For any other dimmer, use **Configure → Add a device → RGB / RGBW light**: subnet / device of the dimmer, colour type, and which channel is red, green, blue (and white).

You get one light with brightness and a colour wheel. Each channel is still an ordinary dimmer channel on the bus, so a keypad or scene changing them moves the colour wheel too. A 6-channel module takes two RGB groups, or one RGBW group plus two plain dimmers. Leave **Replace lights/switches already set up on these channels** ticked and plain lights on those channels are removed, so two entities never fight over one channel.

**DALI-2 controllers** (`0x10D4`, `0x10D6`, `0x10D7`) report each channel's type, so the scan asks (the same request HDL Studio uses) and imports colour channels as colour lights: tunable white (CCT), RGB, RGBW, RGBCW and RGBWAF. On-off channels import as on/off lights, everything else as ordinary dimmers. You can also set **DALI-2 colour channel type** on any light under *Edit a device*. The controller doesn't report colour back, so the colour shown is the last one set from Home Assistant (kept across restarts).

### 📶 Buspro wireless panels

Wireless wall panels (`0x1391`, `0x13C2`, `0x13C3`) have relays built in behind the switch, usually with more buttons than relays. They import as **one switch per relay** with [keypad LED sync](#-keypad-led-sync).

- `0x1391` and `0x13C3` import 3 relays.
- `0x13C2` is sold with **1 or 3 relays** under the same code. If the panel reports its relay count during the scan, that's used; otherwise it imports 3 and you can delete the unused channels.

Wireless panels don't answer HDL's channel-status read, so their state comes from switching events. They're asked a few times after a restart, then left alone instead of being polled forever.

### 📡 Finding your gateway

You never need to know the gateway's IP up front. HDL gateways broadcast on UDP `6000` to `255.255.255.255`, which crosses IP subnets as long as the devices share a layer-2 switch.

- **During setup**, a broadcast probe lists every gateway that answers.
- **Later**, *Configure → Detect gateway on the network* runs the same probe. Handy after a new DHCP lease, a VLAN move, or on a site you didn't install.

> **Several HDL systems on one network?** Detection lists them all. Once you pick one, the source-IP filter ignores the others, so neighbouring installations never leak into your entities.

---

## 📖 Reference

<details>
<summary><b>🏷️ Recognised HDL type codes</b></summary>

<br>

These codes are confirmed from real installations and always take priority. Anything not listed is still identified automatically.

| Code | Classified as | Hardware |
|---|---|---|
| `0x0095` / `0x009C` | Climate | DLP panels |
| `0x0086` | Sensor or Climate | HDL-MTS04.20 4-ch temperature sensor on HDL, DLP2 panel on Smart-Bus; decided by what the device answers |
| `0x0890` | Climate | HDL-MPTL4C.48 Granite Display; also imports its temperature and humidity sensors |
| `0x0260` / `0x026D` / `0x0269` / `0x027E` | Light (dimmer) | MDT0601 / MD0602 / MDT06015 6-ch dimmers |
| `0x0011` | Light (dimmer) | HDL-MRDA06 / SB-DN-6B0-10v 6-ch 0-10V dimmer |
| `0x10D3`–`0x10D7` | Light (dimmer / colour) | DALI-2 64-ch controllers; `0x10D4` / `0x10D6` / `0x10D7` also report colour channels |
| `0x164B` | Light (dimmer) | HDL-MPD01-RF.28 1-ch wireless dimmer |
| `0x01AC`, `0x01BD`, `0x01BF`, `0x01C1`, `0x01C2` | Switch | Relay modules (4 / 8 / 12 / 16 ch) |
| `0x0DCE` | Switch + Light | HDL-MRCU home control unit: channels 1–17 and 22 as switches, 18–21 as dimmable lights |
| `0x1391` / `0x13C3` / `0x13C2` | Switch | Buspro wireless panels with built-in relays |
| `0x1589` / `0x158A` | Switch | HDL-MPR01-RF.28 1-ch / HDL-MPR02-RF.28 2-ch wireless relays |
| `0x25E5` / `0x25E8` / `0x02C9` | Cover | Curtain motors and HDL-MW02.431 2-ch curtain module |
| `0x0073` / `0x0077` / `0x0166` | Binary sensor | 4-zone and 24-zone dry-contact modules |
| `0x0134` / `0x0141` / `0x0135` | Sensor bundle | 12-in-1 (HDL-MS12.2C) / 8-in-1 |
| `0x0138` / `0x0148` / `0x0150` | Sensor bundle | 7-in-1 / MSP07M sensors-in-one |
| `0x0187` / `0x018F` / `0x05E4` | Sensor bundle | HDL presence sensor, occupancy entity |
| `0x0514`–`0x0518` | Universal switch (buttons) | HDL-MIRC01T / HDL-MIRC04.40 IR modules |
| `0x012B`, `0x00AF`, `0x08DB`, `0x080D`, `0x084D`, `0x239C`, `0x238C`, `0x08CA` | Keypad | Wall keypads, DLP panels and Granite Display keypads (labelled, not imported) |
| `0x02F5` / `0x1209` / `0x120B` / `0x0455` / `0x0457` | Gateway / Logic | Mesh gateway, HDL-MBUS01IP.431 IP gateways, logic modules (labelled, not imported) |

Found a device that comes in wrong? The scan log prints every device's type code. Open an ["Unrecognised device / type code"](https://github.com/marsh4200/ar_hdl_buspro/issues/new?template=unsupported_device.yml) issue with the code and what the hardware is, and it gets added.

</details>

<details>
<summary><b>🛠️ Actions (services)</b></summary>

<br>

**`ar_hdl_buspro.activate_scene`**

```yaml
action: ar_hdl_buspro.activate_scene
data:
  address: [1, 74]        # subnet, device id
  scene_address: [3, 5]   # area, scene number
```

**`ar_hdl_buspro.set_universal_switch`**

```yaml
action: ar_hdl_buspro.set_universal_switch
data:
  address: [1, 74]
  switch_number: 100
  status: 1               # 1 = on, 0 = off
```

**`ar_hdl_buspro.send_message`**: a raw telegram, for anything else

```yaml
# Single-channel control: channel 1 to 100% over 3 seconds
action: ar_hdl_buspro.send_message
data:
  address: [1, 74]
  operate_code: [0, 49]        # 0x0031 SingleChannelControl
  payload: [1, 100, 0, 3]      # channel, level %, running-time min, sec
```

```yaml
# Set a keypad button's LED: button 2 on the panel at 2.1, on
action: ar_hdl_buspro.send_message
data:
  address: [2, 1]
  operate_code: [227, 216]     # 0xE3D8 panel control
  payload: [17, 2, 1]          # 17 = button status, button, 1 on / 0 off
```

If HDL's protocol can say it, `send_message` can send it.

</details>

<details>
<summary><b>🔌 How the connection works</b></summary>

<br>

- HDL Buspro over IP is **connectionless UDP**. The gateway can't be "pinged", so the config entry is created immediately and connectivity shows through entity availability.
- The integration binds UDP port `6000` to hear broadcasts. If something else on the host owns 6000, it falls back to another port: **commands still work**, but broadcasts from other bus devices are missed (polling still works).
- The **source-IP filter** is installed on connect and shown in diagnostics. Without it, a neighbouring HDL system's broadcasts would appear as phantom devices.
- After a restart, each channel is asked for its status a few times. Devices that never answer are then checked every 10 minutes instead of every 20 seconds, which keeps the bus and wireless mesh quiet.
- Keypad LED updates go through one paced queue per hub (one frame every 50 ms), after the relay commands.
- Downloadable config-entry **diagnostics** redact the host.

</details>

### 🐞 Debug logging

Run this in **Developer tools → Actions → YAML mode**:

```yaml
action: logger.set_level
data:
  custom_components.ar_hdl_buspro: debug
  ar_hdl_buspro.telegram: debug
  ar_hdl_buspro.buspro: debug
```

Reproduce the problem (or run a bus scan), then **Settings → System → Logs → Download full log**. Set it back to `info` afterwards.

## 🧯 Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| **Gateway detection finds nothing** | Home Assistant and the gateway must share a layer-2 segment for broadcasts. Routed networks / VLANs block them: allow UDP 6000 broadcast forwarding or use *Enter address manually*. Check the host firewall isn't dropping UDP 6000. |
| **Scan finds nothing, but the gateway was detected** | Make sure nothing else on the same host (another Buspro program, another Home Assistant instance) is bound to port 6000. Try a 60-second scan and press a few keypad buttons during it. |
| **A DLP or wall panel shows as "keypad"** | Tick its feature lines underneath (temperature sensor, floor heating, air conditioner). The panel line itself only covers the buttons. |
| **A device came in as the wrong type** | Open an issue with its type code from the scan list. For dimmers, use the *Dimmer type codes* box meanwhile. |
| **Motion is slow, or never changes** | Check the sensor's **Motion** entity has a scan interval (2–5 s). If every entity of that sensor is on 0, nothing polls. The edit form's polling note tells you. |
| **Everything feels sluggish on a big site** | Too much polling. Leave only the Motion entity of each multisensor polling, and use 5 s where instant motion doesn't matter. See [Sensors and polling](#-sensors-and-polling). |
| **Keypad LED doesn't follow a relay** | Check *Edit a device → Keypad LED buttons* on that relay. Empty means no link was found: run a bus scan, or type it in (`subnet.device:button`). |
| **Keypad LED lights for the wrong relay** | Remove the wrong entry from *Keypad LED buttons*, or re-run a bus scan. |
| **Spare keypad button flashes 3 times and goes off** | Its target must be Universal Switch at **`250.250`**; check the integration is running and licensed. |
| **Spare keypad button does nothing in Home Assistant** | Add it as **Keypad button** (not *Universal switch*) with the same switch number, or run a bus scan. |
| **Keypad button works but its LED doesn't follow** | `keypad_leds` shows `none`: set *Keypad LED buttons* to the keypad's address and button, e.g. `2.8:3`. |
| **IR module imports only "switch 1"** | The module didn't answer the IR reads during the scan. Re-scan with a longer duration, or add the other switch numbers by hand as buttons. Please open an issue with a [debug log](#-debug-logging) of the scan. |
| **Keypad brightness doesn't stick** | Press **Read from keypad** to see what the panel holds. If it went back, open an issue with the keypad's model and type code. |
| **Wireless panel shows extra relay channels** | A 1-relay `0x13C2` that didn't report its relay count imports 3; delete the unused two. |
| **Humidity unavailable on a touch panel** | Check the hardware variant is **panel**, then open an issue with the `last_telegram` / `raw_payload` attributes. |
| **Devices flicker unavailable** | Look for reconnect messages in the log. Persistent drops usually mean duplicate IPs or a flaky switch port on the gateway. |
| **Phantom devices from a neighbour's system** | Shouldn't happen; check diagnostics shows your gateway's IP in the source-IP filter. |
| **Entities respond but sensor broadcasts never arrive** | The port-6000 fallback is in effect. Free UDP 6000 on the host, or set a per-device scan interval. |

## ❓ FAQ

<details>
<summary><b>Does scanning the bus change anything on my HDL system?</b></summary>

No. The bus scan only sends read requests and never writes settings. Importing never deletes or overwrites devices you already have, so you can re-scan as often as you like. The only things that write to your hardware are the ones you press on purpose: saving colours or brightness in the AR HDL Manager, and the commands your entities send.
</details>

<details>
<summary><b>What happens when Home Assistant is off?</b></summary>

Your HDL system keeps working exactly as programmed: keypads, logic and scenes don't depend on Home Assistant. Two things pause until it's back: keypad LED sync (LEDs go back to plain HDL behaviour) and spare keypad buttons pointed at `250.250`. Colours and brightness set in the AR HDL Manager are stored in the keypad, so they stay.
</details>

<details>
<summary><b>Do I need HDL Studio or the HDL setup tool?</b></summary>

Not to use this integration: the scan finds and names everything itself, and the AR HDL Manager covers keypad colours and brightness. You still need whoever programs your HDL system for things like keypad button targets, logic and IR learning.
</details>

<details>
<summary><b>Will updating change my existing devices?</b></summary>

No. Names, entities and settings stay as they are. New identification only applies to new scans and imports. See [Upgrading](#%EF%B8%8F-upgrading).
</details>

<details>
<summary><b>I have several HDL gateways. Which one should I pick?</b></summary>

The gateway list shows how many bus devices each one heard during detection; the busy one is usually yours. Telegrams from the others are ignored by the source-IP filter.
</details>

<details>
<summary><b>Why does my IR button have no state?</b></summary>

An IR module fires a code and has no idea whether the TV actually turned on. A button is honest about that: press it and the code fires once, and the button records when it was last pressed. If you prefer the old on/off switch, change **Show as** to *Switch* under *Edit a device*.
</details>

## ⬆️ Upgrading

Updating never changes devices you've already set up: names, entities and settings stay as they are. New identification only applies to new scans and imports.

When a new version is out, Home Assistant may show **"AR HDL BUSPRO x.y.z is available"** under **Settings**. Nothing has changed on your system; it's a reminder to update through HACS and disappears once you have.

1. Update through HACS and restart Home Assistant.
2. Run **Configure → Scan bus for devices** and submit. Missing channels, keypad LED links and IR buttons are added; nothing is duplicated.
3. Entities created under a wrong type on an older version aren't removed automatically. Delete them under *Remove devices*, then re-import with a scan if they should exist.

**Coming from the legacy `buspro` integration?** Legacy entries (`host` / `port`) are migrated automatically on first load. Your entities keep working; then run **Scan bus for devices** to pull in everything the old integration couldn't do.

---

## ⭐ Support the project

⭐ Star the repo · 🐛 [Report a bug or unrecognised device](https://github.com/marsh4200/ar_hdl_buspro/issues) · 💡 Suggest a feature

Type-code contributions are especially welcome: every one makes the next site's scan smarter.

## 🔐 Licensing

AR HDL BUSPRO is proprietary, licensed software (see [LICENSE](LICENSE)). It is not free or open source, and may not be redistributed or modified. Third-party components it includes keep their own terms; see [NOTICE](NOTICE).

Each Home Assistant install generates its own **Server ID** the first time the integration is set up. It's shown on the Licence step during setup, and any time under **Settings → Devices & Services → AR HDL BUSPRO → Configure → Licence**.

**Getting a licence**

1. Open the **Licence** step (shown during setup, or later under **Configure → Licence**). Leave the licence server address as it is and press **Submit**.
2. Enter your **name** and **email** and press **Request licence**. Nothing is sent until both are filled in.
3. Your request is sent for approval. Once it's approved, the integration activates by itself, or you can open **Licence** and press **Submit** again to check straight away.

**Alternatively**, request a licence at [activatelicense.arsmarthome.co.za](https://activatelicense.arsmarthome.co.za) with your Server ID. You'll be sent a licence key to paste into the **Licence key** box on the same screen.

**UNUSED LICENSES ARE BANNED PERMANENTLY**
