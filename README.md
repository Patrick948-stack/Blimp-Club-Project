<p align="center"><img src="docs/images/rev-d-hero.png" width="100%" alt="ESP-FLY Rev D gondola with a gray printed frame, four guarded propellers, blue controller board and red camera board"></p>

<h1 align="center">ESP-FLY</h1>

<p align="center"><b>A small autonomous blimp that finds balloons with a camera and flies into them.</b><br>
Built on the original platform from Lehigh’s Swarm Robotics Club. Frame design study by Patrick Mulikuza.</p>

<p align="center">
<a href="#play-with-it">Play with it</a> ·
<a href="#every-frame-and-its-trade-offs">Versions</a> ·
<a href="#test-results">Test results</a> ·
<a href="#still-needs-work">Needs work</a> ·
<a href="#review-the-code">Code review</a> ·
<a href="#learn-it-in-one-hour-practices">Practices</a> ·
<a href="#open-challenges">Challenges</a> ·
<a href="docs/FIRMWARE_GUIDE.md">Firmware guide</a>
</p>

| 58% less | 1.90 mm | 12.75 g | 0 → 27 of 27 |
|:---:|:---:|:---:|:---:|
| front arm bending than Rev C | smallest rear propeller gap | printed frame and saddle | simulated balloon contacts after a proposed code fix |

