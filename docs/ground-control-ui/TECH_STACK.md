# Tech Stack — Option B: Python Backend + Web Frontend

We are building the ground control UI as **two programs that talk to each other**:

1. A **backend** written in Python. It runs on the laptop that the base-station ESP32 is plugged into. It talks to the blimp through the USB cable, the same way `base_station.py` does today.
2. A **frontend** written in TypeScript. It is the screen you see and click on, and it runs inside a web browser (Chrome, Firefox, Safari, Edge).

Everything in this stack is free and open source.

> **Why split it in two?** The serial protocol, the motor maths and the 20 Hz control loop already work in Python, so we keep them in Python and only replace the *drawing* part. Web technology is the easiest way to get a polished, responsive look like the reference image.

---

## 1. The big picture

```
 ┌──────────────────────────┐
 │  Browser (frontend)      │   React + TypeScript
 │  - draws the 7 windows   │
 │  - reads keyboard + Xbox │
 └────────────┬─────────────┘
              │  WebSocket  (JSON messages, both directions, ~20 per second)
              │  on http://localhost:8000
 ┌────────────┴─────────────┐
 │  Python backend          │   FastAPI + Uvicorn + pyserial
 │  - 20 Hz control loop    │
 │  - telemetry reader      │
 │  - writes flight.log     │
 └────────────┬─────────────┘
              │  USB serial, 115,200 baud (binary packets — unchanged)
 ┌────────────┴─────────────┐
 │  Base station ESP32      │   existing firmware, unchanged
 └────────────┬─────────────┘
              │  ESP-NOW radio, 2.4 GHz — unchanged
 ┌────────────┴─────────────┐
 │  Blimp ESP32             │   existing firmware, unchanged
 └──────────────────────────┘
```

**Key point:** the firmware and the radio link do not change at all. Only the PC side is rebuilt.

### Words you'll see a lot

| Word | What it means |
| --- | --- |
| **Backend** | The part of an app that runs "behind the scenes": no visible screen. Here, it is the Python program that talks to the hardware. |
| **Frontend** | The part of an app you see and interact with. Here, it is the web page. |
| **Server** | A program that waits for other programs to connect to it and answers them. Our backend is a small server that only runs on your own laptop. |
| **localhost** | A special address meaning "this same computer". `http://localhost:8000` means "the server on my laptop, door number 8000". |
| **Port (network)** | A numbered "door" on a computer that a server listens on. Not the same thing as a *serial port* (the USB connection). |
| **Serial port** | The USB connection to the base station, for example `/dev/cu.usbmodem1401` on macOS or `COM5` on Windows. |
| **WebSocket** | A connection between browser and server that stays open, so both sides can send messages any time. A normal web request is like sending a letter and waiting for a reply. A WebSocket is like a phone call that stays connected. We need that for live data at 20 Hz. |
| **JSON** | A simple text format for data, for example `{"battery": 3.92, "state": "TRACKING"}`. Both Python and TypeScript read and write it easily. |
| **Library / package** | Code someone else wrote that we install and reuse, so we don't build everything from scratch. |
| **Framework** | A larger library that gives your app its overall structure. You fill in the parts it asks for. |

---

## 2. Languages

| Language | Where it's used | Why |
| --- | --- | --- |
| **Python 3.12** | Backend | The club already uses it (`base_station.py`, `venv` is 3.12), and we reuse that code. |
| **TypeScript** | Frontend logic | JavaScript with **types**: you declare what kind of data each variable holds (number, text, list…), and the editor catches mistakes before you run the code. Very helpful when a telemetry packet has 15+ fields. |
| **HTML** | Frontend structure | The building blocks of a web page (buttons, headings, boxes). In React we write it inside TypeScript files as **JSX/TSX**. |
| **CSS** (through Tailwind) | Frontend look | Colours, spacing, rounded corners, layout for different screen sizes. |
| **C++ (Arduino)** | Firmware | Unchanged. Listed only so you know where it fits. |

---

## 3. Backend (Python) — libraries

