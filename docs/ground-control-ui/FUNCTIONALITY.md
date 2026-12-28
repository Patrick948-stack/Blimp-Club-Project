# Functionality — What Each Window Does

The app has seven windows, reached from the nav rail (or the phone tab bar). **Fly** is the only window you need during a flight. The others are for diagnosis, setup and review, so each stays uncluttered. The status bar and E-STOP sit above every window.

| # | Window | Used when | Purpose |
| --- | --- | --- | --- |
| 1 | Fly | In flight | Everything needed to pilot and supervise, at a glance |
| 2 | Vision | Tuning autonomy | Large, detailed view of what the tracker sees |
| 3 | Telemetry | Diagnosing | Time-series charts of every telemetry value |
| 4 | Calibrate | Before a session | Tune the LAB colour mask with the live camera |
| 5 | Replay | After a flight | Play back `flight.log` with the same panels |
| 6 | Pre-flight | Before takeoff | README checklist, with automatic checks where data exists |
| 7 | Settings | Setup | Serial port, controller, logging, reference constants |

## Status bar (on every window)

- **Link chip:** packet rate (Hz) and average latency (ms). Green when frames arrive, amber when the time since the last frame passes 500 ms, red "LINK LOST" past 1,000 ms (the blimp's own failsafe timeout, when motors cut).
- **Mode toggle:** MANUAL / AUTONOMOUS, same as the `M` key or Xbox `A`. Switching to AUTONOMOUS asks for a one-tap confirm the first time per session.
- **State chip:** MANUAL, TRACKING, TURNING or SEARCHING, straight from telemetry, each with its own colour.
- **Battery chip:** voltage to two decimals; amber under 3.5 V, red and blinking at or under 3.3 V.
- **Session timer:** time since telemetry first arrived this session. **Log indicator:** red dot while `flight.log` is being written.
- **E-STOP:** see [Safety](#safety).

## 1. Fly (home)

The pilot can fly, switch modes and spot problems without changing windows.

- **Vision card (hero):** a 4:3 frame at the camera's 320 x 240 scale with a centre crosshair and the target's bounding box drawn from `cx, cy, w, h`. It also shows a dashed line from the crosshair to the target centre, a "TARGET LOCKED" / "NO TARGET" badge, and the yaw error. A thin bar shows box area (w x h) against the 29,500 px turn threshold, so the pilot can see a waypoint turn coming.
- **Blimp card:** blimp illustration, name, current state described in plain words (for example "Turning to next waypoint").
- **Battery card:** large voltage, a 3.0 to 4.2 V bar with a dashed 3.3 V marker, and a 60 s sparkline.
- **Yaw card:** semicircle dial (left / right) with the yaw error needle, plus yaw rate `tz` in rad/s. The label changes with state: "Target offset" in TRACKING (camera-based) and "Turn remaining" in TURNING (IMU-based), because the firmware sends a different yaw error in each.
- **Motors card:** four ring gauges in the real diamond layout (M1 front-left, M4 front-right, M2 rear-left, M3 rear-right), each showing the blimp-reported value (0 to 255) and a faint ring for the commanded value. A mismatch over 1 s while in MANUAL is flagged amber, which suggests packet loss or a motor fault.
- **Link card:** sparklines for packet rate and frame delta.
- **Controls card:** on-screen keys W, A, D, Q, E, M that light up when pressed and can also be clicked or tapped and held. It shows the active input chip (Keyboard or Xbox) and, with an Xbox controller, two small stick dots showing live stick positions. In AUTONOMOUS mode the card dims with the note "Blimp is flying itself; press M to take over".

## 2. Vision

A large version of the vision card for tuning and debugging the tracker.

- The frame at full size, with a 10 % grid and the turn-threshold box size drawn as a ghost rectangle for comparison.
- A **target trail** of the last 3 s of target centres, to show tracking jitter.
- Readouts: `cx, cy, w, h`, box area, masked pixel count, yaw offset, and pitch offset worked out from `cy` with the firmware's formula and the 44.6° vertical FOV (shown as "derived").
- Charts over the last 30 s: yaw error, box area with the 29,500 line, pixel count.
- A **lock-quality** indicator: share of the last 100 frames with a target present.
- A reminder that the image is a reconstruction from coordinates; real camera frames are only in Calibrate.

## 3. Telemetry

Raw, detailed time-series charts for anyone diagnosing behaviour.

- Stacked, time-synced charts: motors M1 to M4 (actual and commanded), `ax, ay, az`, `tz`, yaw error, battery voltage, packet rate and frame delta, and a state band coloured by flight state.
- Time window of 10 s, 30 s, 60 s or 5 min; pause / resume; hover to read exact values at a moment across every chart.
- A live numeric table of the latest packet, with frames received and serial queue bytes.
- Export the current session as CSV.

## 4. Calibrate

Replaces `calibrate.py`. It only works when the blimp runs `calibrate.ino` and is plugged in by USB; the window says so and shows how to connect.

- Side by side: live camera JPEG and the masked image (white = pixels inside the threshold), or one view with the mask overlaid at adjustable opacity.
- Six sliders with number boxes: L min / max (0 to 100), A min / max and B min / max (-128 to 127). The default values are 20–60, 10–50, 1–30.
- Save named presets (for example "Lab lights", "Bogotá arena").
- **Copy C++ struct** button producing the line for `THRESHOLD_BLIMP` in `src/Vision.h`, followed by a reminder to re-flash `blimp.ino`, because thresholds are compiled into the firmware.

## 5. Replay

Replaces `blimp_dashboard.py` replay mode.

- Open any `flight.log` (or drag it in). The Fly and Telemetry panels show the logged data read-only.
- Play / pause, step one frame, playback speed 0.25x to 8x, restart, and a scrubber timeline.
- Markers on the timeline for mode changes, state changes, battery at or under 3.3 V, and link gaps (frame delta over 500 ms), each clickable to jump there.
- Summary card: duration, time in each state, lowest voltage, longest link gap, number of waypoint turns (count of entries into TURNING).

## 6. Pre-flight

The README checklist as an interactive list. Items with data behind them check themselves.

| Check | How it is verified |
| --- | --- |
| Wireless link confirmed | Automatic: telemetry arriving above 10 Hz |
| Battery 3.7 to 4.2 V | Automatic: live voltage |
| Failsafe works | Guided test: with propellers off, the UI pauses control packets for 1.5 s and checks that reported motors drop to 0 |
| Motors respond | Guided test: pulse each motor at low power, confirm reported value follows |
| Propellers intact, connections secure | Manual tick |
| Flight area clear (10 m radius) | Manual tick |
| Firmware current, colour threshold calibrated | Manual tick (with a link to Calibrate) |

The checklist resets each session and shows "Ready to fly" when everything is ticked. Switching to AUTONOMOUS with items open shows a warning, but it does not block the switch.

## 7. Settings

- **Connection:** list of serial ports with auto-detect, baud fixed at 115,200, connect / disconnect, auto-reconnect.
- **Controller:** detected controller name, live axis and button test (replaces `--calibrate`), axis mapping, dead-zone (default 0.15) and power cap (default 200).
- **Keyboard:** the key map shown as a reference card.
- **Logging:** log file location; option to keep previous logs with a timestamp instead of overwriting `flight.log` each run.
- **Reference constants:** read-only list of firmware values (FOV, turn area, timeout, low-battery level, motor limits) with the file each comes from.
- **Appearance:** dark (default) or light theme, compact or comfortable density.

---

# Global Behaviours

Safety comes first: the operator must always be able to stop the blimp in one action and know immediately when something is wrong.

## Safety

- **E-STOP** (button, `Space` or `Esc`, Xbox `B`): switches to MANUAL and sends all motors at 0 every control tick. It latches: the screen gets a red border and "STOPPED" banner until the pilot clicks Release, so a stuck key cannot restart the motors.
- **Closing the app or losing focus** sends zero thrust before disconnecting, as `base_station.py` does today.
- **Start safe:** every session starts in MANUAL with zero commands, and no window can start in AUTONOMOUS.
- **Link lost:** past 1,000 ms without telemetry, a full-width red banner says "LINK LOST — blimp failsafe has cut motors" and the last known values go grey.

## Alerts

Alerts appear as a toast and are kept in an alert list under the bell icon, with timestamps.

| Alert | Trigger | Level |
| --- | --- | --- |
| Low battery | Voltage at or under 3.3 V | Critical |
| Battery warning | Voltage under 3.5 V | Warning |
| Link degraded | Frame delta over 500 ms | Warning |
| Link lost | No telemetry for 1,000 ms | Critical |
| Target lost | Target present, then absent for over 2 s in autonomous mode | Info |
| Motor mismatch | Commanded and reported differ by over 30 for 1 s in MANUAL | Warning |
| Controller disconnected | Xbox controller removed mid-session | Warning |

## Input

| Input | Keyboard | Xbox controller |
| --- | --- | --- |
| Forward (M1 + M4) | W | Left stick up |
| Turn left (M4) / right (M1) | A / D | Left stick left / right |
| Vertical (M3 / M2) | Q / E | Right stick Y axis |
| Toggle mode | M | A |
| E-STOP | Space or Esc | B |

Keyboard steps are +50 per key with M2 idling at 20, matching `compute_motors()`. The controller is proportional, capped at 200, with a 0.15 dead-zone. Space and Xbox B for E-STOP are new bindings; today Esc already means safe shutdown and quit. Keyboard input works in every window, not only when a small pygame window has focus.

## Responsiveness and polish

- Values update at the telemetry rate (about 20 Hz); charts redraw at screen refresh without blocking control.
- Units always shown (V, ms, Hz, °, rad/s, px); numbers use tabular figures so they do not jitter.
- Colour is never the only signal: every status also has a word or icon, for colour-blind users.
- Empty states are designed, for example "Waiting for telemetry — check the base station is plugged in".

---

# Data Source Reference

Every value the UI shows maps to an existing source. Anything not in this table should not appear on screen.

| UI value | Source | Where in the code |
| --- | --- | --- |
| Target cx, cy, w, h, pixel count | Telemetry | `Vision.h`, telemetry packet |
| Box area vs turn threshold | w x h vs `TURNING_AREA` = 29,500 | `StateMachine.h` |
| Yaw error (°) | Telemetry; camera offset in TRACKING, waypoint turn remaining in TURNING | `blimp.ino` |
| Pitch offset (°, derived) | (cy − 120) x 44.6 / 320, same formula as firmware | `blimp.ino` |
| ax, ay, az, yaw rate tz | Telemetry (MPU6050) | `IMU.h` |
| Motors actual | Telemetry | `blimp.ino` |
| Motors commanded, control mode | PC control loop | `base_station.py` |
| Battery voltage, 3.3 V threshold | Telemetry; `LOW_BATTERY_THRESHOLD_V` | `BatteryMonitor.h`, `base_station.py` |
| Flight state | Telemetry (0 to 3) | `StateMachine.h` |
| Packet rate, frame delta, average latency, queue bytes, frames received | PC telemetry reader thread | `base_station.py` |
| Link-lost threshold 1,000 ms | `CONTROL_TIMEOUT_MS` | `blimp.ino` |
| Live camera image, LAB mask | `calibrate.ino` JPEG stream | `examples/calibrate/` |
| Replay data | `flight.log` lines | `blimp_dashboard.py` parser |
| Session timer, alerts, checklist state, time-in-state | Computed in the UI from the values above | New UI code |
