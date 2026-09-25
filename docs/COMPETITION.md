# LARC 2026 International Airship Racing

Lehigh's autonomous robotic blimp is competing in the **International Airship Racing (IAR)** category of the **Latin American Robotics Competition (LARC) 2026**.

---

## Competition Overview

### Event Details

- **Competition:** Latin American Robotics Competition (LARC) 2026
- **Category:** International Airship Racing (IAR)
- **Dates:** November 4–6, 2026
- **Location:** Universidad Militar Nueva Granada, Bogotá, Colombia
- **Organizers:** [mecatronica.umng.edu.co](https://mecatronica.umng.edu.co/index.html/)
- **Official Rulebook:** [IAR_LARC2026.pdf](images/IAR_LARC2026.pdf)

### Registration Deadlines

| Milestone | Date |
|-----------|------|
| Team pre-registration | September 14, 2026 |
| Early registration | September 28, 2026 |
| Regular registration | October 5, 2026 |
| Team Description Paper | October 12, 2026 |
| Competition begins | November 4, 2026 |

---

## IAR Category Design Philosophy

The International Airship Racing category presents a unique set of constraints that drive fundamental design decisions across mechanical, electrical, and algorithmic systems:

### Core Challenges

**Limited Payload Capacity**
- Lighter-than-air vehicles are constrained by buoyancy margins
- Every gram of electronics, sensors, and structure subtracts from usable lift
- Tight power budgets mean careful choice of microcontrollers, motors, and sensors
- Thermal management is secondary to mass efficiency

**Severe Sensing Constraints**
- No rangefinders, lidar, or external positioning systems allowed (typically)
- Vision systems must operate on extremely limited memory and processing power
- IMU gyroscope drift accumulates over flight duration; no external compass reference
- Battery voltage monitoring is critical; no fuel gauge precision

**Difficult Vehicle Dynamics**
- Buoyant vehicles respond slowly to control inputs
- Air currents in indoor arenas create unpredictable disturbances
- Stability is naturally improved by buoyancy but requires careful mass distribution
- Control authority is limited; aggressive maneuvers may overstress frame

**Repeatability and Reliability**
- Competition flights are short and high-stakes
- Autonomy must work reliably under varied lighting, arena conditions, and mission constraints
- No opportunity to debug or recalibrate mid-competition
- Failsafe behavior is as important as nominal performance

### Design Goals

In response to these challenges, this project prioritizes:

1. **Robust Autonomy** — Vision-based tracking with graceful degradation when targets are lost
2. **Tight Integration** — Hardware, firmware, and ground control designed as one system
3. **Reproducibility** — Complete documentation and modular architecture for iteration
4. **Safety First** — Failsafe timeouts, manual override, and operator control at all times
5. **Extensibility** — Modular firmware allows rapid sensor and algorithm improvements

---

## Historical Context: Defend the Republic

Before competing in LARC IAR 2026, Lehigh's robotics team competed in **Defend the Republic (DTR)**, an autonomous-blimp competition. DTR experience informed key design decisions in this project:

- **Ball capture and manipulation** — Understanding lightweight actuator design
- **Visual perception** — Extensive color-space tuning and target detection
- **Fleet coordination** — Multi-agent communication protocols (ESP-NOW architecture)
- **Autonomous gameplay** — State machines for complex mission behaviors

However, **LARC IAR is the active target for this repository**. Implementation decisions should prioritize current IAR rules and arena specifications, not historical DTR requirements.

---

## Arena Environment

The LARC IAR arena is a large indoor space with:

- Controlled lighting (typically fluorescent or LED)
- Clearly defined flight boundaries and no-fly zones
- Visual target markers (color-coded, position specified in rulebook)
- Obstacle configurations that change between competition rounds

See the official [IAR_LARC2026.pdf](images/IAR_LARC2026.pdf) for complete arena specifications, safety zones, and task descriptions.

---

## System Requirements for IAR

This project's architecture was designed to meet LARC IAR requirements:

### Hardware Compliance

- **Lightweight frame** — PLA 3D-printed housing minimizes mass while protecting components
- **Efficient motors** — Brushed DC motors provide good torque-to-weight ratio
- **Integrated sensors** — Camera and IMU on-board; no external tracking or positioning
- **Wireless communication** — ESP-NOW provides fast, autonomous uplink without WiFi/cellular

### Firmware Capabilities

- **Real-time autonomy** — 100+ Hz control loop with vision, IMU, and motor synthesis
- **Graceful degradation** — Continues in manual mode if autonomous system fails
- **Failsafe timeout** — Automatic motor shutdown if wireless link is lost (1 second timeout)
- **Flight state telemetry** — Complete sensor and actuator visibility for operator

### Ground Control

- **Live telemetry streaming** — Operator sees real-time vision, IMU, motor outputs, and flight state
- **Manual and autonomous modes** — Operator can switch control modes or take over anytime
- **Keyboard and controller input** — Xbox controller support for intuitive flight control
- **Flight logging** — Complete flight data recorded for post-mission analysis

---

## Competition Strategy

### Pre-Competition Preparation

1. **Calibration** — Tune camera color thresholds for competition arena lighting
2. **System verification** — Full end-to-end test of wireless link, telemetry, and failsafe
3. **Flight envelope** — Establish safe operating parameters for propeller speed and battery voltage
4. **Operator training** — Practice manual flight and mode switching under time pressure

### During Competition

1. **Pre-flight checklist** — Verify all systems before takeoff (see README.md)
2. **Manual preflight** — Operator takes manual control, verifies motor response
3. **Autonomous task execution** — Switch to autonomous mode once stability is confirmed
4. **Real-time monitoring** — Operator watches telemetry for anomalies and maintains manual override readiness
5. **Graceful shutdown** — Controlled landing or failsafe activation at mission end

### Post-Competition

- Review flight logs for optimization opportunities
- Analyze autonomous behavior against task goals
- Identify hardware or firmware improvements for next iteration

---

## Technical Reference for IAR

### Competition-Relevant Specifications

**Wireless Communication**
- ESP-NOW 2.4 GHz point-to-point link
- ~100–200 meter range in line-of-sight arena
- Sub-millisecond latency for responsive manual control
- Automatic failsafe (motor shutdown) if link is lost >1 second

**Vision System**
- 320×240 QVGA camera for lightweight operation
- LAB color-space blob detection (robust to arena lighting variations)
- Adaptive ROI tracking to concentrate processing power on target area
- Tunable thresholds for competition-specific target colors

**Autonomous State Machine**
- **MANUAL:** Operator-controlled via keyboard/controller
- **TRACKING:** Target visible; proportional control to center blob in frame
- **TURNING:** Target proximate; waypoint navigation with gyro-based heading control
- **SEARCHING:** Target lost; search logic commented out (operator intervention preferred)

**Failsafe Behavior**
- Triggers after 1000 ms of no control packet received
- Immediately forces all motor PWM to zero
- Operator regains manual control once wireless link re-established
- Log entry recorded for post-flight analysis

### Key Tuning Parameters

All parameters are defined in firmware source files:

**Motor Control** (`blimp.ino`)
- Motor PWM range: 0–255 (fully off to full speed)
- All outputs hardware-constrained to prevent over-current

**Autonomous Gains** (`StateMachine.h`)
- `YAW_GAIN_PER_DEG` — Proportional yaw control sensitivity
- `TURN_KP`, `TURN_KD` — Proportional and derivative gains for waypoint turns
- `STRAIGHT_KD` — Gyro-based damping to reduce oscillation

**Vision Thresholds** (`Vision.h`)
- `THRESHOLD_BLIMP` — LAB color-space ranges for target detection
- `AREA_THRESHOLD_LOCKED` — Minimum blob size when target is proximate
- `AREA_THRESHOLD_SEARCH` — Minimum blob size when searching

All tuning can be performed via calibration tools before competition. See README.md for full calibration workflow.

---

## Resources

### Official Documents

- [Full IAR Rulebook & Competition Guide](images/IAR_LARC2026.pdf) — Read this before competition
- [LARC/LARS Official Website](https://mecatronica.umng.edu.co/index.html/) — Registration, event updates, announcements

### Project Documentation

- [README.md](../README.md) — Complete system documentation, setup, and usage
- [Full CAD Model (Onshape)](https://cad.onshape.com/documents/6abb47ea8df48ed88ff41eff/w/e55858d9c5f248cb883d609c/e/1d23eafa7f8f630fb687ec6b) — 3D frame and component design

### Related Research

- ESP32 Microcontroller Architecture and I/O
- LAB Color Space and Image Processing
- Proportional-Integral-Derivative (PID) Control
- Quadrotor Dynamics and Autonomous Flight

---

## Common Questions

**Q: What is the maximum flight time?**
A: Depends on battery capacity, motor load, and arena conditions. Typical flights last 5–15 minutes on a fresh 500–1000 mAh battery.

**Q: Can I fly outdoors?**
A: This system is designed for indoor arena flight. Outdoor operation would require additional sensors (GPS, compass) and airframe modifications.

**Q: What if the wireless link is lost during flight?**
A: After 1 second of no control packets, the blimp automatically shuts down all motors (failsafe). It will descend safely due to buoyancy loss.

**Q: How do I improve tracking performance?**
A: Calibrate camera color thresholds for arena lighting, tune autonomy gains in StateMachine.h, and practice operator control.

**Q: Can I add more sensors?**
A: Yes. Firmware is modular; new sensors can be integrated via I²C, SPI, or analog inputs. Be mindful of mass and power budgets.

---

**Last updated:** 2026-09-25  
**Status:** Competition-Ready  
**Next Event:** LARC IAR 2026, November 4–6, Bogotá, Colombia