| Library | What it is | What we use it for |
| --- | --- | --- |
| **FastAPI** | A web framework: it makes it easy to write a server in Python. | Serves the web page and hosts the WebSocket that streams telemetry and receives commands. Also gives simple URLs like `/api/ports` (list serial ports) and `/api/logs` (list flight logs). |
| **Uvicorn** | The program that actually *runs* a FastAPI app and listens on a network port. FastAPI defines what to do; Uvicorn does the listening. | `uvicorn ground_station.main:app --port 8000` starts the backend. |
| **pyserial** | Already in the project. Reads and writes the USB serial port. | Same use as today: send `ControlPacket`, receive `TelemetryPacket`. Its `serial.tools.list_ports` lists ports for the Settings window. |
| **Pydantic** | Comes with FastAPI. Lets you describe the *shape* of your data as a Python class, and it checks that incoming data matches. | Defines `Telemetry`, `Command`, `InputState`, etc. If the browser sends something malformed, Pydantic rejects it instead of crashing the control loop. |
| **asyncio** | Built into Python. Lets one program do several things "at the same time" by switching between tasks while each one waits. | Runs the 20 Hz control loop, the WebSocket and the broadcaster together. |
| **threading** | Built into Python. Real background threads. | The serial reader stays on its own thread, as in `base_station.py`, so a burst of serial data never blocks control. |
| **struct** | Built into Python. Converts raw bytes into numbers and back. | Unpacks the 45-byte telemetry payload and packs the 9-byte control packet. Already used today. |
| **OpenCV (`opencv-python`) + NumPy** | Image-processing library + fast number arrays. Already used by `calibrate.py`. | Calibrate window: decode the camera JPEG, convert to LAB colour space, build the mask, re-encode as JPEG for the browser. |

### Reusing today's code

`base_station.py` imports `pygame` at the top, and its keyboard map uses pygame key codes. The new backend should not need pygame. So the **first refactoring step** is:

1. Move the pygame-free parts into a new module, `ground_station/protocol.py`: packet constants, `pack_control()`, the telemetry parsing in `telemetry_reader_loop()`, and the motor mixing (`compute_motors()`, `compute_motors_from_controller()`).
2. Change `compute_motors()` to take the held keys as an argument, instead of reading the global `active_keys`.
3. Make `base_station.py` import from that module too, so the old tool keeps working while the new one is built. There is still only **one** copy of the protocol.
4. Do the same for the `flight.log` parser in `blimp_dashboard.py` (`parse_log`, the regexes), so Replay can reuse it.

### Who decides the motor values?

The **backend**. The browser only sends *what the pilot is doing*: which keys are held, stick positions, mode toggle, E-STOP. The backend turns that into motor values with the existing maths and sends them at 20 Hz. This keeps safety logic in one place, and a slow browser can never stall the control loop.

**Safety rule (the "watchdog"):** if the backend hears nothing from the browser for 500 ms (tab closed, laptop asleep, Wi-Fi blip), it switches to MANUAL and sends zero motors. This works just like the blimp's own 1-second failsafe.

---

## 4. Frontend (TypeScript) — libraries

| Library | What it is | What we use it for |
| --- | --- | --- |
| **Node.js (LTS) + npm** | Node runs JavaScript outside a browser; npm is its package installer. Only needed on the developer's machine to *build* the frontend. | `npm install` to get libraries, `npm run dev` to work on the UI. |
| **Vite** | A build tool: during development it serves your page and reloads instantly when you save; for release it bundles everything into a few small files. | Dev server and production build. |
| **React** | A library for building user interfaces out of **components**: small reusable pieces like `<BatteryCard />` or `<MotorGauge />`. When data changes, React redraws only what changed. | Every card, window and button. |
| **React Router** | Switches between "pages" in a single web app without reloading. | The 7 windows: `/fly`, `/vision`, `/telemetry`, `/calibrate`, `/replay`, `/preflight`, `/settings`. |
| **Tailwind CSS** | A styling approach where you put small ready-made class names right on elements, for example `rounded-2xl bg-neutral-900 p-4`. No separate CSS files to keep in sync. | The dark card look, spacing, and the responsive layouts (`md:` and `lg:` prefixes for tablet and desktop). |
| **shadcn/ui** (built on **Radix UI**) | Copy-in, accessible UI components (buttons, toggles, sliders, dialogs, tooltips, toasts) that you own and can restyle. | Mode toggle, Calibrate sliders, confirm dialogs, alert toasts. |
| **Zustand** | A tiny **state store**: one shared place to keep "the latest telemetry", "current mode", "alerts", that any component can read. | Avoids passing data through many layers of components. |
| **uPlot** | A very small, very fast chart library for time-series (values over time). | Telemetry charts and sparklines. It easily keeps up with 20 updates per second. |
| **SVG** (built into browsers) | Vector drawing with shapes (circles, lines, rectangles) that stay sharp at any size. | Custom pieces: the vision frame and bounding box, the yaw dial, the motor ring gauges, the battery bar. |
| **Lucide** (`lucide-react`) | A free set of clean outline icons. | Nav rail and button icons, matching the thin-line look of the reference. |
| **Inter** (via `@fontsource/inter`) | A free font designed for screens. Installed locally, so it works without internet at the competition. | All text. Use its *tabular numbers* so live values don't wiggle. |
| **Gamepad API** (built into browsers) | Lets a web page read a connected game controller. | Xbox controller: sticks, A (mode) and B (E-STOP). No library needed. |
| **Keyboard events** (built into browsers) | `keydown` / `keyup` events. | W, A, D, Q, E, M, Space, Esc. Works in every window, so no more "click the pygame window first". |

