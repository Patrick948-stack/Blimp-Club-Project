# ESP-FLY Blimp with Camera

A wireless, vision-guided autonomous blimp built on two ESP32 microcontroller boards linked over **ESP-NOW** and bridged to a PC over **USB serial**. This project demonstrates a complete robotics system combining embedded firmware, real-time sensor fusion, wireless communication, and ground-station software.

**Status:** Active development | **License:** TBD | **Author:** Swarm Robotics Club

---

## Overview

### Purpose

This repository contains the hardware, firmware, autonomy stack, and documentation for Lehigh's autonomous robotic blimp competing in the **International Airship Racing (IAR)** category of the **Latin American Robotics Competition (LARC) 2026** (November 4–6, Bogotá, Colombia).

The IAR category challenges teams to build and operate autonomous lighter-than-air (LTA) robotic systems in constrained indoor environments, emphasizing reliable autonomy under severe practical constraints: limited payload, limited sensing and actuation, difficult vehicle dynamics, and the need for repeatable performance during live competition.

### Key Features

- **Dual-ESP32 architecture** — Flight control board (ESP-FLY) + wireless relay board (ESP32-S3)
- **Real-time vision tracking** — Camera-based blob detection in LAB color space with adaptive ROI locking
- **Autonomous state machine** — Tracking → waypoint turns → search logic with proportional and gyro-damped control
- **IMU sensor fusion** — MPU6050 accelerometer and gyroscope for stabilization and heading control
- **Binary wireless protocol** — Deterministic fixed-size ESP-NOW packets for sub-millisecond latency
- **Failsafe timeout** — Automatic motor shutdown (1 second) if wireless link is lost
- **Real-time telemetry** — Live ground control with motor outputs, sensor data, battery voltage, and flight state

### What This Solves

A robotic blimp differs fundamentally from ground robots and multirotor drones. It is buoyant, slow-moving, easily affected by air currents, and limited by extreme mass constraints. Every component—frame, motors, batteries, sensors—must be justified by its effect on lift, stability, power consumption, and mission reliability. This project provides:

- An integrated end-to-end system (hardware, firmware, autonomy, ground control)
- Proven wireless protocol for low-latency control
- Vision-based autonomous behavior suitable for competition
- Extensible architecture for sensor and algorithmic improvements
- Complete documentation for reproduction and iteration

---

## Competition Context

### LARC 2026 International Airship Racing