> [!IMPORTANT]
> **Rev D is the pilot version: the one to print and test first.** Every number here comes from computer models. Nothing has been printed or flown yet. See [what still needs work](#still-needs-work).

## Play with it

<p align="center"><img src="docs/images/rev-d-orbit.gif" width="800" alt="Rev D gondola turning on a dark background"></p>

The **[interactive page](docs/index.html)** lets you turn Rev B, C and D, take them apart, bend them under load, replay the simulated flights and try three small engineering labs. GitHub shows that file as code, so open it on your own computer:

1. [Open the file page](docs/index.html) and select **Download raw file**.
2. Double-click the downloaded file. It works without internet.

To look at a part right here on GitHub, open the [frame](hardware/rev-d/Rev_D_Frame.stl) or [saddle](hardware/rev-d/Rev_D_Saddle.stl) and drag to turn it.

## Every frame and its trade-offs

![The original parts, Rev B, Rev C and Rev D side by side](docs/images/frame-versions.png)

| | Original | Rev B | Rev C | **Rev D, pilot** |
|---|---|---|---|---|
| **Gains** | Proven club parts, simple to print | One frame, four propeller rings | Much stiffer rear, removable saddle | Stiffer front arms, one-tool screws |
| **Gives up** | Heaviest, rings on the front pair only | Rear bends, tight propeller room | Front arms bend, needs two tools | 0.12 g heavier than Rev C, softer saddle |
| Rear motor bending | Not tested | 0.592 mm | **0.164 mm** | 0.165 mm |
| Front arm bending, pull and lift | Not tested | Not tested | 0.566 mm | **0.240 mm** |
| Saddle bending, uneven load | Not tested | Not tested | **0.280 mm** | 0.312 mm |
| Smallest rear propeller gap | Not measured | 1.00 mm | 1.45 mm | **1.90 mm** |
| Printed weight, from CAD | 13.59 g | 12.76 g | **12.63 g** | 12.75 g |
| Files | [STL and STEP](hardware) | Not in this repository | [Rev C](hardware/rev-c) | [Rev D](hardware/rev-d) |

<details>
<summary><b>What changed in Rev D</b></summary>

![Rev C has flat front arms. Rev D adds a rib under each arm](docs/images/rev-d-ribs.png)

1. **Ribs under the front arms.** Depth stiffens a beam far more than width does, so a narrow strip with a rib beats a wide flat one.
2. **More room for the rear propellers.** The guard post now sits flush with the ring instead of poking inside it.
3. **Nuts that hold themselves.** Each saddle nut sits in a six-sided pocket, so one 1.5 mm key does the job.

[Engineering report](hardware/rev-d/Engineering_Report.md) · [Seven arm designs compared](hardware/rev-d/verification/Trade_Study.csv)

</details>

<details>
<summary><b>What changed in Rev C</b></summary>

![Rendered orbit of the Rev C gondola showing the rear ribs, motor guards, electronics, and saddle](docs/images/rev-c-orbit.gif)

I moved the aft motor bank 3 mm forward, added two ribs to stiffen its load path, widened the clearances around the propellers, and replaced the saddle pins with removable screw hardware.

| Measure | Rev B | Rev C |
|---|---:|---:|
| Rear mount movement under a simulated 0.245 N upward load | 0.592 mm | **0.164 mm** |
| Minimum nominal rotor-to-frame clearance in CAD | 1.00 mm | **1.45 mm** |
| Printed frame and saddle, CAD estimate | 12.76 g | **12.63 g** |

The removable hardware adds about 0.4 g to the estimated assembled dry mass. The minimum clearance in the combined tolerance and deflection screen was 0.383 mm. The 30° organic-support slice used 23.3 g of estimated filament, compared with 53.9 g for Rev C sliced flat with rectilinear supports. [Engineering report](hardware/rev-c/Engineering_Report.md)

- [Structural results](hardware/rev-c/verification/Structural_Cases.csv) — 18 recorded CalculiX cases across mesh, load, and geometry comparisons.
- [Assembly audit](hardware/rev-c/verification/Assembly_Final.json) — 946 component pairs screened.
- [Rotor clearance screen](hardware/rev-c/verification/Combined_Clearance.json) and [waypoint approach screen](hardware/rev-c/verification/Waypoint_Approach.csv) — geometric and simulated checks.
- [Engineering report](hardware/rev-c/Engineering_Report.md#benchmarks) — comparisons with Rev B, MochiSwarm, and the ARC kit, with scope and evidence identified for each.
- [Evidence scorecard](hardware/rev-c/verification/Scorecard.csv) and [test log](hardware/rev-c/verification/Lead_Test_Log.csv) — 58/58 digital points and 58/100 overall at handoff. The remaining 42 points require physical evidence.

</details>

## Test results

<p align="center"><img src="docs/images/rev-d-bend.gif" width="800" alt="The same load bends the Rev C arm 0.566 mm and the Rev D arm 0.240 mm"></p>

**What you are looking at:** the same push on both frames, with the movement drawn 30 times larger. White parts move most. On Rev C the whole ring swings. On Rev D it barely does. That matters because a bent arm points its motor the wrong way.

![Bending and propeller gap for Rev B, C and D](docs/images/rev-d-versions.png)

For scale, a credit card is about 0.76 mm thick.

**The code matters more than the frame.** The club’s current code climbs over the balloon and turns too early. A proposed fix flies into it.

<p align="center"><img src="docs/images/rev-d-flight.gif" width="800" alt="Simulated flight. The current code passes over the balloon and the proposed fix touches it"></p>

**What you are looking at:** a side view of one flight. The club’s current code can push up but never down, so it sails over the balloon. The proposed code steers both ways and keeps going until it touches.

![Simulated balloon contacts out of 27 for four versions of the code](docs/images/rev-d-contacts.png)

Each block is one simulated flight. We added the fixes one at a time to see which one did the work.

<details>
<summary><b>How the tests were done, and their limits</b></summary>

- **Bending:** CalculiX, with the same loads and mesh size for both frames. The solver was first checked against beam theory and landed within 1%. [Structural cases](hardware/rev-d/verification/Structural_Cases.csv)
- **Flight:** the club’s real flight-control code flying a MuJoCo blimp. Camera, drag and motor power were estimates. [27 flights per version](hardware/rev-d/verification/single.csv)
- **Trying to break it:** the fix survived weaker motors, lost camera frames and 150 ms of delay. It failed with 5 g of extra lift. [Stress tests](hardware/rev-d/verification/robust.csv) · [Lift sweep](hardware/rev-d/verification/trim_sweep.csv)
- **Is the test any good?** We reversed the up and down steering on purpose, and the simple test still passed 18 of 27 flights. A tougher test with nine balloon heights caught the bug, and the real fix passed all 54 flights. [See how](docs/CODE_REVIEW.md#is-the-test-any-good)
- **Main limit:** the fix was tuned in the same simulator that tested it, so 27 of 27 is a good sign and not proof. It also has not finished a full course.

</details>

## Still needs work

The pilot scores **58 out of 100** on the project’s own [scorecard](hardware/rev-d/verification/SCORECARD.csv). The other 42 points need real prints, measurements and flights.

**Fix in code**

| What | Why it matters | Done when |
|---|---|---|
| **Finish a full course** | No code version has touched all the balloons in 40 simulated tries. | 4 of 5 new simulated runs finish. |
| **Turn after contact, not before** | The club's current code turns too early and missed all 27 simulated flights. The proposed fix is not reviewed or on the blimp yet. | The firmware lead reviews it, then 8 of 10 tethered tries make contact. |
| **Correct the up and down aim scale** | One line in blimp.ino divides by the picture width instead of its height, so vertical aim is 25% too weak. No test here can detect it yet. | The line is changed and a new test shows the difference. |
| **Cope with small lift errors** | The proposed code only works from about 5 g heavy to 2 g light. | It makes contact from 8 g heavy to 8 g light. |

**Print and test**

| What | Why it matters | Done when |
|---|---|---|
| **Print the fit coupon** | Nut pockets and motor holes exist only in CAD. | A real nut, screw and motor fit. |
| **Prove the strength** | Nobody has loaded a printed frame. Stress where the ribs meet the deck is still uncertain. | Three prints pass the hanging-weight test. |
| **Stop tethers reaching the propellers** | The rings are open at the front and back. One simulated tether got in. | A power-off pull test passes, with a cover if needed. |

**Measure**

| What | Why it matters | Done when |
|---|---|---|
| **Motor thrust and direction** | Thrust is assumed. All four motors together could sit right at the 100 g rule limit. | Thrust is measured at five power levels and each direction is confirmed. |
| **Envelope size and weight** | 76.8 L and 18 g are assumptions, and a full fill is too light for the rules. | Both are measured and the blimp is trimmed to between 0 and 5 g heavy. |
| **Nose-up tilt** | The motors sit well below the envelope, so pushing forward lifts the nose. | Tilt is measured at three power levels. |

Full list with owners: [open risks](hardware/rev-d/OPEN_RISKS.md). Steps for the lab: [print and bench plan](hardware/rev-d/BENCH_AND_PRINT_PLAN.md).

## Review the code

Some of this code was written with AI help, so it needs a careful human review. The **[code review guide](docs/CODE_REVIEW.md)** is written for club members who have never seen it. For each change it shows the code before and after, explains it in plain words, gives you the question an experienced engineer would ask, and links to something to learn from.

You can run every flight test on your own computer. This is the main one, from the main folder after [setup](docs/CODE_REVIEW.md#run-the-tests-yourself):

```bash
simenv/bin/python sim/run_batch.py single --procs 4
```

![The proposed fix makes contact at every balloon height, while the same code with a bug fails at most of them](docs/images/test-catches-bug.png)

A passing test only means something if broken code fails it. That is the main idea in the guide.

## Learn it in one-hour practices

Each practice builds one skill, takes an hour or less, and ends with something to record and usually a graph. All the software is free. **[Open the practice guide](docs/PRACTICES.md)** for steps, videos and articles.

<details>
<summary><b>See all 14 practices</b></summary>

| | Practice | Skill | Tool | Time |
|---|---|---|---|---:|
| T01 | Read a real design | CAD inspection | FreeCAD | 45 min |
| T02 | Predict before you simulate | Beam theory | This page and any spreadsheet | 45 min |
| T03 | Prove the solver tells the truth | Finite element analysis | Gmsh and CalculiX | 60 min |
| T04 | Compare two designs fairly | Matched comparison | CalculiX | 45 min |
| T05 | Design your own arm | Parametric CAD and trade studies | CadQuery, Gmsh and CalculiX | 60 min |
| T06 | Slice it three ways | Design for 3D printing | PrusaSlicer | 45 min |
| T07 | Make it float | Buoyancy and error limits | This page and any spreadsheet | 45 min |
| T08 | Tame the wobble | Feedback control | This page | 45 min |
| T09 | Fly the real code in a simulator | Robot simulation | MuJoCo | 60 min |
| T10 | Break it on purpose | Robustness testing | MuJoCo | 60 min |
| T11 | Measure a real print | Metrology | Calipers and the lab printer | 60 min |
| T13 | Review the flight code | Code review | Any browser or editor | 45 min |
| T14 | Catch a bug on purpose | Test review | MuJoCo | 60 min |
| T15 | Tell the story | Technical communication | Any editor | 45 min |

</details>

## Open challenges

Nobody has solved these in this project yet. Pick one.

| Challenge | Level | Today | Goal |
|---|---|---|---|
| **Finish a course** | Hard | 0 of 40 simulated runs complete all balloons. | Finish the four-balloon course in 4 of 5 new seeds. |
| **Survive extra lift** | Medium | The proposed code only works from about -5 to +2 g. | Touch the balloon at every setting from -8 to +8 g. |
| **Cut the support waste** | Medium | 13.2 of 23.7 g of frame filament is support. | Get below 10 g of support without adding weight to the frame. |
| **Win back the saddle** | Medium | Rev D's saddle bends 11% more than Rev C's under an uneven load. | Match 0.280 mm and keep the one-tool screws. |
| **Close the propeller face** | Hard | The rings are open at the front and back. A tether got in during one simulation. | Design a light cover, then estimate its weight and blocked area. |
| **Calm the stress corner** | Hard | Peak stress where the rib meets the deck still changes with the mesh. | Add a rounded corner and show the stress settles within 5%. |

## Rev D files

| Use | Files |
|---|---|
| **Print** | [Fit coupon, print first](hardware/rev-d/Rev_D_Fit_Coupon.stl) · [Frame STL](hardware/rev-d/Rev_D_Frame.stl) · [Saddle STL](hardware/rev-d/Rev_D_Saddle.stl) · [Frame 3MF](hardware/rev-d/Rev_D_Frame_Orientation.3mf) · [Saddle 3MF](hardware/rev-d/Rev_D_Saddle_Orientation.3mf) |
| **Build** | [Drawings, 8 sheets](hardware/rev-d/ESP_FLY_Rev_D_Drawings_and_Specifications.pdf) · [Parts list](hardware/rev-d/BOM.csv) |
| **Edit** | [STEP files](hardware/rev-d/Rev_D_STEP_Files.zip) · [CadQuery source](hardware/rev-d/build_blimp.py) |
| **Code** | [Proposed flight code](firmware_proposal/StateMachine.cpp) · [Flight simulator](sim/blimp_sim.py) |
| **Check** | [Engineering report](hardware/rev-d/Engineering_Report.md) · [Test register](hardware/rev-d/verification/TEST_REGISTER.csv) · [All results](hardware/rev-d/verification) |

## How the system fits together

```mermaid
flowchart LR
    CAM["Camera and IMU"] --> FLIGHT["ESP-FLY flight controller"]
    FLIGHT --> MOTORS["Four motor outputs"]
    FLIGHT <-->|ESP-NOW| RELAY["ESP32-S3 relay"]
    RELAY <-->|USB serial| PC["Ground station"]
```

The race objective is to make physical contact with tethered balloon waypoints in order. The flight code uses onboard vision to estimate target position. The virtual approach study tracks predicted contact separately from the camera-area trigger. [Competition reference](docs/COMPETITION.md) · [Flight sketch](examples/blimp/blimp.ino) · [Firmware and operations guide](docs/FIRMWARE_GUIDE.md)

<details>
<summary><b>Open setup and calibration resources</b></summary>

- [Arduino setup and flashing](docs/FIRMWARE_GUIDE.md#installation--setup)
- [Camera color calibration](docs/FIRMWARE_GUIDE.md#6-calibrate-camera-color-mask)
- [Motor mapping and GPIO source](examples/blimp/blimp.ino)
- [Ground-station interface](docs/ground-control-ui/README.md)
- [Troubleshooting guide](docs/FIRMWARE_GUIDE.md#troubleshooting)

The operating guide covers the original hardware build. Confirm the active firmware’s pin assignments and actual motor directions before testing Rev D.

</details>

## Tools I intend to learn

| Tool | What I plan to learn and verify |
|---|---|
| [FreeCAD](https://www.freecad.org/download/) | Inspect the assembly, measure critical fits, and compare CAD with as-printed parts. |
| [CadQuery](https://cadquery.readthedocs.io/en/latest/quickstart.html) | Change the frame parametrically and document why I selected one geometry over another. |
| [Gmsh](https://gmsh.info/) and [CalculiX](https://anaconda.org/conda-forge/calculix) | Create and refine a mesh, replay the aft-thrust case, and verify load and reaction balance. |
| [PrusaSlicer](https://www.prusa3d.com/p/prusaslicer/) and [Lehigh Design Labs](https://designlabs.lehigh.edu/design-labs-wilbur/3d-printing) | Compare support strategies, print a fit coupon, and record first-article measurements. |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | Run the shared Python CAD and analysis scripts with reproducible dependencies. |
| [Arduino IDE / Arduino-ESP32](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) | Build and flash the test firmware, then verify motor mapping, telemetry, and command-loss behavior under lab supervision. |
| [MochiSwarm / MuJoCo](https://github.com/TongshuWu1/mochi-swarm-sim) | Reproduce a simulated waypoint approach and compare true contact with the vision trigger. |

## Roadmap

- [x] Model the frame and assembly, and release Rev C engineering drawings for prototype review.
- [x] Run digital fit, structural, and print-process screens.
- [x] Release Rev D, the pilot version, with stiffer arms, simulated flights and one-hour practices.
- [ ] Reproduce the arm and rear-load cases independently and print the fit coupon.
- [ ] Verify printed fits and fastener retention, then run supervised propulsion and waypoint tests.
- [ ] Finish a full simulated course, then a real one.
- [ ] **Up next — Yo Ava.**

## Contributors

- **[Patrick Mulikuza](https://github.com/Patrick948-stack):** frame design study (Rev B, Rev C and Rev D), tests, documentation and student guides
- **[David Cai Liang](https://github.com/David-Cai-Liang):** original firmware, hardware and ground control software, with Lehigh's Swarm Robotics Club

## Project credit and local files

Lehigh’s **Swarm Robotics Club** developed the original platform and firmware. **Patrick Mulikuza** owns the Rev B, Rev C and Rev D design study and is documenting its independent verification.

The full local project archive is at `project-archive/esp-fly/` in Patrick’s checkout. It holds every revision, the interactive viewers, editable CAD and the complete test and solver files. It is too large for GitHub.