---

## 5. How the two halves talk (the message format)

All messages are JSON over one WebSocket at `ws://localhost:8000/ws`. Each has a `type` so the receiver knows what it is.

**Backend → browser**

| `type` | When | Contains |
| --- | --- | --- |
| `telemetry` | Every telemetry frame (~20 Hz) | `cx, cy, w, h, pixels, ax, ay, az, tz, motors_actual[4], yaw_err, batt, state` plus `motors_cmd[4], mode, fps, delta_ms, avg_ms, frames, queue_bytes` |
| `link` | On change | `connected`, `port`, time since last frame |
| `alert` | When triggered | `level`, `message`, timestamp |
| `calib_frame` | Calibrate window only | camera JPEG + mask JPEG (base64 text) |

**Browser → backend**

| `type` | When | Contains |
| --- | --- | --- |
| `input` | On every change, plus a "heartbeat" every 100 ms | held keys, stick values, input source |
| `mode` | Mode toggle | `MANUAL` or `AUTONOMOUS` |
| `estop` | E-STOP pressed / released | `active: true/false` |
| `calib_thresholds` | Slider moved | `l_min, l_max, a_min, a_max, b_min, b_max` |

**Example telemetry message:**

```json
{"type": "telemetry", "cx": 196, "cy": 118, "w": 92, "h": 88, "pixels": 6140,
 "ax": 0.1, "ay": -0.2, "az": -9.8, "tz": 0.12,
 "motors_actual": [140, 20, 0, 152], "motors_cmd": [140, 20, 0, 150],
 "yaw_err": 6.3, "batt": 3.92, "state": "TRACKING", "mode": "AUTONOMOUS",
 "fps": 20.4, "delta_ms": 49.1, "avg_ms": 48.8, "frames": 5121, "queue_bytes": 0}
```

The Python side defines these with Pydantic; the TypeScript side defines the same shapes as `type`s. Keep both in one place each (`ground_station/models.py` and `frontend/src/types.ts`) so they're easy to compare when one changes.

---

## 6. Tools for the team

| Tool | What it does |
| --- | --- |
| **VS Code** | Code editor. Install the Python, ESLint, Prettier and Tailwind CSS extensions. |
| **Git + GitHub** | Version control (saves the history of every change) and a shared home for the code. Work on a branch, open a pull request, review, merge. |
| **venv** (already in the repo) | A private, per-project Python installation, so library versions don't clash with other projects. Add the new backend libraries to a `requirements.txt`. |
| **Ruff** | Python *linter* (spots likely bugs and style issues) and formatter (fixes spacing automatically). |
| **ESLint + Prettier** | The same idea for TypeScript: ESLint spots problems, Prettier formats. |
| **pytest** | Python testing. Test the packet packing/unpacking and motor maths with known byte strings, so a protocol change can't break silently. |
| **Vitest** | TypeScript testing. Test small logic like alert rules and battery colours. |
| **Chrome DevTools** | Built into the browser (right-click → Inspect). See WebSocket messages live in the **Network** tab, and test phone/tablet layouts with the device toolbar. |

---

## 7. Proposed folder layout