**Event Details**
- **Dates:** November 4–6, 2026
- **Location:** Universidad Militar Nueva Granada, Bogotá, Colombia
- **Organizers:** [mecatronica.umng.edu.co](https://mecatronica.umng.edu.co/index.html/)

**Key Registration Deadlines**

| Milestone | Date |
|-----------|------|
| Team pre-registration | September 14, 2026 |
| Early registration | September 28, 2026 |
| Regular registration | October 5, 2026 |
| Team Description Paper | October 12, 2026 |
| Competition begins | November 4, 2026 |

**Official Documentation**

- [Full IAR Rulebook & Competition Guide](docs/images/IAR_LARC2026.pdf) — Official rules, arena specifications, task descriptions
- [LARC/LARS Official Website](https://mecatronica.umng.edu.co/index.html/) — Registration and event updates

### Historical Context

The Lehigh blimp team previously participated in **Defend the Republic (DTR)**, an autonomous-blimp competition. DTR experience informs this project's work in ball capture, visual perception, fleet coordination, and autonomous aerial gameplay. However, the **active target for this repository is LARC International Airship Racing**—implementation decisions should validate against current IAR rules, not DTR requirements.

---

## System Architecture

### Three-Layer Communication Model

The system consists of three cooperating layers:

```
Layer 1: Operator (PC)
  ├─ Keyboard or Xbox controller input
  ├─ Motor computation (20 Hz control loop)
  └─ Live telemetry display & flight logging
              │
              │ USB Serial (115,200 baud)
              │ [0x00 0xBB 0x66 0xFF] + ControlPacket
              ↓
Layer 2: Base Station ESP32
  ├─ Receives commands from PC via USB serial
  ├─ Relays to Blimp via ESP-NOW (2.4 GHz)
  ├─ Receives telemetry from Blimp via ESP-NOW
  └─ Streams to PC via USB serial
              │
              │ ESP-NOW (2.4 GHz)
              │ 100–200 m typical range
              ↓
Layer 3: Blimp ESP32 (In Flight)
  ├─ Sensors: Camera, IMU, battery ADC
  ├─ Decision Logic: Manual or Autonomous mode
  ├─ Motor Control: 4× PWM outputs (M1–M4)
  └─ Telemetry: Vision, IMU, motor outputs, state
```

### Wireless & Serial Protocols

**ESP-NOW (Blimp ↔ Base Station)**
- Frequency: 2.4 GHz ISM band
- Range: ~100–200 meters line-of-sight
- Latency: Sub-millisecond over short distances
- Topology: Point-to-point only
- Reliability: Automatic ACK at link layer; no retry if lost

**USB Serial (PC ↔ Base Station)**
- Baud rate: 115,200 bits/second
- Framing: Magic headers and footers for packet boundary detection
- Telemetry header: `0x00 0xAA 0x55 0xFF`
- Control header: `0x00 0xBB 0x66 0xFF`

---

## Hardware

### Bill of Materials

| Component | Qty | Notes |
|-----------|-----|-------|
| ESP-FLY Board | 1 | Flight controller with integrated 4-channel motor PWM driver |
| ESP32-S3 Dev Kit | 1 | Base station wireless relay (standard Arduino-compatible) |
| OV-series Camera | 1 | 320×240 QVGA; typically OV2640 or OV5640 |
| MPU6050 IMU | 1 | Accelerometer + gyroscope on I²C bus (address 0x68) |
| Brushed DC Motors | 4 | 5–15V operating range |
| LiPo Battery | 1 | 1S nominal (3.7V); 500–1000 mAh typical |
| Resistor (10 kΩ) | 2 | Voltage divider for battery monitoring |
| Foil Balloon | 1 | 24–36 inches; helium-filled for ~15–25g lift |
| 3D-Printed Frame | 1 | PLA housing; CAD available in `hardware/` directory |
| USB Cable | 1 | Micro-USB or USB-C (depending on base station variant) |
| Propellers | 4+ | Plastic; CCW and CW matched pairs |

### Motor Configuration

Four motors arranged in a diamond configuration provide three degrees of freedom:

```
           Front
         M1 (CCW) — M4 (CW)
           Left    Right
         M2 (CCW) — M3 (CW)
           Rear

Motor Mapping (GPIO pins):
M1: Front Left   (GPIO 7)  — Forward + Left Yaw
M2: Rear Left    (GPIO 4)  — Vertical thrust
M3: Rear Right   (GPIO 3)  — Vertical thrust (opposite M2)
M4: Front Right  (GPIO 1)  — Forward + Right Yaw

Control:
Forward/backward:  M1 + M4 (front motors together)
Up/down:           M2 − M3 (rear motors opposite)
Yaw rotation:      M1 − M4 (front motors opposite) + gyro damping
```

### GPIO Pinout (Blimp ESP32)

| GPIO | Function | Purpose | Connected To |
|------|----------|---------|--------------|
| 1 | Motor M4 PWM | Front-right motor | Motor driver |
| 2 | ADC input | Battery voltage | Resistive divider |
| 3 | Motor M3 PWM | Rear-right motor | Motor driver |
| 4 | Motor M2 PWM | Rear-left motor | Motor driver |
| 5 | I²C SDA | IMU data | MPU6050 |
| 6 | I²C SCL | IMU clock | MPU6050 |
| 7 | Motor M1 PWM | Front-left motor | Motor driver |
| 10 | XCLK | Camera clock | OV-series camera |
| 13 | PCLK | Pixel clock | OV-series camera |
| 21 | GPIO output | Status LED (optional) | LED + resistor |
| 38 | VSYNC | Frame sync | OV-series camera |
| 39 | SIOC | Camera I²C clock | OV-series camera config |
| 40 | SIOD | Camera I²C data | OV-series camera config |
| 47 | HREF | Row sync | OV-series camera |
| 11–18, 48 | Camera data | Pixel data (Y0–Y7) | OV-series camera |

---

## Installation & Setup

### Prerequisites

**For firmware development:**
- Arduino IDE 1.8.x or 2.x
- ESP32 board definitions (Espressif Arduino core 2.0+)
- Libraries: Adafruit MPU6050, Adafruit Sensor

**For ground control:**
- Python 3.8+
- Packages: `pyserial`, `pygame`
- Optional: `opencv-python` for calibration tools

### Step-by-Step Setup

#### 1. Determine MAC Addresses

Each ESP32 has a unique 48-bit MAC address. You need both your blimp board's MAC and base station board's MAC.

**Create a sketch to read MAC addresses:**

```cpp
#include <WiFi.h>

void setup() {
  Serial.begin(115200);
  delay(1000);
  
  WiFi.mode(WIFI_STA);
  uint8_t mac[6];
  WiFi.macAddress(mac);
  
  Serial.println("\n=== MAC Address ===");
  Serial.print("MAC: ");
  for (int i = 0; i < 6; i++) {
    if (mac[i] < 0x10) Serial.print("0");
    Serial.print(mac[i], HEX);
    if (i < 5) Serial.print(":");
  }
  Serial.println();
}

void loop() { delay(1000); }
```

**For each board:**
1. Connect board to PC via USB
2. Upload the sketch
3. Open Serial Monitor (115,200 baud)
4. Record the MAC address (format: `68:EE:8F:50:28:58`)
5. Label the board clearly (BLIMP or BASE STATION)

**Expected output:**
```
=== MAC Address ===
MAC: 68:EE:8F:50:28:58
```

#### 2. Update Firmware Configuration

Convert MAC addresses to hex array format: `68:EE:8F:50:28:58` → `{0x68, 0xEE, 0x8F, 0x50, 0x28, 0x58}`

**Update blimp firmware (`examples/blimp/blimp.ino` line 60):**
```cpp
uint8_t baseStationAddress[] = {0x68, 0xEE, 0x8F, 0x50, 0x28, 0x58};  // Your base station MAC
```

**Update base station firmware (`examples/base_station/base_station.ino` line 15):**
```cpp
uint8_t blimpAddress[] = {0x30, 0x30, 0xF9, 0x17, 0xFB, 0x8C};  // Your blimp MAC
```

#### 3. Configure Serial Port

The ground control software needs to know which USB port your base station board uses.

**Find your serial port:**

macOS:
```bash
ls /dev/tty.usbmodem* /dev/tty.usbserial*
```

Windows: Device Manager → Ports (COM & LPT)

Linux:
```bash
ls /dev/ttyUSB* /dev/ttyACM*
```

**Update `base_station.py` line 13:**
```python
SERIAL_PORT = "/dev/tty.usbmodem14201"  # macOS example
# or
SERIAL_PORT = "COM9"  # Windows example
# or
SERIAL_PORT = "/dev/ttyUSB0"  # Linux example
```

#### 4. Flash Blimp Firmware

1. Connect blimp board to PC via USB
2. Arduino IDE: Select Board → ESP32-S3 Dev Module (or your variant)
3. Arduino IDE: Select Port → Your USB port
4. Open `examples/blimp/blimp.ino`
5. Click Upload (Ctrl+U)
6. Wait for "Upload complete"
7. Open Serial Monitor (115,200 baud) to verify

**Expected output:**
```
[MODE] MANUAL | [STATE] MANUAL | [MOTORS] M1: 0 | M2: 0 | M3: 0 | M4: 0
```

#### 5. Flash Base Station Firmware

1. Disconnect blimp board
2. Connect base station board to PC via USB
3. Arduino IDE: Select Port → New USB port
4. Open `examples/base_station/base_station.ino`
5. Click Upload
6. Open Serial Monitor to verify

#### 6. Calibrate Camera Color Mask

Camera blob detection requires tuning LAB color-space thresholds for your target color and lighting.

**Flash calibration firmware to blimp:**
1. Open `examples/calibrate/calibrate.ino`
2. Upload to blimp board

**Run calibration tool:**
```bash
python examples/calibrate/calibrate.py
```

**Interactive adjustment:**
- `1` / `Q`: Decrease / increase L_min
- `2` / `W`: Decrease / increase L_max
- `3` / `E`: Decrease / increase A_min
- `4` / `R`: Decrease / increase A_max
- `5` / `T`: Decrease / increase B_min
- `6` / `Y`: Decrease / increase B_max

**Goal:** White overlay exactly covers target color, nothing else.

**Update thresholds in `src/Vision.h` line 93:**
```cpp
static constexpr LabThreshold THRESHOLD_BLIMP = {L_min, L_max, A_min, A_max, B_min, B_max};
```

**Re-flash main firmware:**
1. Open `examples/blimp/blimp.ino`
2. Upload to blimp board

#### 7. Test Communications

Before first flight, verify all three layers are communicating.

**Connect hardware:**
1. Power blimp board with battery (no propellers!)
2. Connect base station board to PC via USB
3. Open terminal and navigate to project folder

**Start ground control:**
```bash
source venv/bin/activate  # if using Python 3.12 venv
python base_station.py
```

**Verify telemetry output:**
```
Connected to Base Station on /dev/tty.usbmodem14201
[TELEMETRY] Motors: [0, 20, 0, 0] || Vision: CX: 0 CY: 0 || IMU: AX: -0.1 AY: -0.2 || Batt: 4.15V | State: MANUAL
```

**Test keyboard input (optional):**
1. Click pygame window to give it focus
2. Press `W` — motors should increase
3. Press `M` — toggle between MANUAL and AUTONOMOUS modes

**Stop test:**
- Press Ctrl+C in terminal
- Disconnect base station board
- Disconnect battery from blimp

---

## Usage

### Manual Flight

1. Start ground control:
   ```bash
   python base_station.py
   ```

2. Click the pygame window to give it keyboard focus

3. Control with keyboard:
   - `W`: Forward (increase M1, M4)
   - `A`: Turn left (increase M4)
   - `D`: Turn right (increase M1)
   - `Q`: Vertical counter-clockwise (increase M3)
   - `E`: Vertical clockwise (increase M2)
   - `M`: Toggle MANUAL ↔ AUTONOMOUS mode
   - `Ctrl+C`: Stop and shut down

4. Alternative: Connect Xbox controller (auto-detected)
   - Left stick Y: Forward / backward
   - Left stick X: Left / right steering
   - Right stick Y: Up / down
   - A button: Toggle mode

### Autonomous Flight

1. Start ground control
2. Press `M` to switch to AUTONOMOUS mode
3. Observe flight state in telemetry:
   - **MANUAL:** Responding to keyboard/controller
   - **TRACKING:** Target visible, adjusting to center it
   - **TURNING:** Target close, executing waypoint turn
   - **SEARCHING:** No target visible (search pattern commented out)

**Tuning autonomous behavior:**
- Overshoot in yaw tracking? Reduce `YAW_GAIN_PER_DEG` in `StateMachine.h`
- Sluggish tracking? Increase the gain
- Jerky turns? Adjust `TURN_KP` and `TURN_KD`

### Post-Flight Analysis

Flight telemetry is logged to `flight.log` (timestamped, human-readable).

```bash
# View raw log
cat flight.log

# Replay with dashboard (if implemented)
python blimp_dashboard.py flight.log
```

---

## Project Structure

```
ESP-FLY-BLIMP-WITH-CAM/
├── README.md                       # This file
├── library.properties              # Arduino library metadata
│
├── src/                            # Firmware library (Arduino)
│   ├── Vision.h / Vision.cpp       # Camera, blob detection, LAB thresholding
│   ├── IMU.h / IMU.cpp             # MPU6050 accelerometer/gyroscope
│   ├── motor.h / motor.cpp         # Motor output data structure
│   ├── BatteryMonitor.h / .cpp     # Battery voltage sensing
│   └── StateMachine.h / .cpp       # Autonomous tracking/turning logic
│
├── examples/                       # Sketch examples
│   ├── blimp/blimp.ino             # Main flight firmware
│   ├── base_station/base_station.ino  # Relay firmware
│   └── calibrate/                  # Camera calibration tools
│       ├── calibrate.ino
│       ├── calibrate.py
│       └── visionBase.ino
│
├── hardware/                       # 3D CAD models
│   ├── Board Housing.step / .stl
│   └── Small Battery Holder.step / .stl
│
├── base_station.py                 # Ground control software (PC)
├── base_station_GUI.py             # GUI variant (WIP)
├── blimp_dashboard.py              # Post-flight analysis tool
├── flight.log                      # Generated at runtime
│
└── docs/                           # Documentation & images
    └── images/
        ├── dtr-arena.png           # Competition environment
        ├── blimp-assembly.png      # Assembled platform
        ├── frame-3d-design.png     # 3D frame rendering
        ├── larc-guide.png          # Competition reference
        └── IAR_LARC2026.pdf        # Official rulebook
```

### Key Components

**Vision.h / Vision.cpp**
- Real-time camera capture and blob detection
- LAB color-space thresholding (tunable via calibration)
- Flood-fill algorithm for connected component analysis
- ROI (region of interest) locking for next-frame prediction

**IMU.h / IMU.cpp**
- MPU6050 accelerometer and gyroscope interface
- I²C communication at 0x68

**StateMachine.h / StateMachine.cpp**
- Autonomous state machine (TRACKING → TURNING → SEARCHING)
- Proportional control with gyro-based damping
- Waypoint turn logic with heading integration
- Tunable gains and thresholds

**blimp.ino**
- Orchestrates sensors, decision logic, motor control
- 100+ Hz real-time control loop
- Failsafe timeout (1000 ms)
- Telemetry packing and ESP-NOW transmission

**base_station.ino**
- USB ↔ ESP-NOW bridge
- Command framing and relaying
- Telemetry buffering and serial output

**base_station.py**
- PC ground control interface
- Keyboard/controller input handling
- Motor computation (20 Hz control loop)
- Telemetry reception (background thread)
- Live status display and flight logging

---

## Technical Reference

### Wireless Packet Structures

**TelemetryPacket (Blimp → Base Station, ~100+ Hz):**
```cpp
typedef struct __attribute__((packed)) {
  uint16_t cx, cy;          // Blob center (pixels)
  uint16_t w, h;            // Blob bounding box (pixels)
  uint32_t pixels;          // Blob pixel count
  float ax, ay, az;         // Acceleration (m/s²)
  float tz;                 // Gyro Z (rad/s)
  int16_t m1, m2, m3, m4;   // Motor PWM values (0–255)
  float yawError;           // Yaw error (degrees)
  float battVoltage;        // Battery voltage (volts)
  uint8_t state;            // Flight state (MANUAL/TRACKING/TURNING/SEARCHING)
} TelemetryPacket;          // ~60 bytes
```

**ControlPacket (PC → Blimp, ~20 Hz):**
```cpp
typedef struct __attribute__((packed)) {
  int16_t motors[4];        // Commanded motor values (0–255)
  uint8_t mode;             // Control mode (MANUAL or AUTONOMOUS)
} ControlPacket;            // 9 bytes
```

### Motor Control

Motors are driven via PWM on GPIO pins 1, 3, 4, 7. Values range from 0 (off) to 255 (full speed).

**All motor outputs are constrained to [0, 255]** to prevent over-current and ensure predictable behavior.

### Failsafe Behavior

If no control packet is received for 1000 ms:
1. Set failsafe flag
2. Force all motor outputs to zero
3. Motors immediately lose thrust

**Rationale:** Lost wireless link is a critical failure. Automatic motor shutdown is safer than continuing on stale commands.

### Vision System (LAB Color Space)

Camera frames are converted from RGB565 to LAB color space:
- **L (Lightness):** 0–100 (independent of color)
- **A (Green–Red axis):** Negative = green, Positive = red
- **B (Blue–Yellow axis):** Negative = blue, Positive = yellow

**Why LAB?** Lighting changes affect L but not A and B, making the system robust to shadows and ambient light variations.

**Tuning via calibration:**
1. Flash `calibrate.ino` to blimp
2. Run `calibrate.py` on PC
3. Adjust thresholds interactively until white overlay matches target color
4. Copy resulting struct into `Vision.h` line 93
5. Re-flash main firmware

**Default threshold (reddish-orange target):**
```cpp
{L: 20–60, A: 10–50, B: 1–30}
```

### Battery Voltage Monitoring

**Hardware setup:**
- Voltage divider: Vbat → 10kΩ resistor → GPIO 2 → 10kΩ resistor → GND
- Divider output = Vbat / 2 (approximately)

**Software formula:**
```cpp
float adcVoltage = (float)rawADC / 4095.0 * 3.3;  // 12-bit ADC
float battVoltage = adcVoltage * 2.0;              // Undo 2:1 divider
```

**Low-battery threshold:** 3.3V (storage-safe level for 1S LiPo). Stop flying and recharge immediately to avoid permanent cell damage.

---

## Development

### Building from Source

**Compile firmware (Arduino IDE):**
1. Open `examples/blimp/blimp.ino`
2. Tools → Board → ESP32-S3 Dev Module
3. Tools → Port → Select your USB port
4. Sketch → Verify (Ctrl+R) to compile
5. Sketch → Upload (Ctrl+U) to upload

**Run ground control:**
```bash
python base_station.py
```

### Code Conventions

**C++ Firmware:**
- CamelCase for classes, snake_case for functions/variables
- ALL_CAPS for constants
- `#ifndef` guards in headers

**Python Ground Control:**
- snake_case for functions and variables
- ALL_CAPS for constants
- Thread-safe shared data protected by locks

**Arduino Sketches:**
- Minimal logic; mostly calls to library functions
- `setup()`: Initialization only
- `loop()`: Main real-time loop

### Known Limitations

- **No integral/derivative control:** Only proportional gains (P control). Adding PID could improve steady-state tracking.
- **No compass:** Gyro integration for heading; drifts over time. External compass (HMC5883L) would help.
- **No altitude sensor:** No barometer or rangefinder. Altitude control is indirect via motor thrust.
- **Search pattern incomplete:** Wiggle-search logic is commented out. Blimp won't actively search for lost targets.
- **No obstacle avoidance:** Operator must avoid obstacles. No lidar, sonar, or distance sensors.
- **Single target tracking:** Vision system tracks one blob. Multiple similar objects cause jitter.
- **Manual color calibration:** Color thresholds must be tuned for each lighting condition.

### Future Enhancements

1. Add compass for absolute heading reference
2. Implement active search pattern (wiggle, spiral, grid)
3. Add PID control for smoother tracking
4. Implement obstacle detection (ultrasonic or TOF)
5. Add altitude hold (barometer + controller)
6. Improve telemetry display (web dashboard or enhanced GUI)
7. Add onboard logging (SD card)
8. Implement multi-blimp coordination

---

## Troubleshooting

### No Telemetry Received

1. **Verify MAC addresses:**
   - Run MAC-detection sketch to confirm actual addresses
   - Blimp firmware must have base station's MAC
   - Base station firmware must have blimp's MAC

2. **Check power:**
   - Is blimp board powered on?
   - Is base station board powered on?

3. **Check serial connection:**
   - Is base station connected to PC via USB?
   - Test serial port with dedicated terminal at 115,200 baud

4. **Update serial port in code:**
   - Confirm `SERIAL_PORT` in `base_station.py` line 13 is correct

5. **Re-flash firmware:**
   - Upload may be incomplete. Try flashing again.
   - Verify correct board and port are selected.

### Motors Not Responding to Keyboard

1. **Click pygame window** to give it keyboard focus

2. **Check mode:**
   - Press `M` to ensure MANUAL mode is active
   - In AUTONOMOUS mode, keyboard is ignored

3. **Verify telemetry:**
   - Check that motors show non-zero values in status
   - If all zeros, firmware may not receive control packets

### Camera Not Detecting Target

1. **Check lighting:**
   - Camera needs reasonable ambient light
   - Point camera at target in good lighting

2. **Run calibration:**
   - Flash `calibrate.ino`, run `calibrate.py`
   - Verify LAB threshold captures target color

3. **Test with different target:**
   - Try solid-colored paper or object (no reflections or patterns)

### Blimp Spirals or Oscillates

1. **Check propeller directions:**
   - Wrong direction causes uncontrollable yaw
   - Swap propeller or reverse motor direction

2. **Increase gyro damping:**
   - If spinning wildly, increase `STRAIGHT_KD` in `blimp.ino` (line 47)
   - Start at `STRAIGHT_KD = 50` and increase as needed

3. **Check motor balance:**
   - Manually spin each motor; should rotate at roughly same speed for same PWM
   - Replace motor if damaged

### Wireless Link Keeps Timing Out

1. **Check ESP-NOW channel:**
   - Both boards should be on channel 1 (hardcoded)
   - Heavy 2.4 GHz interference may cause drops

2. **Optimize antenna placement:**
   - Keep antennas facing each other, away from metal
   - Don't block PCB-printed antenna

3. **Check power supply:**
   - Noisy power supply can cause radio dropouts
   - Try different battery or add capacitor across power pins

4. **Check serial connection:**
   - Base station USB connection may be loose
   - Reconnect USB cable or try different port

### PC Serial Port Not Found

1. **Identify port:**
   - macOS: `ls /dev/tty.usb*`
   - Windows: Device Manager → Ports
   - Linux: `ls /dev/ttyUSB*`

2. **Update code:**
   - Edit `base_station.py` line 13 with correct port

3. **Check for conflicts:**
   - Close Arduino IDE, serial monitors, other instances of `base_station.py`
   - Port may be locked by another application

4. **Test with external serial monitor:**
   - Verify port works at 115,200 baud before running ground control

---

## Safety & Legal

### Safety Warnings

**Propeller and Motor Safety**
- Brushed DC motors spin propellers at high speed (>5000 RPM potential)
- Never operate with hands, hair, or loose clothing near propellers
- Always remove propellers before working on motors
- Test motors in protective enclosure before full assembly

**Battery Safety**
- 1S LiPo batteries require careful handling
- Never short terminals (fire/explosion risk)
- Never over-discharge below 3.0V (permanent cell damage)
- Charge and store in fireproof container
- If battery puffs up, dispose safely (do not throw in trash)

**Autonomous Flight Safety**
- Ensure flight area is clear of obstacles, people, power lines
- Do not fly in cluttered indoor spaces
- Do not fly near open flames or flammable materials
- Always have way to immediately shut down (remove battery)
- Switch to manual mode if unexpected behavior occurs

**Wireless Communication**
- ESP-NOW is unencrypted on open 2.4 GHz band
- Any ESP32 in range can potentially intercept communications
- Do not use for safety-critical applications
- Hobby and research use only

### Legal Considerations

- Check local regulations for unmanned aerial vehicles (UAVs)
- You are responsible for any damage or injury caused by the blimp
- Respect open-source library licenses (Adafruit, Espressif)
- Unintentional interference may affect nearby WiFi or Bluetooth devices

### Pre-Flight Checklist

- [ ] Propellers intact (no cracks, bends, warping)
- [ ] Motor connections secure (no loose wires)
- [ ] Battery voltage 3.7–4.2V (1S LiPo)
- [ ] Failsafe works (stop control → motors zero within 1 second)
- [ ] Wireless link confirmed (telemetry received)
- [ ] Flight area clear (10+ meter radius)
- [ ] Firmware current
- [ ] Color threshold calibrated (if autonomous mode)

---

## References

- [Espressif ESP32 Documentation](https://docs.espressif.com/projects/esp-idf/)
- [Arduino ESP32 Core](https://github.com/espressif/arduino-esp32)
- [Adafruit MPU6050 Library](https://github.com/adafruit/Adafruit_MPU6050)
- [pygame Documentation](https://www.pygame.org/docs/)
- [pyserial Documentation](https://pyserial.readthedocs.io/)
- [Full CAD Model (Onshape)](https://cad.onshape.com/documents/6abb47ea8df48ed88ff41eff/w/e55858d9c5f248cb883d609c/e/1d23eafa7f8f630fb687ec6b)

---

## License

[Specify license here: MIT, GPL, Apache 2.0, etc.]

---

## Contributing

Contributions are welcome. Please:

1. Fork the repository and create a feature branch
2. Test changes before submitting a pull request
3. Document changes in commit messages
4. Follow code conventions (see Development section)
5. Include safety warnings for hardware-related changes

---

## Authors

- **Swarm Robotics Club** — Project initiation and design
- **Contributors** — [List contributors here]

---

## Questions or Issues?

Open an issue on GitHub or contact the project maintainers. See CONTRIBUTING.md for details.

---

**Last updated:** 2025-09-24  
**Status:** Active Development
