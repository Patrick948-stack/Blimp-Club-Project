# ESP-FLY Blimp with Camera

A wireless, vision-guided autonomous blimp built on two ESP32 microcontroller boards linked over **ESP-NOW** and bridged to a PC over **USB serial**. This project demonstrates a complete robotics system for autonomous flight control, combining embedded firmware, real-time sensor fusion, wireless communication, and ground-station software in a fully integrated platform.

**Status:** Active development | **License:** TBD | **Author:** Swarm Robotics Club

---

## 🛩️ Latin American Robotics Competition — International Airship Racing

This repository contains the design files, embedded software, autonomy stack, testing tools, and documentation for Lehigh's autonomous robotic blimp project. The project is advised by **Professor David Saldaña** and prepares the team for the **International Airship Racing (IAR)** category of the **Latin American Robotics Competition (LARC)**.

**LARC 2026** is scheduled for **November 4–6, 2026**, at Universidad Militar Nueva Granada in **Bogotá, Colombia**. The competition brings together student teams, researchers, and institutions working across robotics, artificial intelligence, autonomous systems, mechanical design, and embedded computing. [mecatronica.umng.edu](https://mecatronica.umng.edu.co/index.html/)

The IAR category challenges teams to build and operate autonomous **lighter-than-air (LTA)** robotic systems—commonly called robotic blimps or airships—in a constrained indoor environment. The category emphasizes **reliable autonomy under severe practical constraints**: limited payload capacity, limited sensing and actuation, difficult vehicle dynamics, power limits, and the need to perform aerial tasks consistently rather than only in ideal laboratory conditions.

### Competition Context

LARC is organized as part of the annual LARS/LARC event, which combines robotics competition with an academic symposium. The 2026 event includes:

- LARC OPEN
- LARC SEK
- Very Small Size Soccer (VSSS)
- Humanoid Robot Racing (HRR)
- Line Follower
- **International Airship Racing (IAR)** ← *This project's target*

For IAR, teams are expected to design, build, program, test, and operate their own autonomous airship platforms. The competition evaluates whether a team can turn a lightweight aerial platform into a **dependable robotic system** capable of sensing, planning, controlling itself, and interacting with a structured but realistic competition environment.

#### Competition Environment

![LARC Competition Arena](docs/images/dtr-arena.png)
*Lehigh's Aerial Swarms competing in a live arena environment. Multiple autonomous blimps navigate, locate targets, and execute coordination strategies in a dynamic, adversarial setting.*

#### The ESP-FLY Blimp Platform

![ESP-FLY Blimp Assembly](docs/images/blimp-assembly.png)
*A compact autonomous blimp platform with integrated camera, IMU, four-motor control, wireless communication, and onboard compute. Every component is optimized for minimal mass and maximum control authority.*

#### LARC 2026 Competition Guide

![LARC 2026 Official Documentation](docs/images/larc-guide.png)
*Reference documentation for the LARC 2026 International Airship Racing category, including official rules, arena specifications, and competition procedures. Full details available in `docs/images/IAR_LARC2026.pdf`.*

### The Autonomous Flight Challenge

A robotic blimp has different constraints from ground robots and multirotor drones. It is **buoyant, slow-moving, easily affected by air currents**, and limited in how much mass it can carry. Every component—frame, motors, batteries, sensors, cameras, wiring, computer, radio, and task mechanism—must be justified by its effect on lift, stability, power consumption, and mission reliability.

The competition requires an integrated solution across:

| Subsystem | Responsibility | Competition relevance |
|---|---|---|
| **Envelope & buoyancy** | Provide helium lift and establish neutral or near-neutral buoyancy | Determines payload capacity, altitude behavior, endurance, and controllability |
| **Mechanical structure** | Support all components with minimum added mass | Affects vehicle balance, stability, repairability, and available lift |
| **Propulsion** | Generate forward, vertical, and rotational motion | Enables navigation, alignment, recovery, and task execution |
| **Onboard compute** | Run perception, state estimation, planning, and control | Must meet real-time requirements within power and mass constraints |
| **Perception** | Detect task-relevant features, obstacles, markers, and targets | Must tolerate changing lighting, occlusion, blur, and visual clutter |
| **Autonomy** | Select goals, plan behavior, control motion, recover from failures | Converts a flying platform into a competition-ready robot |
| **Communications** | Support telemetry, debugging, and safety monitoring | Must be reliable without becoming a single point of failure |

### Historical Context: Defend the Republic (DTR)

The Lehigh blimp team previously participated in **Defend the Republic (DTR)**, an autonomous-blimp competition. DTR remains an important part of the team's technical history and has informed previous work in ball capture, visual perception, fleet coordination, and autonomous aerial gameplay.

However, **the active competition target for this repository is LARC International Airship Racing**, and implementation decisions should be validated against the current IAR rules and event documents, not DTR requirements.

### Repository Scope & Design Goals

The purpose of this repository is to develop a blimp that is not only capable of completing a task once, but capable of doing so **repeatedly, safely, and maintainably during a live competition**.

Primary project goals include:

- Design a lightweight and mechanically robust autonomous airship
- Achieve stable buoyancy and predictable trim
- Build a propulsion system with sufficient translational, vertical, and yaw control authority
- Develop onboard perception for the specific IAR game elements and arena conditions
- Implement reliable closed-loop flight control
- Create autonomous task logic that can search, approach, align, execute, verify, and recover
- Minimize the compute, power, mass, and wiring burden of the system
- Create repeatable calibration, pre-flight, and debugging procedures
- Maintain logs and test results for reproducibility
- Document all interfaces so new team members can contribute across mechanical, electrical, and software subteams

**⚠️ Important:** The official **IAR rules for the current LARC edition are the governing source** for the project. Before locking mechanical interfaces, choosing sensors, writing task-specific autonomy, or purchasing major components, confirm the current rulebook and any official clarifications from the organizers.

**LARC 2026 Key Dates:**

| Milestone | Date |
|---|---:|
| Team pre-registration deadline | September 14, 2026 |
| Early registration deadline | September 28, 2026 |
| Regular registration deadline | October 5, 2026 |
| Team Description Paper deadline | October 12, 2026 |
| **LARC 2026 event** | **November 4–6, 2026** |
| Venue | Universidad Militar Nueva Granada, Bogotá, Colombia |

**Official LARC 2026 Documentation:**
- 📋 [Full IAR Rulebook & Competition Guide](docs/images/IAR_LARC2026.pdf) — Complete official rules, arena specifications, task descriptions, and team requirements
- 🔗 [LARC/LARS Official Website](https://mecatronica.umng.edu.co/index.html/) — Event registration, updates, and organizer contact information

---

## ⚡ Quick Start (5 Minutes)

**TL;DR:** If you have two ESP32 boards, a camera, IMU, motors, and a battery, follow this bare-minimum checklist:

1. **Install Arduino IDE** (https://www.arduino.cc/en/software)
2. **Add ESP32 board support** (Arduino IDE → Preferences → Add Boards Manager URL: `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json` → Boards Manager → Install "esp32")
3. **Install libraries** (Sketch → Include Library → Manage Libraries → Search and install: Adafruit MPU6050, Adafruit Sensor)
4. **Find your boards' MAC addresses** (Upload the WiFiScan example to each board and note the printed MAC)
5. **Update firmware:**
   - In `examples/blimp/blimp.ino` line 60: replace `baseStationAddress[]` with your base station MAC
   - In `examples/base_station/base_station.ino` line 15: replace `blimpAddress[]` with your blimp MAC
6. **Flash firmware:**
   - Upload `examples/blimp/blimp.ino` to the blimp board
   - Upload `examples/base_station/base_station.ino` to the base station board
7. **Install Python packages:** `pip3 install pyserial pygame`
8. **Update serial port** in `base_station.py` line 13 (e.g., `COM9` on Windows, `/dev/tty.usbmodem14201` on macOS)
9. **Run ground control:** `python base_station.py`
10. **Fly:** Press W/A/D/Q/E to control motors; press M to toggle autonomous mode

**For detailed setup instructions, see [Installation & Setup](#installation--setup) below.**

---

## Table of Contents

- [🛩️ Latin American Robotics Competition — International Airship Racing](#-latin-american-robotics-competition--international-airship-racing)
- [⚡ Quick Start](#-quick-start-5-minutes)
- [Project Overview](#project-overview)
- [System Architecture](#system-architecture)
- [Hardware Overview](#hardware-overview)
- [Project Structure](#project-structure)
- [Installation & Setup (Detailed)](#installation--setup-detailed)
- [Usage](#usage)
- [Technical Details](#technical-details)
- [Development & Contribution](#development--contribution)
- [Troubleshooting](#troubleshooting)
- [Safety & Legal](#safety--legal)

---

## Project Overview

### What This Project Does

The ESP-FLY Blimp is a small flying robot (approximately 24–36 inches) that combines:

- **Autonomous vision-based tracking:** An onboard camera detects colored objects in real time and calculates the position and size of visual targets.
- **IMU-stabilized flight:** A motion sensor (MPU6050 accelerometer + gyroscope) enables stable hovering, orientation feedback, and precise rotation control.
- **Wireless remote control:** A ground operator commands the blimp via keyboard or Xbox controller, with live telemetry feedback streamed back to the PC.
- **Waypoint-based autonomy:** In autonomous mode, the blimp automatically tracks colored targets and executes pre-programmed rotation sequences (waypoint turns) before returning to tracking.
- **Real-time data logging:** All telemetry (motor speeds, camera data, IMU readings, battery voltage, flight state) is logged to disk for post-flight analysis.

### Intended Use

This project is designed for:
- **Educational platforms:** Teaching robotics, control systems, real-time embedded programming, and wireless communication to hobby robotics clubs and students.
- **Research and prototyping:** Exploring autonomous drone behavior, vision-based tracking algorithms, and proportional/integral/derivative (PID) tuning in a low-cost, accessible platform.
- **Hobby autonomous flight:** Competitive or recreational autonomous blimp racing and target-tracking challenges.

### Key Features

| Feature | Description |
|---------|-------------|
| **Dual-ESP32 architecture** | Blimp board (flight control) + Base station board (wireless relay) for clean separation of concerns |
| **ESP-NOW wireless** | Espressif's low-latency, low-power point-to-point protocol operating at 2.4 GHz |
| **Binary protocols** | Compact, fixed-size packet structures for deterministic real-time communication |
| **Proportional control** | Yaw and pitch correction gains tunable for smooth target tracking |
| **Gyro-based stabilization** | Rate damping prevents tumbling and over-rotation during manual flight |
| **Color thresholding** | LAB color-space mask tuning for robust blob detection under varying lighting |
| **Autonomous waypoint turns** | Gyro-integrated heading control for precise rotation to pre-programmed headings |
| **Live telemetry dashboard** | Terminal-based real-time display of motor outputs, camera data, IMU readings, battery voltage, flight state, and link latency |
| **Failsafe timeout** | Automatic motor shutdown (1 second) if wireless control link is lost |
| **Battery monitoring** | Resistive voltage divider + ADC for safe low-battery warnings |

---

## System Architecture

### Three-Layer Communication Model

The system is organized as three cooperating layers, each running on different hardware:

```
┌─────────────────────────────────────────────────────────────┐
│  Operator (Keyboard or Xbox Controller on PC)               │
│  Input: W/A/D/Q/E keys or joystick analog inputs            │
│  Output: Status display, telemetry dashboard, flight log    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ USB Serial (115,200 baud)
                       │ [0x00 0xBB 0x66 0xFF] + ControlPacket
                       ↓
         ┌──────────────────────────────────┐
         │   Base Station ESP32             │
         │   (USB ↔ ESP-NOW Bridge)         │
         │                                  │
         │   • Receives commands from PC    │
         │   • Relays to Blimp via ESP-NOW  │
         │   • Receives telemetry from      │
         │     Blimp via ESP-NOW            │
         │   • Streams to PC via USB        │
         └──────────┬───────────────────────┘
                    │
                    │ ESP-NOW Wireless (2.4 GHz)
                    │ Variable-latency, reliable delivery
                    │ (100–200 m typical range)
                    │
                    ↓
    ┌────────────────────────────────────────────────┐
    │         Blimp ESP32 (In Flight)                │
    │         (Flight Control + Sensors)             │
    │                                                │
    │  ┌──────────────────────────────────────────┐ │
    │  │ Sensors (sampled every loop iteration)  │ │
    │  │  • OV-series camera (320×240 RGB565)    │ │
    │  │  • MPU6050 IMU (accel + gyro)           │ │
    │  │  • Battery voltage (via ADC)            │ │
    │  └──────────────────────────────────────────┘ │
    │                                                │
    │  ┌──────────────────────────────────────────┐ │
    │  │ Decision Logic                           │ │
    │  │  • Manual mode: pass-through commands   │ │
    │  │  • Autonomous: StateMachine             │ │
    │  │    (track target, execute waypoint      │ │
    │  │     turns, search for target)           │ │
    │  └──────────────────────────────────────────┘ │
    │                                                │
    │  ┌──────────────────────────────────────────┐ │
    │  │ Actuators (driven every loop)            │ │
    │  │  • 4× brushed DC motors (PWM on GPIO)   │ │
    │  │  • Status LED (GPIO 21, optional)       │ │
    │  └──────────────────────────────────────────┘ │
    │                                                │
    │  → Broadcast TelemetryPacket every iteration   │
    │    (vision, IMU, motor outputs, battery,      │
    │     yaw error, flight state)                  │
    └────────────────────────────────────────────────┘
```

### Data Flow Diagram

```mermaid
graph LR
    A["Operator<br/>(Keyboard/Controller)"] -->|"USB Serial (115.2k baud)<br/>[0x00 0xBB 0x66 0xFF]<br/>ControlPacket: motors[4] + mode"| B["Base Station<br/>ESP32"]
    B -->|"ESP-NOW (2.4 GHz)<br/>Variable latency<br/>ControlPacket"| C["Blimp<br/>ESP32"]
    
    C -->|"Read every iteration"| D["Sensors<br/>Camera, IMU, ADC"]
    D -->|"Sensor data<br/>(vision, accel,<br/>gyro, voltage)"| E["Decision Logic<br/>Manual / Autonomous"]
    E -->|"Motor commands<br/>(M1–M4, values 0–255)"| F["Motor Drivers<br/>PWM outputs"]
    
    C -->|"Pack TelemetryPacket<br/>every iteration"| G["Telemetry<br/>(~60 bytes)"]
    G -->|"ESP-NOW (2.4 GHz)<br/>Variable latency"| B
    
    B -->|"USB Serial (115.2k baud)<br/>[0x00 0xAA 0x55 0xFF]<br/>TelemetryPacket + footer"| A
    A -->|"Display status,<br/>log to flight.log"| H["Terminal Display<br/>& Log File"]
```

### Component Relationships

```mermaid
graph TD
    subgraph Blimp ["Blimp ESP32 (blimp.ino)"]
        L1["Main Loop<br/>100+ Hz"] -->|"calls"| L2["Vision::processFrame()"]
        L1 -->|"calls"| L3["IMU::readData()"]
        L1 -->|"calls"| L4["BatteryMonitor::update()"]
        L2 -->|"returns VisionData"| L5["Blob Detection"]
        L3 -->|"returns IMUData"| L6["Gyro Integration"]
        L4 -->|"returns voltage"| L7["Battery Status"]
        
        L1 -->|"calls (if autonomous)"| L8["StateMachine::update()"]
        L8 -->|"uses"| L5
        L8 -->|"uses"| L6
        L8 -->|"returns MotorData"| L9["Motor Outputs"]
        
        L1 -->|"sends via ESP-NOW"| L10["TelemetryPacket"]
        L10 -->|"contains"| L5
        L10 -->|"contains"| L6
        L10 -->|"contains"| L9
        L10 -->|"contains"| L7
    end
    
    subgraph BaseStation ["Base Station ESP32 (base_station.ino)"]
        B1["ESP-NOW Receiver"] -->|"OnDataRecv callback"| B2["Buffer Telemetry"]
        B2 -->|"every loop"| B3["Frame & Write USB"]
        
        B4["USB Serial Reader"] -->|"every loop"| B5["Parse ControlPacket"]
        B5 -->|"OnDataSend callback"| B6["Forward to Blimp<br/>via ESP-NOW"]
    end
    
    subgraph PC ["PC Ground Control (base_station.py)"]
        P1["Keyboard/Controller"] -->|"pygame events"| P2["Input Handler"]
        P2 -->|"compute_motors()"| P3["Motor Values 0–255"]
        P3 -->|"pack_control()"| P4["ControlPacket"]
        P4 -->|"frame & write"| P5["USB Serial to<br/>Base Station"]
        
        P6["Telemetry Reader<br/>Thread"] -->|"reads USB"| P7["Buffer & Parse"]
        P7 -->|"extract fields"| P8["Telemetry Dict<br/>guarded by lock"]
        P8 -->|"main thread reads"| P9["Display Status<br/>& Log"]
    end
    
    L10 -->|"esp_now_send()"| B1
    B3 -->|"Serial.write()"| P6
    P5 -->|"ser.write()"| B4
```

---

## Hardware Overview

### Bill of Materials

| Component | Qty | Purpose | Notes |
|-----------|-----|---------|-------|
| **ESP-FLY Board** (ESP32-S3 + motor driver) | 1 | Flight controller, motor driver | Integrated 4-channel motor PWM driver |
| **ESP32-S3 Dev Board** (generic) | 1 | Base station relay | Standard Arduino-compatible board |
| **OV-series Camera Module** | 1 | Vision tracking | Typically OV2640 or OV5640; configured for 320×240 QVGA |
| **MPU6050 IMU** | 1 | Motion measurement | Accelerometer + gyroscope on I²C (0x68) |
| **Brushed DC Motor** | 4 | Propeller drive | Small motors (5–15V operating range) |
| **LiPo Battery** | 1 | Power source | 1S (~3.7V nominal, 4.2V charged), 500–1000 mAh typical |
| **Resistor** (10 kΩ) | 2 | Voltage divider | For battery voltage sensing |
| **Foil Balloon** | 1 | Airframe | 24–36 inch helium-filled (provides ~15–25g lift) |
| **3D-Printed Frame** | 1 | Structure | PLA housing for board, motors, sensors (see `hardware/`) |
| **USB Cable** | 1 | PC connectivity | Micro-USB or USB-C, depending on base station board |
| **Propellers** | 4 | Thrust generation | Plastic props, CCW and CW matched pairs |

### Frame Design

![ESP-FLY Frame 3D Design](docs/images/frame-3d-design.png)
*3D CAD rendering of the ESP-FLY blimp frame structure showing motor placement (M1–M4), board mounting, camera orientation, battery storage, and overall geometry. All components are optimized for minimal mass while maintaining structural rigidity.*

The frame is designed to:
- Mount the ESP-FLY board, IMU, and camera at the center of mass
- Position all four motors for balanced thrust distribution
- Minimize airflow disruption from the structure
- Allow quick battery and sensor access for field repairs
- Distribute mass to achieve neutral or near-neutral buoyancy with helium

### Motor Configuration

The four motors (M1–M4) are arranged in a **diamond configuration** (front-left, front-right, rear-left, rear-right) to provide three degrees of freedom:

```
        Front
    M1 (CCW) — M4 (CW)
        |         |
    (left)    (right)
        |         |
    M2 (CCW) — M3 (CW)
        Rear

M1: Front Left   → GPIO 7  → Forward + Left Yaw
M2: Rear Left    → GPIO 4  → Up (vertical)
M3: Rear Right   → GPIO 3  → Down (vertical, opposite M2)
M4: Front Right  → GPIO 1  → Forward + Right Yaw
```

**Degrees of freedom:**
- **Forward/backward (pitch):** M1 + M4 (front motors)
- **Up/down (vertical):** M2 − M3 (rear motors, differential)
- **Yaw rotation:** M1 − M4 (front motors, differential) + gyro damping

### Pin Mapping: Blimp ESP32 (ESP-FLY)

| GPIO | Function | Purpose | Connected To |
|------|----------|---------|--------------|
| 1 | Motor M4 PWM | Front-right motor | Motor driver |
| 2 | ADC input | Battery voltage | Resistive divider (Vbat: 2× 10K resistors) |
| 3 | Motor M3 PWM | Rear-right motor | Motor driver |
| 4 | Motor M2 PWM | Rear-left motor | Motor driver |
| 5 | I²C SDA | IMU data | MPU6050 SDA |
| 6 | I²C SCL | IMU clock | MPU6050 SCL |
| 7 | Motor M1 PWM | Front-left motor | Motor driver |
| 10 | XCLK | Camera clock | OV-series camera |
| 11–18, 48 | Camera data lines | Pixel data (Y0–Y7) | OV-series camera |
| 13 | PCLK | Pixel clock | OV-series camera |
| 21 | GPIO output | Status LED (optional) | LED + resistor + GND |
| 38 | VSYNC | Frame sync | OV-series camera |
| 39 | I²C SCL | Camera config clock | OV-series camera (SIOC) |
| 40 | I²C SDA | Camera config data | OV-series camera (SIOD) |
| 47 | HREF | Row sync | OV-series camera |

**Image placeholder — Blimp Assembly Diagram**  
Needed: A labeled diagram showing the blimp's physical layout: balloon, frame, board placement, motor positions (M1–M4), camera orientation, battery placement, and antenna positions.  
Purpose: Helps new users visualize the physical structure and motor arrangement without opening CAD.  
Suggested source: Onshape export (https://cad.onshape.com/documents/6abb47ea8df48ed88ff41eff/w/e55858d9c5f248cb883d609c/e/1d23eafa7f8f630fb687ec6b) or a photograph of a fully assembled blimp.  
Replacement path: `docs/images/blimp-assembly.png`

---

## Project Structure

### Directory Tree

```
ESP-FLY-BLIMP-WITH-CAM/
├── README.md                           # This file
├── library.properties                  # Arduino library metadata
│
├── src/                                # Blimp firmware library (Arduino library)
│   ├── Vision.h / Vision.cpp           # Camera capture, color thresholding, blob tracking
│   ├── IMU.h / IMU.cpp                 # MPU6050 accelerometer/gyro interface
│   ├── motor.h / motor.cpp             # Motor output data structure & helpers
│   ├── BatteryMonitor.h / .cpp         # Battery voltage sensing & low-battery detection
│   └── StateMachine.h / .cpp           # Autonomous state machine (tracking, turning, searching)
│
├── examples/                           # Sketch examples using the library
│   ├── blimp/
│   │   └── blimp.ino                   # Main firmware for flying blimp ESP32
│   │
│   ├── base_station/
│   │   └── base_station.ino            # Relay firmware for base station ESP32
│   │
│   └── calibrate/
│       ├── calibrate.ino               # Camera firmware variant: streams JPEG frames
│       ├── calibrate.py                # Live LAB color-mask tuning tool
│       └── visionBase.ino / visionBase.py  # Vision testing utilities
│
├── hardware/                           # 3D CAD models for physical structure
│   ├── Board Housing.step / .stl       # Enclosure for ESP32 board
│   ├── Small Battery Holder.step / .stl # Mount for LiPo battery
│   └── [CAD model on Onshape]
│
├── base_station.py                     # PC ground-control software (main entry point)
├── base_station_GUI.py                 # (WIP) GUI variant of ground control
├── blimp_dashboard.py                  # Post-flight telemetry replay/visualization tool
│
├── flight.log                          # (Generated at runtime) Flight telemetry log
└── .git/                               # Version control

```

### File-by-File Explanation

#### **`src/Vision.h` & `src/Vision.cpp`**

**Role:** Real-time camera capture, color-space conversion, and blob (target) detection.

**Key responsibilities:**
- Initialize the OV-series camera module for 320×240 RGB565 output
- Convert each frame's pixels from RGB565 to LAB color space (internally)
- Apply a tunable LAB color threshold to create a binary mask (matches = white, no match = black)
- Use a fast flood-fill algorithm to find all connected regions of matching pixels
- Return the **largest blob** (target), its center (cx, cy), bounding box (w, h), and pixel count
- Maintain a **region-of-interest (ROI) lock** to focus the next frame's search around the detected target

**Important constants:**
- `THRESHOLD_BLIMP` (line 93): LAB thresholds (L: 20–60, A: 10–50, B: 1–30). This is the **primary tuning knob** for vision tracking. Must be calibrated to your specific target color and lighting.
- `AREA_THRESHOLD_LOCKED` (94): Minimum blob size to maintain lock (50 pixels)
- `AREA_THRESHOLD_SEARCH` (95): Minimum blob size to initiate lock (100 pixels)
- `MAX_W`, `MAX_H` (28–29): Frame resolution (320×240)

**Key functions:**
- `setup()`: Allocates memory, initializes camera, precomputes color lookup table
- `processFrame()`: Captures a frame, applies color mask, finds largest blob
- `buildVisionData()`: Packages blob data into telemetry struct, updates ROI for next frame
- `findLargestBlob()`: Flood-fill algorithm to detect connected regions of matching color
- `generateSramMaskFast()`: Uses precomputed LUT for fast pixel-to-mask conversion

**Data structures:**
- `VisionData`: center (cx, cy), bounding box (w, h), pixel count — packed into every telemetry packet
- `FrameResult`: camera frame, metadata, detected blob, validity flag

**Critical optimization note:** Uses a precomputed 65,536-bit lookup table (LUT) to map each possible RGB565 value to a single bit (match or no match). This avoids expensive color-space math on every pixel, allowing real-time processing of 320×240 frames.

---

#### **`src/IMU.h` & `src/IMU.cpp`**

**Role:** Interface to the MPU6050 accelerometer/gyroscope.

**Key responsibilities:**
- Initialize I²C communication (SDA=GPIO5, SCL=GPIO6) at address 0x68
- Read accelerometer (ax, ay, az in m/s²) and gyroscope (tz in rad/s, yaw rotation rate)
- Return readings in a packed `IMUData` struct

**Data structures:**
- `IMUData`: four floats (ax, ay, az, tz) — packed into every telemetry packet

**Key functions:**
- `setup()`: Initializes I²C and connects to MPU6050
- `readData()`: Polls the sensor and returns latest readings

**Dependencies:** Adafruit_MPU6050 library (must be installed via Arduino IDE Library Manager)

---

#### **`src/motor.h` & `src/motor.cpp`**

**Role:** Defines the motor output data structure.

**Data structures:**
- `MotorData`: four int16_t fields (m1, m2, m3, m4), each 0–255. Represents the actual motor PWM values being driven during this loop iteration.

**Key function:**
- `buildMotorData()`: Convenience constructor to pack four motor values into a struct.

**Why it matters:** This struct is returned by `StateMachine::update()` and packed into every telemetry packet so the PC can see what motors are actually doing.

---

#### **`src/BatteryMonitor.h` & `src/BatteryMonitor.cpp`**

**Role:** Read and report battery voltage via a resistive voltage divider and ADC.

**Key responsibilities:**
- Initialize ADC (GPIO 2) for 12-bit reading (0–4095 counts representing 0–3.3V)
- Read the ADC value 8 times and average to filter noise
- Convert ADC reading to battery voltage using the divider formula: `V_bat = V_adc × (R_top + R_bottom) / R_bottom`
- Detect low battery (voltage ≤ 3.3V, typical for 1S LiPo storage safety threshold)
- Optionally flash an LED when battery is low

**Hardware context:**
- The battery rail (Vbat) is approximately 5V when charged
- A 2:1 resistive divider (10K + 10K) brings Vbat down to 2.5V, safe for the ESP32's 3.3V ADC
- Formula: `V_bat = V_adc × 2`

**Key methods:**
- `begin()`: Initializes ADC
- `update()`: Reads and computes voltage
- `getVoltage()`: Returns last computed voltage
- `isLowBattery()`: Checks if voltage is below threshold

---

#### **`src/StateMachine.h` & `src/StateMachine.cpp`**

**Role:** Autonomous control logic for tracking targets, executing waypoint turns, and searching for targets.

**Key concepts:**

The state machine has three sub-states:

1. **STATE_TRACKING:** Target is visible and not yet close enough. Applies proportional yaw/pitch corrections to center the blob, plus gyro-based rate damping.

2. **STATE_TURNING:** Target is close enough (blob area > 29,500 pixels, debounced over 5 frames). Executes a preprogrammed rotation: integrates gyro yaw over time, compares to the next waypoint's target heading, applies proportional + damping correction until rotation settles.

3. **STATE_SEARCHING:** No target visible. Currently unused (commented out), but framework exists for a "wiggle" search pattern.

**Key configuration constants** (in `StateMachineConfig` namespace):
- `DEFAULT_FORWARD_POWER` (40): Baseline thrust on forward motors (M1, M4)
- `DEFAULT_UPWARD_POWER` (20): Baseline thrust on vertical motors (M2, M3)
- `YAW_GAIN_PER_DEG` (10): Motor power per degree of yaw error during tracking
- `PITCH_GAIN_PER_DEG` (5): Motor power per degree of pitch error during tracking
- `TURNING_AREA` (29,500): Blob pixel area threshold to trigger waypoint turn
- `CLOSE_ENOUGH_FRAME_CONFIRM` (5): Consecutive frames above TURNING_AREA required before actually initiating a turn (debouncing)
- `TURN_KP` (180): Proportional gain for rotation to heading
- `TURN_KD` (5): Damping gain during rotation
- `WAYPOINT_LIST` (`{π/2, π/2, π/2, π/2}`): Pre-programmed rotation angles (radians) for four waypoints

**Key methods:**
- `update(vData, iData, yawError, pitchError)`: Called once per loop with sensor data; returns motor outputs and updates internal state
- `currentState()`: Returns the current sub-state (TRACKING, TURNING, or SEARCHING)
- `getTurnYawErrorDeg()`: Returns gyro-based heading error during waypoint turns

**Critical insight:** The state machine is **called only in autonomous mode**. In manual mode, the blimp firmware ignores `StateMachine::update()` and directly passes motor commands from the base station to the motors (with gyro damping applied).

---

#### **`examples/blimp/blimp.ino`**

**Role:** Main firmware for the flying blimp. Orchestrates all sensors, decision logic, and motor outputs in a real-time loop.

**Key responsibilities:**

1. **Initialization** (`setup()` function):
   - Initialize serial (115,200 baud) for debug output
   - Set up WiFi + ESP-NOW (channel 1, no encryption)
   - Register send/receive callbacks
   - Add base station as a peer (using its MAC address)
   - Initialize camera, IMU, and battery monitor

2. **Main loop** (`loop()` function, runs 100+ times per second):
   - Sample camera (`vision.processFrame()`) → get blob position, size, pixel count
   - Sample IMU (`imu.readData()`) → get acceleration and gyro data
   - Update battery voltage (every 500 ms)
   - Calculate yaw and pitch errors based on blob offset from frame center
   - Check wireless link health (if no control packet in 1000 ms, mark as stale → failsafe)
   - **Choose control path:**
     - Manual mode: pass incoming motor commands directly, apply gyro damping
     - Autonomous mode: call `stateMachine.update()` to compute motor commands
   - Clamp motor outputs to 0–255
   - Pack and send telemetry packet via ESP-NOW
   - Drive motors via `analogWrite()`
   - Yield CPU with `vTaskDelay(1)`

**Compile-time switch:**
- `#define use_camera 1`: Enable camera (default). Set to 0 to disable camera code for debugging (vision data will report zero).

**Data structures:**
- `TelemetryPacket` (lines 62–70): Sent from blimp to base station every loop. Contains vision, IMU, motor outputs, yaw error, battery voltage, and state.
- `ControlPacket` (lines 72–76): Received from base station. Contains motor commands (M1–M4) and mode byte (MANUAL or AUTONOMOUS).

**Important constants:**
- `HORIZONTAL_FOV_DEG` (57.4°): Camera horizontal field of view. Used to convert pixel offset to degrees.
- `VERTICAL_FOV_DEG` (44.6°): Camera vertical field of view.
- `STRAIGHT_KD` (25): Gyro damping gain for manual mode. Prevents yaw drift during forward flight.
- `CONTROL_TIMEOUT_MS` (1000): Failsafe timeout. If no control packet received for this duration, motors are forced to zero.
- `BATTERY_READ_INTERVAL_MS` (500): Battery voltage sampling interval.

---

#### **`examples/base_station/base_station.ino`**

**Role:** Relay firmware for the base station ESP32. Bridges USB serial ↔ ESP-NOW.

**Key responsibilities:**

1. Initialize serial (115,200 baud) for USB communication
2. Set up ESP-NOW and register the blimp as a peer
3. **Main loop:**
   - If new telemetry from blimp: frame it (header + payload + footer) and write to USB serial
   - If new command from USB serial: parse, verify header, forward to blimp via ESP-NOW

**Data structures:**
- `TelemetryPacket`: Same as in blimp.ino; received from blimp via ESP-NOW
- `ControlPacket`: Same as in blimp.ino; received from PC via USB serial, forwarded to blimp

**Protocol markers:**
- Telemetry header: `0x00 0xAA 0x55 0xFF`
- Telemetry footer: `0xEE 0xFF`
- Control header: `0x00 0xBB 0x66 0xFF`

**Critical note:** The blimp's MAC address must be hardcoded in `blimpAddress[]` (line 15) and must match the actual MAC address of the blimp board. If they don't match, the base station cannot communicate with the blimp.

---

#### **`base_station.py`**

**Role:** Ground-control software. Runs on the PC and provides the human interface.

**Key responsibilities:**

1. **Input handling** (~every 1 ms):
   - Capture keyboard input (W/A/D/Q/E for movement, M to toggle mode)
   - Capture Xbox controller input (analog sticks and buttons)
   - Update the active mode (MANUAL or AUTONOMOUS)

2. **Motor computation** (~20 Hz):
   - Compute motor values based on active keys/sticks
   - Keyboard: simple; each key adds 50 units of thrust to specific motors
   - Controller: analog sticks with deadzone, scaled to 0–200 power range

3. **Control transmission** (~20 Hz, every 50 ms):
   - Pack motor values and mode into a `ControlPacket`
   - Frame it (header + payload)
   - Write to USB serial

4. **Telemetry reception** (dedicated background thread):
   - Continuously read bytes from USB serial
   - Buffer and scan for telemetry frame headers
   - When a complete frame is found, unpack the payload into 16 fields
   - Track frame timing to compute FPS and latency
   - Update a shared `latest_telemetry` dict (protected by lock)

5. **Display** (~20 Hz, when new telemetry arrives):
   - Main thread renders a 3-line status block to the terminal and pygame window
   - Line 1: Motors, vision data (center, size, pixel count), IMU data, yaw error, battery voltage, state
   - Line 2: Control mode and current motor commands
   - Line 3: Frame delta, average latency, FPS, serial queue size
   - Append timestamped copy to `flight.log` for post-flight analysis

**Key configuration:**
- `SERIAL_PORT` (line 13): Platform-specific (COM9 on Windows, /dev/ttyUSB0 on Linux, /dev/tty.usbmodem* on macOS)
- `BAUD_RATE` (line 14): 115,200 (must match base station firmware)
- `CONTROLLER_MAX_POWER` (line 54): 200 (cap on any motor value from controller)
- `CONTROLLER_DEADZONE` (line 55): 0.15 (ignore stick noise within 15% of center)

**Data structures:**
- `latest_telemetry` (dict, line 99): Shared between main thread and telemetry reader thread. Keys: motors, vision data, IMU data, battery, state, timing data.
- `ControlPacket` (packed struct): 4× int16 (motors) + 1× uint8 (mode) = 9 bytes

**Threading model:**
- **Main thread:** Keyboard/controller polling, motor computation, control transmission, display rendering
- **Telemetry reader thread:** Serial reading, frame parsing, dict updates (protected by `telemetry_lock`)

---

#### **`examples/calibrate/calibrate.ino` & `calibrate.py`**

**Role:** Offline color-mask tuning tool. Separate from the main flight firmware.

**calibrate.ino:**
- Alternative firmware for the blimp ESP32
- Streams JPEG frames (not RGB565) over USB serial to save bandwidth
- Used only during setup; not flown with this firmware

**calibrate.py:**
- Reads JPEG frames from `calibrate.ino` over USB serial
- Applies adjustable LAB thresholds in real time
- Displays the binary mask overlay on the camera image
- Allows keyboard control to adjust thresholds interactively (keys 1–6, Q–Y)
- Prints the final calibrated LAB values and a C++ struct copy-paste line

**Workflow:**
1. Flash `calibrate.ino` onto the blimp board
2. Run `python calibrate.py` on PC
3. Adjust thresholds (1/Q for L_min/L_max, 2/W for A_min/A_max, etc.) until blob is detected correctly
4. Copy the printed struct into `Vision.h` as `THRESHOLD_BLIMP`
5. Re-flash `blimp.ino` and fly

---

#### **`blimp_dashboard.py`**

**Role:** Post-flight telemetry visualization and replay.

**Capabilities:**
- Parse a `flight.log` file (human-readable telemetry text)
- Replay frame by frame with play/pause/speed controls
- Extract telemetry data (motors, vision, IMU, battery, state, latency)
- Display charts and statistics about flight performance

**Not a flight-critical tool.** Used for analysis and debugging after flights are complete.

---

#### **`library.properties`**

Arduino library metadata. Tells the Arduino IDE that the `src/` directory contains an Arduino library named "ESP-FLY-BLIMP-WITH-CAM" with public headers `Vision.h` and `IMU.h`.

**When to edit:** Only if you rename the library or add/remove public headers.

---

#### **`hardware/` Directory**

3D CAD models for physical parts:
- `Board Housing.step / .stl`: Enclosure for the ESP32 board
- `Small Battery Holder.step / .stl`: Mount for the LiPo battery

**Formats:**
- `.step`: Standard CAD interchange format (open in FreeCAD, Fusion 360, etc.)
- `.stl`: Stereolithography format (ready for 3D printing)

**Full CAD model:** https://cad.onshape.com/documents/6abb47ea8df48ed88ff41eff/w/e55858d9c5f248cb883d609c/e/1d23eafa7f8f630fb687ec6b

---

## Installation & Setup (Detailed)

This section walks you through a complete setup from zero to flying, assuming you have never done this before. Estimated time: **1–2 hours** (mostly waiting for downloads and firmware uploads).

### Prerequisites

#### For Blimp Firmware

- **Arduino IDE** (version 1.8.x or 2.x)
  - Download: https://www.arduino.cc/en/software
  - On macOS: `brew install arduino-ide`

- **ESP32 board definitions** (Espressif Arduino core)
  - In Arduino IDE: Preferences → Additional Boards Manager URLs
  - Add: `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json`
  - Tools → Board Manager → Search "esp32" → Install "esp32 by Espressif Systems" (version 2.0+)

- **Required libraries** (Arduino IDE Library Manager):
  - Adafruit MPU6050
  - Adafruit Sensor (dependency)
  - esp32-camera (included with ESP32 board package, but verify in Sketch → Include Library → Manage Libraries)

#### For Ground Control Software

- **Python 3** (version 3.8+)
  - macOS: `brew install python3` or https://www.python.org/downloads/
  - Windows/Linux: https://www.python.org/downloads/

- **Python packages:**
  ```bash
  pip3 install --user pyserial pygame
  ```

- **Optional** (for calibration and dashboard):
  ```bash
  pip3 install --user opencv-python
  ```

### Step 1: Identify Your Hardware

**Blimp board (ESP-FLY):** This is where the main flight firmware runs. It has:
- Built-in motor driver (4-channel PWM outputs)
- Camera and IMU connectors
- Power distribution

**Base station board (generic ESP32-S3):** This is where the relay firmware runs. It has:
- USB connector (connects to PC)
- ESP-NOW capability (same as blimp board)

**Action:** Label both boards clearly (e.g., "BLIMP" and "BASE STATION") to avoid uploading to the wrong one.

### Step 2: Determine MAC Addresses

Each ESP32 has a unique 48-bit MAC address (6 bytes, e.g., `68:EE:8F:50:28:58`). You need to find both your blimp board's MAC and your base station board's MAC.

**What you'll do:**
1. Create a simple sketch that reads each board's MAC address
2. Upload it to the blimp board, read the output
3. Upload it to the base station board, read the output
4. Save both MAC addresses for the next step

**Complete beginner-friendly steps:**

1. **Open Arduino IDE** and create a new sketch (File → New)

2. **Paste this code into the editor:**
   ```cpp
   #include <WiFi.h>
   
   void setup() {
     Serial.begin(115200);
     delay(1000);  // Wait for serial to be ready
     
     WiFi.mode(WIFI_STA);
     
     uint8_t mac[6];
     WiFi.macAddress(mac);
     
     Serial.println("\n\n=== MAC Address ===");
     Serial.print("MAC: ");
     for (int i = 0; i < 6; i++) {
       if (mac[i] < 0x10) Serial.print("0");  // Leading zero for single-digit hex
       Serial.print(mac[i], HEX);
       if (i < 5) Serial.print(":");
     }
     Serial.println("\n");
     Serial.println("Copy this MAC address to a text file!");
   }
   
   void loop() {
     delay(1000);
   }
   ```

3. **For the BLIMP board:**
   - Connect the blimp board to your Mac via USB
   - Tools → Board → Select "ESP32-S3 Dev Module" (or your specific board variant)
   - Tools → Port → Select the USB port that appeared
   - Click Upload (or Ctrl+U)
   - Wait for "Upload complete" message
   - Click the Serial Monitor icon (top-right corner, or Tools → Serial Monitor)
   - Make sure the baud rate is set to **115200** (bottom-right of Serial Monitor)
   - You should see output like:
     ```
     === MAC Address ===
     MAC: 68:EE:8F:50:28:58
     
     Copy this MAC address to a text file!
     ```
   - **Copy and save this MAC** (e.g., in a text file called `MAC_addresses.txt`)
   - Label this as: **BLIMP MAC = 68:EE:8F:50:28:58** (your actual MAC will be different)

4. **For the BASE STATION board:**
   - Disconnect the blimp board
   - Connect the base station board to your Mac via USB
   - Tools → Port → Select the NEW USB port that appeared (should be different from before)
   - Click Upload again (same sketch, different board)
   - Open Serial Monitor
   - You should see a different MAC address
   - **Copy and save this MAC** 
   - Label this as: **BASE STATION MAC = XX:XX:XX:XX:XX:XX** (your actual MAC)

**Common issue:** If you get "Failed to upload," check that you've selected the correct board and port. The board must be connected via USB and the port must be visible in Tools → Port.

**Now you have two MAC addresses.** These are crucial for the next step.

### Step 3: Update MAC Addresses in Firmware

Now you'll update the firmware code to use your actual MAC addresses. This is **critical**—if the MAC addresses don't match, the blimp and base station can't talk to each other.

**What you need:**
- Your BLIMP MAC address (from Step 2)
- Your BASE STATION MAC address (from Step 2)

**Format conversion:** The MAC address `68:EE:8F:50:28:58` becomes `{0x68, 0xEE, 0x8F, 0x50, 0x28, 0x58}` in code. Just replace the colons with `, 0x` and add `{0x` at the start and `}` at the end.

**Example:** If your base station MAC is `30:30:F9:17:FB:8C`, it becomes `{0x30, 0x30, 0xF9, 0x17, 0xFB, 0x8C}`

**Step 3a: Update the Blimp Firmware**

1. Open `examples/blimp/blimp.ino` in Arduino IDE (File → Open)
2. Go to line 60 (Ctrl+G, then type 60)
3. Find this line:
   ```cpp
   uint8_t baseStationAddress[] = {0x30, 0x30, 0xF9, 0x17, 0xFB, 0x8C};
   ```
4. Replace the six numbers with your BASE STATION MAC (converted to hex format)
   - **Example replacement (if your base station MAC is 68:EE:8F:50:28:58):**
     ```cpp
     uint8_t baseStationAddress[] = {0x68, 0xEE, 0x8F, 0x50, 0x28, 0x58};
     ```
5. **Save the file** (Ctrl+S)

**Step 3b: Update the Base Station Firmware**

1. Open `examples/base_station/base_station.ino` in Arduino IDE
2. Go to line 15
3. Find this line:
   ```cpp
   uint8_t blimpAddress[] = {0x68, 0xee, 0x8f, 0x50, 0x28, 0x58};
   ```
4. Replace the six numbers with your BLIMP MAC (converted to hex format)
   - **Example replacement (if your blimp MAC is 30:30:F9:17:FB:8C):**
     ```cpp
     uint8_t blimpAddress[] = {0x30, 0x30, 0xF9, 0x17, 0xFB, 0x8C};
     ```
5. **Save the file** (Ctrl+S)

**Sanity check:** The base station should know the blimp's MAC, and the blimp should know the base station's MAC. If you got them backwards, wireless communication will fail.

### Step 4: Configure Serial Port (PC)

The `base_station.py` script needs to know which USB port your base station board is connected to. This varies by operating system.

**Step 4a: Find your serial port**

**On macOS:**
1. Open Terminal (Cmd+Space, type "Terminal")
2. Paste this command:
   ```bash
   ls -la /dev/tty.usbmodem* /dev/tty.usbserial*
   ```
3. You should see output like `/dev/tty.usbmodem14201` or `/dev/tty.usbserial-1420`
4. Copy this path (the full path, e.g., `/dev/tty.usbmodem14201`)

**On Windows:**
1. Open Device Manager (right-click Start Menu → Device Manager)
2. Expand "Ports (COM & LPT)"
3. Look for "USB Serial Device (COM9)" or similar
4. Note the COM port number (e.g., COM9, COM5, etc.)

**On Linux:**
1. Open Terminal
2. Paste this command:
   ```bash
   ls -la /dev/ttyUSB* /dev/ttyACM*
   ```
3. You should see `/dev/ttyUSB0`, `/dev/ttyACM0`, or similar
4. Copy this path

**Step 4b: Update base_station.py**

1. Open `base_station.py` in any text editor (e.g., VS Code)
2. Go to line 13:
   ```python
   SERIAL_PORT = "COM9"  # Adjust for your OS ('/dev/ttyUSB0' or '/dev/ttyACM0')
   ```
3. Replace with your actual port:
   - **macOS example:** `SERIAL_PORT = "/dev/tty.usbmodem14201"`
   - **Windows example:** `SERIAL_PORT = "COM9"`
   - **Linux example:** `SERIAL_PORT = "/dev/ttyUSB0"`
4. **Save the file** (Ctrl+S)

**Tip:** If you're not sure which port is the base station, try disconnecting the base station and running `ls /dev/tty.usb*` again to see what disappears. That's your port.

### Step 5: Flash Blimp Firmware

This step uploads the flight control code to the blimp board. The blimp will not fly until this is done.

**Detailed steps:**

1. **Connect the blimp board to your Mac via USB** (use a good USB cable; cheap cables sometimes don't work)

2. **In Arduino IDE, select the board:**
   - Click Tools → Board → esp32
   - Scroll down and select "ESP32-S3 Dev Module" (or the specific variant you have)
   - If you don't see "esp32" options, you didn't complete the Prerequisites. Go back and install the ESP32 board support.

3. **Select the USB port:**
   - Click Tools → Port
   - Select the port that appeared (should have "usbmodem" or "usbserial" in the name)
   - **Important:** If you don't see a port, the USB cable isn't working or the board isn't recognized. Try:
     - A different USB cable
     - A different USB port on your Mac
     - Restarting Arduino IDE

4. **Open the firmware file:**
   - Click File → Open
   - Navigate to `examples/blimp/blimp.ino` in your project folder
   - The file opens in a new tab

5. **Upload the firmware:**
   - Click the Upload button (right arrow icon, or Ctrl+U)
   - **Do NOT unplug the board during upload**
   - Wait for the message "Upload complete" (should take 30–60 seconds)
   - If upload fails, check the error message in the console. Common fixes:
     - Try clicking Upload again
     - Try a different USB port
     - Restart Arduino IDE

6. **Verify the upload:**
   - Open the Serial Monitor (Tools → Serial Monitor)
   - Make sure the baud rate is set to **115200** (bottom-right corner)
   - You should see debug output starting with:
     ```
     [MODE] MANUAL | [STATE] MANUAL | [MOTORS] M1: 0 | M2: 0 | M3: 0 | M4: 0
     ```
   - If you see this, the blimp firmware is working! ✓

**Expected output:**
```
[ESP-NOW] Telemetry send failed to enqueue, err=...  (normal at first, until base station is paired)
[MODE] MANUAL | [STATE] MANUAL | [MOTORS] M1: 0 | M2: 0 | M3: 0 | M4: 0
[MODE] MANUAL | [STATE] MANUAL | [MOTORS] M1: 0 | M2: 0 | M3: 0 | M4: 0
...
```

You can keep the Serial Monitor open for debugging, but it's not required.

### Step 6: Flash Base Station Firmware

This step uploads the wireless relay code to the base station board.

**Detailed steps:**

1. **Disconnect the blimp board from USB** (unplug it)

2. **Connect the base station board to your Mac via USB**

3. **In Arduino IDE, select the board:**
   - Click Tools → Board → esp32
   - Select "ESP32-S3 Dev Module" (or your variant)
   - This should be the same selection as Step 5

4. **Select the USB port:**
   - Click Tools → Port
   - Select the port that appeared (should be different from the blimp port)
   - It will likely have a different serial number in the name

5. **Open the firmware file:**
   - Click File → Open
   - Navigate to `examples/base_station/base_station.ino`

6. **Upload the firmware:**
   - Click Upload (Ctrl+U)
   - Wait for "Upload complete"

7. **Verify the upload:**
   - Open Serial Monitor (Tools → Serial Monitor)
   - Set baud rate to **115200**
   - You should see:
     ```
     [ESP-NOW] Control send failed (no ACK from blimp)  (normal at first)
     ```
   - This is expected output—it means the base station is trying to talk to the blimp, but the blimp isn't powered on yet.

**Now both boards have firmware loaded!** The base station is waiting to relay commands, and the blimp is waiting for commands.

### Step 7: Calibrate Camera Color Mask (Highly Recommended)

**Why:** The blimp needs to know what color to track. Different target colors (red, green, blue, etc.) and different lighting conditions require different color thresholds. This step lets you tune the threshold interactively before flying.

**What you'll do:** Flash a special calibration firmware to the blimp, run a PC tool that streams live camera images, and adjust color sliders until your target color is correctly detected.

**Step 7a: Flash Calibration Firmware**

1. **Disconnect the base station board** (unplug it)
2. **Connect the blimp board** to USB (if not already)
3. **In Arduino IDE:**
   - File → Open → `examples/calibrate/calibrate.ino`
   - Tools → Board → "ESP32-S3 Dev Module" (blimp board)
   - Tools → Port → The blimp's port
   - Click Upload (Ctrl+U)
   - Wait for "Upload complete"

**Step 7b: Run the Calibration Tool**

1. **Keep the blimp board connected via USB**

2. **Open Terminal and navigate to the project folder:**
   ```bash
   cd "/Users/patrickmulikuza/Desktop/My projects/Swarm Robotics Club/ESP-FLY-BLIMP-WITH-CAM"
   ```

3. **Run the calibration script:**
   ```bash
   python3 examples/calibrate/calibrate.py
   ```
   
   **If you get an error about missing libraries:**
   ```bash
   pip3 install opencv-python
   ```
   Then run the script again.

4. **A pygame window opens** showing a live camera feed. Point your target color at the camera in good lighting.

5. **Adjust the color thresholds using your keyboard:**
   - **`1` / `Q`**: Decrease / increase L_min (lightness lower bound)
   - **`2` / `W`**: Decrease / increase L_max (lightness upper bound)
   - **`3` / `E`**: Decrease / increase A_min (green-red lower bound)
   - **`4` / `R`**: Decrease / increase A_max (green-red upper bound)
   - **`5` / `T`**: Decrease / increase B_min (blue-yellow lower bound)
   - **`6` / `Y`**: Decrease / increase B_max (blue-yellow upper bound)

6. **Goal:** Adjust sliders until the **white overlay** on the camera image **exactly covers your target color** and nothing else.
   - White = pixels matching the color threshold (will be tracked)
   - Black = pixels not matching (will be ignored)
   - If you see white on unwanted objects, tighten the threshold
   - If your target has black spots, loosen the threshold

7. **Once calibration is complete,** look at the Terminal output. You should see a line like:
   ```
   LAB Thresholds -> L:[20, 60] A:[10, 50] B:[1, 30]
   C++ Struct Copy: {20, 60, 10, 50, 1, 30}
   ```

8. **Copy the C++ struct** (the 6 numbers in curly braces). You'll paste this into the firmware next.

**Step 7c: Update the Firmware with New Thresholds**

1. **Open `src/Vision.h`** in your text editor
2. **Go to line 93:**
   ```cpp
   static constexpr LabThreshold THRESHOLD_BLIMP = {20, 60, 10, 50, 1, 30};
   ```
3. **Replace the 6 numbers with your calibrated values** (from the Terminal output):
   - Example: If calibration gave you `{15, 65, 5, 55, 0, 35}`, change it to:
     ```cpp
     static constexpr LabThreshold THRESHOLD_BLIMP = {15, 65, 5, 55, 0, 35};
     ```
4. **Save the file** (Ctrl+S)

**Step 7d: Re-flash the Flight Firmware**

1. **In Arduino IDE:**
   - File → Open → `examples/blimp/blimp.ino` (back to the main flight firmware)
   - Tools → Board → "ESP32-S3 Dev Module" (blimp board)
   - Tools → Port → The blimp's port
   - Click Upload (Ctrl+U)
   - Wait for "Upload complete"

2. **Open Serial Monitor** and verify you see the normal flight telemetry:
   ```
   [MODE] MANUAL | [STATE] MANUAL | [MOTORS] M1: 0 | M2: 0 | M3: 0 | M4: 0
   ```

**Calibration complete!** The blimp now knows what color to track.

**Note:** If lighting changes significantly (e.g., you fly outdoors), you may need to recalibrate. For robustness, try to fly in consistent lighting or choose a very colorful target (e.g., bright neon orange).

### Step 8: Test Communications (Before First Flight)

This is a critical test to verify that all three layers (PC ↔ Base Station ↔ Blimp) are talking to each other before you power up the motors.

**Step 8a: Connect Everything**

1. **Power up the blimp board:**
   - Connect the battery to the blimp ESP32 board
   - Do **NOT** attach propellers yet (safety first!)
   - The board should light up (LED on board, or lights in the camera/sensors)

2. **Connect the base station board to your Mac via USB:**
   - Use the same USB cable as before
   - Verify it appears in Tools → Port in Arduino IDE

3. **Open a terminal on your Mac** (Cmd+Space, type "Terminal")

4. **Navigate to the project folder:**
   ```bash
   cd "/Users/patrickmulikuza/Desktop/My projects/Swarm Robotics Club/ESP-FLY-BLIMP-WITH-CAM"
   ```

5. **Run the ground control software:**
   ```bash
   python base_station.py
   ```

**Step 8b: Verify Telemetry Output**

You should see output starting to print in the Terminal:

```
Connected to Base Station on /dev/tty.usbmodem14201
Control & Benchmark Active
Controls: Hold 'W' (M1+M2=25) | 'A' (+M1=25) | 'D' (+M2=25) | 'Q' (M3=25) | 'E' (M4=25)
Press 'M' to toggle MANUAL <-> AUTONOMOUS (yaw-only) mode
NOTE: click into the small 'Base Station Controls' window for keyboard input to register
Xbox controller: Left stick = forward/steer | Right stick Y = up/down | 'A' = toggle mode

[TELEMETRY] Motors: [0, 20, 0, 0] || Vision: CX:  0 CY:  0 W:  0 H:  0 Px:    0 || IMU: AX: -0.1 AY: -0.2 AZ: -9.8 TZ: -0.0 || Yaw Error:  0.0deg || Batt: 4.15V  || State: MANUAL
[COMMAND] Mode: MANUAL                || Motors: [0, 20, 0, 0]
[LATENCY] Delta:   10.2ms | Avg:   10.5ms | Rate: 95.2 FPS | Queue: 0B
```

**What this means:**
- **Motors [0, 20, 0, 0]:** Motors M2 (vertical) is at 20% power; others are off. This is the idle "hover" power.
- **Vision CX: 0 CY: 0 W: 0 H: 0:** No colored target detected (normal if there's nothing in front of the camera)
- **IMU AX/AY/AZ:** Acceleration readings (AZ ≈ -9.8 is Earth's gravity, normal)
- **Batt: 4.15V:** Battery voltage (good if between 3.5–4.2V for 1S LiPo)
- **State: MANUAL:** Blimp is in manual control mode
- **Rate: 95.2 FPS:** Telemetry is arriving at ~95 frames per second (excellent)

**If you see this output, SUCCESS!** ✅ The wireless link is working.

**Step 8c: Test Keyboard Input (Optional)**

1. **Click the pygame window** titled "Base Station Controls" to give it focus
2. **Press 'W'** on your keyboard
3. **Check the Terminal output** for the next line
4. You should see:
   ```
   [COMMAND] Mode: MANUAL                || Motors: [50, 20, 0, 50]
   ```
   (Motors M1 and M4 increased by 50)

If the motors changed, keyboard input is working! ✅

**Step 8d: Test Mode Toggle (Optional)**

1. **Press 'M'** to toggle to autonomous mode
2. **Check the output:**
   ```
   [COMMAND] Mode: AUTONOMOUS (yaw-only) || Motors: [0, 0, 0, 0]
   ```
3. **Press 'M' again** to toggle back to manual mode

If mode changes, the toggle is working! ✅

**Step 8e: Stop the Test**

1. **Press Ctrl+C** in the Terminal to stop `base_station.py`
2. You should see:
   ```
   --- Benchmark Summary ---
   Total Frames Received : XXX
   Total Test Duration   : XX.XX s
   Average Frame Delta   : XX.XX ms
   Min / Max Delta Jitter: X.XX ms / XX.XX ms
   Average Throughput    : XX.X FPS
   Exiting...
   ```
3. **Disconnect the base station** from USB
4. **Disconnect the battery** from the blimp board

**Troubleshooting:** If telemetry doesn't appear, see the [Troubleshooting](#troubleshooting) section below.

---

## ✈️ Ready to Fly!

If you've completed all 8 steps and telemetry is flowing, you're ready for your first flight! See the [Usage](#usage) section for how to fly manually and autonomously.

---

## Usage

### Flying Manually

1. **Start the software:**
   ```bash
   python base_station.py
   ```
   The program opens a small pygame window and begins printing status to the terminal.

2. **Click into the pygame window** to give it keyboard focus.

3. **Control the blimp using keyboard:**
   - **W**: Forward (increases M1 and M4)
   - **A**: Turn left (increases M4)
   - **D**: Turn right (increases M1)
   - **Q**: Yaw counter-clockwise (increases M3, vertical motor)
   - **E**: Yaw clockwise (increases M2, vertical motor)
   - **M**: Toggle between MANUAL and AUTONOMOUS modes
   - **Ctrl+C**: Stop and shut down (sends zero-thrust commands)

4. **Alternatively, use an Xbox controller:**
   - **Left stick Y:** Forward / backward thrust
   - **Left stick X:** Left / right steering
   - **Right stick Y:** Up / down thrust
   - **A button:** Toggle mode
   - Program auto-detects controller on startup

5. **Observe live telemetry:**
   - Terminal displays motor outputs, camera blob position, IMU data, battery voltage, flight state, and frame latency
   - Status updates ~20 times per second (limited by control loop rate)

6. **Safety:**
   - If the wireless link is lost for >1 second, motors are automatically forced to zero (failsafe)
   - To manually stop, press Ctrl+C on the PC (sends zero thrust and exits)
   - Always keep a clear flight area (no obstacles, people, or power lines within 10 meters)

### Flying Autonomously

1. **Start the software** (as above)

2. **Switch to AUTONOMOUS mode by pressing M**

3. **Observe the flight state in telemetry:**
   - **MANUAL:** Blimp responds to keyboard/controller
   - **TRACKING:** Blimp sees a target and is adjusting to center it
   - **TURNING:** Blimp has detected target is close; executing waypoint turn
   - **SEARCHING:** No target visible (search pattern commented out, so this may not happen)

4. **How autonomous mode works:**
   - Blimp camera continuously scans for objects matching the color threshold
   - When a blob is detected, blimp calculates its offset from the frame center
   - Proportional control adjusts motors to center the blob
   - When blob area exceeds 29,500 pixels (debounced over 5 frames), blimp initiates a waypoint turn
   - During the turn, the blimp uses gyro integration to rotate to the next heading in `WAYPOINT_LIST` (currently π/2 radians = 90° four times)
   - Once rotation completes, blimp returns to tracking (or searching if target is lost)

5. **Tuning autonomous behavior:**
   - If yaw tracking overshoots or oscillates, reduce `YAW_GAIN_PER_DEG` in `StateMachine.h`
   - If yaw tracking is sluggish, increase the gain
   - If pitch (up/down) overshoots, adjust `PITCH_GAIN_PER_DEG`
   - If turns are jerky or don't settle, adjust `TURN_KP` and `TURN_KD`
   - If the blimp initiates turns too early/late, adjust `TURNING_AREA` or `CLOSE_ENOUGH_FRAME_CONFIRM`

### Post-Flight Analysis

1. **Flight log:** After each run, `flight.log` is updated with timestamped telemetry
2. **View the log:** Open `flight.log` in any text editor to see raw data
3. **Replay with dashboard:** `python blimp_dashboard.py flight.log` (if `blimp_dashboard.py` is fully implemented)

---

## Technical Details

### Wireless Protocol (ESP-NOW)

**Packet structures** (fixed-size binary, no framing at ESP-NOW level):

```cpp
// Blimp → Base Station (every loop iteration, ~100+ Hz)
typedef struct __attribute__((packed)) {
  // Vision (from Vision.cpp)
  uint16_t cx, cy;      // Blob center (pixels)
  uint16_t w, h;        // Blob bounding box (pixels)
  uint32_t pixels;      // Blob pixel count
  
  // IMU (from IMU.cpp)
  float ax, ay, az;     // Acceleration (m/s²)
  float tz;             // Gyro Z (rotation rate, rad/s)
  
  // Motors (actual outputs)
  int16_t m1, m2, m3, m4;  // Motor PWM values (0–255)
  
  // State
  float yawError;       // Yaw error from blob center (degrees)
  float battVoltage;    // Battery voltage (volts)
  uint8_t state;        // Flight state (MANUAL/TRACKING/TURNING/SEARCHING)
} TelemetryPacket;      // ~60 bytes total

// Base Station → Blimp (on demand, ~20 Hz from PC)
typedef struct __attribute__((packed)) {
  int16_t motors[4];    // Commanded motor values (0–255)
  uint8_t mode;         // Control mode (MANUAL or AUTONOMOUS)
} ControlPacket;        // 9 bytes total
```

**Protocol characteristics:**
- **Frequency:** 2.4 GHz (ISM band, same as WiFi, Bluetooth)
- **Range:** Typically 100–200 meters line-of-sight (varies with environment, antenna, interference)
- **Latency:** Sub-millisecond over short distances; variable on longer distances
- **Bandwidth:** 1–6 Mbps (varies with data rate setting)
- **Reliability:** Automatic ACK at link layer; no retry if lost
- **Encryption:** None (disabled; suitable for hobby/research, not security-critical)
- **Topology:** Point-to-point only (blimp ↔ base station)

### Serial Protocol (USB)

**Framing structure** (base station ↔ PC):

```
Telemetry (blimp → PC):
┌─────────────┬─────────────┬──────────┐
│   Header    │  Payload    │  Footer  │
│ 0x00AA55FF  │  (45 bytes) │  0xEEFF  │
│  (4 bytes)  │             │ (2 bytes)│
└─────────────┴─────────────┴──────────┘
Total: 51 bytes per telemetry frame

Control (PC → blimp):
┌─────────────┬─────────┐
│   Header    │ Payload │
│ 0x00BB66FF  │ (9 bytes)
│  (4 bytes)  │         │
└─────────────┴─────────┘
Total: 13 bytes per control frame
```

**Protocol characteristics:**
- **Baud rate:** 115,200 bits/second (8N1)
- **Interface:** USB virtual COM port (CDC, appears as /dev/ttyUSB*, COM*, or /dev/tty.usbmodem*)
- **Framing markers:** Fixed headers and footers allow the PC to resynchronize if a byte is corrupted
- **Payload:** Binary structs (not human-readable)

### Motor Control

**PWM signal generation:**

Motors are driven using `analogWrite(gpio, value)` where `value` ranges from 0 to 255:
- 0: Motor off
- 127: ~50% duty cycle (50% speed)
- 255: 100% duty cycle (full speed)

**Motor mapping:**

```
┌─────────────────────────────────────┐
│   Diamond Configuration             │
│                                     │
│    Front                            │
│  M1 (CCW) ← → M4 (CW)              │
│     ↑           ↑                   │
│   Left        Right                 │
│     ↓           ↓                   │
│  M2 (CCW) ← → M3 (CW)              │
│    Rear                             │
└─────────────────────────────────────┘

Motor directions:
M1 (GPIO 7):  Front-left propeller   (Counter-clockwise)
M2 (GPIO 4):  Rear-left propeller    (Counter-clockwise, vertical thrust)
M3 (GPIO 3):  Rear-right propeller   (Clockwise, opposite M2)
M4 (GPIO 1):  Front-right propeller  (Clockwise)

Degrees of freedom:
Forward/backward:  M1 + M4 (front motors together)
Up/down:           M2 - M3 (rear motors opposite)
Yaw rotation:      M1 - M4 (front motors opposite) + gyro damping
```

**Motor clamping:**

All motor values are constrained to [0, 255] after control logic computes them:
```cpp
m1 = constrain(m1, 0, MOTOR_MAX);  // MOTOR_MAX = 255
m2 = constrain(m2, 0, MOTOR_MAX);
m3 = constrain(m3, 0, MOTOR_MAX);
m4 = constrain(m4, 0, MOTOR_MAX);
```

### Control Modes

#### Manual Mode (MODE_MANUAL = 0)

The blimp directly executes motor commands from the PC:
```cpp
m1 = incomingControl.motors[0] - STRAIGHT_KD * iData.tz;  // Apply gyro damping
m2 = incomingControl.motors[1];
m3 = incomingControl.motors[2];
m4 = incomingControl.motors[3] + STRAIGHT_KD * iData.tz;  // Apply gyro damping
```

**Gyro damping** (`STRAIGHT_KD = 25`): Subtracts a damping term proportional to the gyro yaw rotation rate. This prevents the blimp from spinning uncontrollably due to wind, motor imbalances, or propeller asymmetries.

#### Autonomous Mode (MODE_AUTONOMOUS = 1)

The blimp runs the `StateMachine::update()` logic, which computes motor commands based on vision and IMU data (see State Machine section above).

### Failsafe Behavior

If the blimp does not receive a control packet for longer than `CONTROL_TIMEOUT_MS` (1000 ms):

1. Set the `stale` flag
2. Force all motor outputs to zero: `m1 = m2 = m3 = m4 = 0`
3. Motors are driven to zero via `analogWrite()`
4. Blimp immediately loses all thrust and begins gliding/descending

**Rationale:** A lost wireless link is a critical failure. Automatic motor shutdown is safer than continuing on stale commands.

### Color Thresholding (Vision System)

The camera system uses **LAB color space** (an alternative to RGB) for robust blob detection:

- **L (Lightness):** 0–100, represents brightness independent of color
- **A (Green–Red axis):** -128 to +127, negative is green, positive is red
- **B (Blue–Yellow axis):** -128 to +127, negative is blue, positive is yellow

**Why LAB?** Lighting changes affect L, but not A and B. By thresholding on A and B, the system is more robust to shadows and varying ambient light.

**Tuning process:**
1. Print your target color on paper or use a colored object
2. Run `calibrate.py` with `calibrate.ino` firmware
3. Adjust L_min, L_max, A_min, A_max, B_min, B_max until the mask (white overlay) correctly highlights your target
4. Copy the resulting struct into `Vision.h` as `THRESHOLD_BLIMP`

**Default threshold** (in `Vision.h` line 93):
```cpp
static constexpr LabThreshold THRESHOLD_BLIMP = {20, 60, 10, 50, 1, 30};
// L: 20–60  (medium brightness)
// A: 10–50  (reddish)
// B: 1–30   (slightly yellow)
```
This detects a **reddish-orange** colored target. Your target color may differ; calibration is essential.

### Battery Voltage Monitoring

**Hardware setup:**
```
Battery (Vbat, ~5V)
    │
    ├─ 10 kΩ resistor ─┬─ 10 kΩ resistor ─ GND
                      │
                     GPIO 2 (ADC input)
                      
    Voltage at GPIO 2 = Vbat / 2  (approximately)
```

**Software formula:**
```cpp
float adcVoltage = (float)rawADC / 4095.0 * 3.3;  // 12-bit ADC, 0–3.3V range
float battVoltage = adcVoltage * 2.0 * calibrationFactor;  // Undo the 2:1 divider
```

**Low-battery threshold:** 3.3V (typical for 1S LiPo storage-safe voltage). At this point, stop flying and recharge immediately to avoid cell damage.

---

## Development & Contribution

### Building from Source

#### Compiling Firmware

```bash
# Using Arduino IDE
# 1. Open examples/blimp/blimp.ino
# 2. Tools → Board → ESP32-S3 Dev Module (or your variant)
# 3. Tools → Port → Select USB port
# 4. Sketch → Verify (Ctrl+R) to compile without uploading
# 5. Sketch → Upload (Ctrl+U) to compile and upload

# Using Arduino CLI (if installed)
arduino-cli compile --fqbn esp32:esp32:esp32-s3 examples/blimp/blimp.ino
```

#### Running Ground Control

```bash
python base_station.py
```

### Code Organization & Conventions

**C++ Firmware:**
- Header files (`.h`): Class definitions, constants, data structures
- Source files (`.cpp`): Implementations
- Naming: CamelCase for classes, snake_case for functions/variables
- Constants: ALL_CAPS
- Prefix include guards: `#ifndef CLASS_H`, `#define CLASS_H`, etc.

**Python Ground Control:**
- snake_case for functions and variables
- ALL_CAPS for constants
- Comments above complex logic
- Thread-safe shared data protected by locks

**Arduino Sketches (`.ino`):**
- Minimal logic; mostly calls to library functions
- Global state (volatile for ISR-modified variables)
- `setup()`: Initialization only
- `loop()`: Main real-time loop

### Key Design Decisions & Tradeoffs

| Decision | Rationale | Tradeoff |
|----------|-----------|----------|
| **Fixed-size binary packets** | Deterministic overhead; fast parsing | No extensibility without version bump |
| **ESP-NOW over WiFi** | Lower latency, simpler peer discovery | No internet connectivity, limited range (~200m vs. WiFi's variable range) |
| **LAB color space** | Robust to lighting changes | Requires calibration for each target color |
| **Proportional-only control** | Simple, easy to tune | No integral action → steady-state error possible in tracking |
| **Blob area for waypoint trigger** | Fast, vision-based (no separate range sensor) | Depends on target size; requires calibration |
| **Gyro integration for turns** | Precise rotation without external compass | Gyro drift accumulates over long turns (mitigated by gyro bias handling) |
| **1-second failsafe timeout** | Safe; motors stop quickly if link lost | Risk of brief loss of control if brief interference spike |
| **Separate relay board** | Clean architecture; PC doesn't need custom ESP-NOW driver | Extra hardware; two boards to manage |
| **Terminal-based telemetry display** | Lightweight; works over SSH | Less polished than GUI; harder to parse by eye |

### Future Work & Known Limitations

**Known limitations:**
- **No integral or derivative control:** State machine uses only proportional gains. Adding PI(D) control could improve steady-state tracking and reduce overshoot.
- **No compass:** The blimp relies on gyro integration for heading, which drifts over time. An external compass (e.g., HMC5883L) could provide absolute heading.
- **No altitude sensor:** The blimp has no barometer or rangefinder. Altitude is controlled indirectly via motor thrust; hard to maintain stable height without feedback.
- **Search pattern incomplete:** The wiggle-search logic (commented out) is not fully implemented. The blimp will not actively search for a lost target.
- **No obstacle avoidance:** The blimp relies on the operator to avoid obstacles. No lidar, sonar, or other distance sensors.
- **Single target only:** The vision system tracks one blob per frame. Multiple targets or humans in the frame may cause jitter.
- **LAB threshold tuning manual:** Color calibration requires manual adjustment for each lighting condition.

**Potential enhancements:**
1. **Add a compass** for absolute heading reference
2. **Implement search pattern** (wiggle, spiral, or grid search)
3. **Add PID control** for smoother tracking
4. **Implement obstacle detection** (ultrasonic or time-of-flight sensor)
5. **Add altitude hold** (barometer + altitude controller)
6. **Improve telemetry display** (web-based dashboard or improved GUI)
7. **Add data logging to onboard storage** (SD card for when USB is not available)
8. **Implement swarm capabilities** (multiple blimps coordinating)

---

## Troubleshooting

### No Telemetry Received

**Symptom:** Running `base_station.py` but seeing no telemetry lines, only "Control & Benchmark Active" and initial debug output.

**Diagnosis:**
1. **Check MAC addresses:** 
   - Blimp firmware should have the base station's MAC in `baseStationAddress[]`
   - Base station firmware should have the blimp's MAC in `blimpAddress[]`
   - Run the MAC-detection sketch (see Installation Step 2) to verify actual addresses

2. **Check wireless power:**
   - Is the blimp board powered on? (LED should be lit if camera is initialized)
   - Are both boards powered? Base station must be on to relay telemetry

3. **Check serial connection:**
   - Is the base station connected to the PC via USB?
   - `ls /dev/tty.usb*` (macOS) or `COM` device list (Windows) should show the port
   - Try opening the port in a serial terminal at 115,200 baud to verify it's working

4. **Check serial port in code:**
   - Confirm `base_station.py` has the correct `SERIAL_PORT` (line 13)

5. **Re-flash firmware:**
   - Sometimes the upload is incomplete. Try flashing again.
   - Ensure you're uploading to the correct board (check Tools → Board and Tools → Port)

### Motors Not Responding to Keyboard

**Symptom:** Running `base_station.py`, telemetry appears, but pressing W/A/D/Q/E doesn't change motor values.

**Diagnosis:**
1. **Check pygame window focus:**
   - Click into the small pygame window titled "Base Station Controls"
   - Keyboard events only register when the window has focus

2. **Check mode:**
   - Confirm you're in MANUAL mode (press M and observe the status display)
   - In AUTONOMOUS mode, keyboard is ignored (state machine controls motors)

3. **Check key mapping:**
   - Verify that `base_station.py` has the correct key mappings (lines 69–76)
   - If sticking with a different keyboard layout, add keys to `KEY_MAP`

4. **Check motor values are non-zero:**
   - Even if motors don't spin, telemetry should show non-zero motor values
   - If telemetry shows all zeros, the firmware may not be receiving control packets

### Camera Not Detecting Target

**Symptom:** Running blimp firmware, telemetry shows `Vision: CX: 0 CY: 0 W: 0 H: 0 Px: 0` (no blob detected).

**Diagnosis:**
1. **Check lighting:**
   - Camera needs reasonable ambient light (indoors under normal lighting is fine, but dark or strobe lighting confuses the sensor)
   - Point the camera toward your target in good lighting

2. **Check color threshold:**
   - Run `calibrate.py` with `calibrate.ino` to verify the LAB threshold
   - If calibrate.py also shows no mask, the threshold is wrong for your target color
   - Adjust and re-calibrate

3. **Check target object:**
   - Target should be a solid color (or mostly solid)
   - Reflective or patterned surfaces may not threshold correctly
   - Try a printed color chip or solid-colored paper

4. **Check camera initialization:**
   - Look at the blimp's Serial Monitor (over USB)
   - Errors during `Vision::setup()` would be logged
   - If LED is not lit, camera may have failed to initialize (check wiring)

### Blimp Spirals or Oscillates During Flight

**Symptom:** Blimp takes off but immediately starts spinning or jerking erratically.

**Diagnosis:**
1. **Check propeller directions:**
   - Verify that propellers are turning in the correct direction (see Motor Configuration section)
   - Wrong propeller direction causes uncontrollable yaw
   - Swap a propeller or reverse the motor direction

2. **Check gyro damping gain:**
   - If the blimp is spinning wildly, increase `STRAIGHT_KD` in `blimp.ino` (line 47)
   - Start with STRAIGHT_KD = 50 and increase until stabilized

3. **Check motor balance:**
   - If one motor is weaker than others, the blimp will drift
   - Manually spin each motor on the bench; they should all spin at roughly the same speed for the same PWM value
   - Replace motor if one is damaged

4. **Check for wind:**
   - Even indoors, air currents can destabilize the blimp
   - Fly in a calm area or reduce altitude to test stability

### Autonomous Mode Not Entering STATE_TURNING

**Symptom:** Blimp is in AUTONOMOUS mode, STATE_TRACKING is reported, but the blimp never transitions to STATE_TURNING even though the target is very close.

**Diagnosis:**
1. **Check blob area threshold:**
   - Telemetry shows `Px: XXXXX` (pixel count)
   - STATE_TURNING is triggered when `Px > TURNING_AREA` (29,500)
   - Is your target large enough? If not, move closer or use a larger target

2. **Check debouncing:**
   - STATE_TURNING requires 5 consecutive frames where `Px > TURNING_AREA`
   - Blob detection might be noisy (target flickers in/out of threshold)
   - Increase `CLOSE_ENOUGH_FRAME_CONFIRM` in `StateMachine.h` for more aggressive debouncing, or decrease `TURNING_AREA` to trigger sooner

3. **Check color threshold:**
   - If blob is not detected reliably, the state machine never sees the large target
   - Re-run calibration to ensure threshold is correct

### Battery Voltage Shows 0.00V

**Symptom:** Telemetry shows "Batt: 0.00V" even though battery is plugged in and blimp is powered.

**Diagnosis:**
1. **Check battery voltage divider wiring:**
   - Verify that Vbat connects to the 10K resistor divider
   - Divider output should go to GPIO 2
   - Check for loose connections or solder joints

2. **Check ADC pin:**
   - GPIO 2 is the ADC input. If different GPIO is used, update `BatteryMonitor` constructor call in `blimp.ino`

3. **Check battery voltage:**
   - Measure the battery voltage with a multimeter
   - If battery is dead (< 3.0V), it won't show up correctly
   - Recharge and try again

4. **Re-calibration:**
   - If divider resistors are non-standard, you may need to adjust the calibration factor
   - See `BatteryMonitor::setCalibrationFactor()` in `src/BatteryMonitor.h`

### Wireless Link Keeps Timing Out

**Symptom:** Telemetry appears briefly, then motors zero out (failsafe triggers every few seconds).

**Diagnosis:**
1. **Check ESP-NOW channel:**
   - Both blimp and base station should be on channel 1 (hardcoded in firmware)
   - If you're in an area with heavy 2.4 GHz interference (WiFi networks, microwaves, Bluetooth), the link may drop
   - Try moving to a different location or time

2. **Check antenna placement:**
   - ESP32 antennas are printed on the PCB. Avoid blocking or placing near metal
   - If possible, position boards with antennas facing each other and away from metal surfaces

3. **Check power supply:**
   - If the blimp board's power supply is noisy, the radio may drop packets
   - Try a different battery or add a capacitor across the power pins

4. **Check serial connection:**
   - Base station must successfully relay packets from PC to blimp
   - If base station's USB connection is loose or the serial port is flaky, commands won't reach the blimp
   - Reconnect USB cable or try a different USB port

### PC Serial Port Blocked or Not Found

**Symptom:** `base_station.py` crashes with "Failed to open serial port" or `FileNotFoundError`.

**Diagnosis:**
1. **Find the correct port:**
   - Windows: Device Manager → Ports (COM & LPT)
   - macOS: `ls /dev/tty.usb* /dev/tty.usbmodem*`
   - Linux: `ls /dev/ttyUSB* /dev/ttyACM*`

2. **Update port in code:**
   - Edit `base_station.py` line 13: `SERIAL_PORT = "YOUR_PORT_HERE"`

3. **Check for conflicting processes:**
   - Arduino IDE, another instance of `base_station.py`, or other serial monitor may have the port open
   - Close all other serial applications and try again

4. **Test with a serial monitor:**
   - Arduino IDE: Tools → Serial Monitor
   - Or third-party: PuTTY (Windows), minicom (Linux), screen (macOS)
   - Connect at 115,200 baud and verify you can read/write data

---

## Safety & Legal

### Safety Warnings

**Propeller & Motor Safety:**
- Brushed DC motors spin propellers at high speed (potentially >5000 RPM depending on motor spec)
- **Never operate the blimp with hands, hair, or loose clothing near spinning propellers**
- Propellers can cause cuts and bruises
- Always remove propellers before working on motors
- Test motors in a protected enclosure before full assembly

**Battery Safety:**
- 1S LiPo batteries are rechargeable but require care
- **Never short the battery terminals** (causes fire/explosion)
- **Never over-discharge** (voltage < 3.0V damages cells permanently)
- Charge and store in a fireproof container or LiPo charging bag
- Monitor charging: a working charger should show a "fully charged" indicator after 30–60 minutes
- If the battery puffs up or shows signs of damage, dispose of it safely (do not throw in trash)

**Autonomous Flight Safety:**
- In autonomous mode, the blimp operates without direct human control
- **Ensure the flight area is clear of obstacles, people, power lines, and hazards**
- Do not fly indoors in a cluttered space
- Do not fly near open flames, flammable materials, or high-traffic areas
- Always have a way to immediately shut down the system (e.g., remove battery)
- If the blimp behaves unexpectedly, switch to manual mode or trigger failsafe by stopping control packet transmission

**Wireless Communication:**
- ESP-NOW is unencrypted and operates on the open 2.4 GHz band
- Any ESP32 within range can potentially intercept or jam communications
- **Do not use this system for any safety-critical application** (life support, medical devices, etc.)
- For hobby and research use only

### Legal Considerations

- **Check local regulations:** Many regions regulate unmanned aerial vehicles (UAVs). Consult your local aviation authority before flying.
- **Liability:** You are responsible for any damage or injury caused by the blimp. Fly responsibly.
- **Intellectual Property:** This project uses open-source libraries (Adafruit, Espressif). Respect their licenses.
- **Interference:** Do not intentionally jam or interfere with 2.4 GHz communications. Unintentional interference may affect nearby WiFi or Bluetooth devices.

### Recommended Safety Checklist

Before every flight:

- [ ] Check propellers for damage (cracks, bends, warping)
- [ ] Check motor connections (no loose wires)
- [ ] Check battery voltage (should be 3.7–4.2V for 1S LiPo)
- [ ] Check that failsafe works (stop control packets → motors should zero within 1 second)
- [ ] Test wireless link (confirm telemetry is received)
- [ ] Verify flight area is clear (10+ meter radius)
- [ ] Confirm blimp firmware is up to date
- [ ] Confirm color threshold is calibrated (if using autonomous mode)

---

## References & Resources

- **Espressif ESP32 Documentation:** https://docs.espressif.com/projects/esp-idf/
- **Arduino ESP32 Core:** https://github.com/espressif/arduino-esp32
- **Adafruit MPU6050 Library:** https://github.com/adafruit/Adafruit_MPU6050
- **pygame Documentation:** https://www.pygame.org/docs/
- **pyserial Documentation:** https://pyserial.readthedocs.io/
- **Full CAD Model (Onshape):** https://cad.onshape.com/documents/6abb47ea8df48ed88ff41eff/w/e55858d9c5f248cb883d609c/e/1d23eafa7f8f630fb687ec6b
- **Original Repository:** [GitHub link, if applicable]

---

## License

[Specify license here, e.g., MIT, GPL, etc.]

---

## Contributing

Contributions are welcome! Please:

1. **Fork the repository** and create a feature branch
2. **Test your changes** before submitting a pull request
3. **Document your changes** in commit messages and comments
4. **Follow the code conventions** outlined in the Development section
5. **Include safety warnings** if your changes affect hardware interaction

---

## Authors & Acknowledgments

- **Swarm Robotics Club:** Project initiation and design
- **Contributors:** [List any contributors]

---

## Questions or Issues?

Please open an issue on GitHub or contact the project maintainers. See CONTRIBUTING.md for more information.

---

**Last updated:** 2025-09-18  
**Status:** Active Development
