# Ground Control UI — Planning Docs

This folder holds the plan for the new ground control UI for the ESP-FLY blimp. It will replace the pygame windows in `base_station.py`, `base_station_GUI.py` and `blimp_dashboard.py`.

| File | What it covers |
| --- | --- |
| [VISUAL_DESIGN.md](VISUAL_DESIGN.md) | The look we are aiming for, a ready-to-paste image-generator prompt, and layouts for desktop, tablet and phone |
| [FUNCTIONALITY.md](FUNCTIONALITY.md) | What each of the seven windows does, safety behaviour, alerts, controls, and where every on-screen value comes from in the code |
| [TECH_STACK.md](TECH_STACK.md) | The chosen tech stack (Option B: Python backend + web frontend), with every language, library and tool explained |

Live, editable version of the design spec: [Blimp Ground Control UI — Design & Functional Spec](https://claude.ai/artifact/K9JrXK6qKEWjP8prEwpKEU)

## Scope

The new UI uses the same data as today's tools, split across seven focused windows and styled like the reference image. Every value it shows already exists in the telemetry packet, the control loop or `flight.log`. Nothing needs new firmware or sensors.

**What the system actually knows (and the UI may show):**

- Telemetry from the blimp at about 20 Hz: target blob `cx, cy, w, h`, blob pixel count, accelerations `ax, ay, az`, yaw rate `tz`, motor outputs M1 to M4, yaw error in degrees, battery voltage, and flight state (MANUAL, TRACKING, TURNING, SEARCHING).
- Values computed on the PC: commanded motors, control mode (MANUAL or AUTONOMOUS), input source (keyboard or Xbox), active keys, frame delta, average latency, packet rate, frames received, serial queue bytes.
- Firmware constants the UI may display as reference marks: camera frame 320 x 240, horizontal FOV 57.4°, vertical FOV 44.6°, turn trigger area 29,500 px (w x h) held for 5 frames, low battery 3.3 V, link timeout 1,000 ms, motor range 0 to 255, controller cap 200.
- Live camera JPEG frames, **only** while the blimp runs `calibrate.ino` over USB.

**Deliberately left out of the reference image**, because the code cannot measure or compute them: live video during flight, GPS map or flight path, compass or absolute heading, altitude, speed, distance, battery percentage, remaining flight time, waypoint progress, resolution, ISO, shutter, lens, AWB and photo capture. Where the reference has one of these, the spec puts a real value in its place.