```
ESP-FLY-BLIMP-WITH-CAM/
├── ground_station/            # NEW — Python backend
│   ├── main.py                # FastAPI app: WebSocket, API routes, serves the built frontend
│   ├── protocol.py            # packet constants, pack/unpack, motor mixing (moved from base_station.py)
│   ├── serial_link.py         # opens the port, reader thread, reconnect logic
│   ├── control_loop.py        # 20 Hz loop, watchdog, E-STOP latch, flight.log writing
│   ├── calibrate.py           # JPEG + LAB mask for the Calibrate window
│   ├── replay.py              # flight.log parsing (moved from blimp_dashboard.py)
│   ├── models.py              # Pydantic message shapes
│   └── tests/                 # pytest tests
├── frontend/                  # NEW — web UI
│   ├── package.json
│   ├── vite.config.ts
│   └── src/
│       ├── main.tsx           # entry point
│       ├── types.ts           # message shapes (mirror of models.py)
│       ├── store.ts           # Zustand store
│       ├── socket.ts          # WebSocket connect / reconnect
│       ├── input/             # keyboard + gamepad handling
│       ├── components/        # BatteryCard, MotorGauge, VisionFrame, YawDial, StatusBar, EStopButton…
│       └── windows/           # Fly, Vision, Telemetry, Calibrate, Replay, Preflight, Settings
├── base_station.py            # kept working during the transition, then retired
└── docs/ground-control-ui/    # these planning docs
```

---

## 8. How it runs

**While developing (two terminals):**

```bash
uvicorn ground_station.main:app --reload --port 8000
```

```bash
cd frontend && npm run dev
```

Vite opens the UI at `http://localhost:5173` and forwards the WebSocket to the backend on port 8000. `--reload` restarts Python whenever you save a file.

**At a flight session (one command, no internet needed):** run `npm run build` once, which produces plain HTML/CSS/JS files in `frontend/dist`. FastAPI serves those files itself, so the pilot only runs:

```bash
python -m ground_station --serial /dev/cu.usbmodem1401
```

and opens `http://localhost:8000`. (`--serial` is the USB serial port; the network port stays 8000.)

**Other screens (optional):** teammates on the same Wi-Fi can open `http://<laptop-ip>:8000` on a phone or tablet to *watch* live. Only one connection, the pilot's, may send control input; the others are view-only. This "pilot lock" prevents two people steering at once.

---

## 9. Suggested build order

Each step ends with something you can run and see.

1. **Refactor:** pull the protocol into `ground_station/protocol.py` and add pytest tests for it. `base_station.py` still works.
2. **Backend skeleton:** FastAPI + serial reader + WebSocket that broadcasts telemetry. Check messages in Chrome DevTools.
3. **Frontend skeleton:** Vite + React + Tailwind, a status bar showing live battery, state and link.
4. **Control:** keyboard + Gamepad input → backend control loop, plus E-STOP and the watchdog. Test with **propellers removed**.
5. **Fly window:** vision frame, motor gauges, yaw dial, battery card.
6. **Telemetry and Replay windows:** uPlot charts, `flight.log` playback.
7. **Pre-flight, Calibrate, Settings windows.**
8. **Polish:** phone/tablet layouts, alerts, empty states, pilot lock.

---

## 10. Why not the other options?

| Option | Why we didn't pick it |
| --- | --- |
| A. Browser only (Web Serial) | We would have to rewrite the protocol and motor maths in TypeScript, so two copies would need to stay in sync. Web Serial also only works in Chrome and Edge. |
| C. Python desktop (PySide6 / Dear PyGui) | Simpler, but much harder to match the polished, responsive look, and no viewing from phones or tablets. |
| D. Electron / Tauri | Wraps a web app as a desktop app. Extra complexity we don't need; a browser tab works fine. |

---

## 11. Free learning resources

- FastAPI tutorial: https://fastapi.tiangolo.com/tutorial/ (also covers WebSockets)
- React "Learn" guide: https://react.dev/learn
- TypeScript handbook: https://www.typescriptlang.org/docs/handbook/intro.html
- Tailwind CSS docs: https://tailwindcss.com/docs
- MDN Web Docs (WebSocket, Gamepad API, SVG): https://developer.mozilla.org/
- pyserial docs: https://pyserial.readthedocs.io/
