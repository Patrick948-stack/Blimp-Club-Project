# ESP-FLY Rev D · Independent review and engineering report

**Decision.** Print Rev D as the next first article instead of Rev C. It is much stiffer against sideways and vertical loads on the forward arms, has more aft rotor clearance, and assembles with one tool. It costs 0.12 g of printed plastic. **Do not fly the current firmware for score.** In simulation it never touched a balloon that it approached head-on.

Everything here is CAD, simulation or slicing. Nothing has been printed, loaded, powered or flown.

## 1. Did Rev C hold up?

Mostly yes. All 112 baseline files matched their checksums. The CAD checks, the 946-pair audit, the 12 structural cases I reran and the slicer totals reproduced to the recorded digits, on CalculiX 2.24 instead of 2.23. The printed volume falls 7.09% against the two original STEP files, as claimed.

These points do not hold, or were missing:

| # | File or measurement | Independent result | Confidence | What it changes |
|---|---|---|---|---|
| 1 | Saddle nut model, `rev-c/build_blimp.py` | The nut is drawn 2.69 mm across flats. A standard M1.6 nut is 3.2 mm. A real nut can touch the saddle post, a Ø3.8 mm socket clips it by 0.72 mm³ and a Ø5 mm nut driver is blocked | High, geometric | Access was not proven. Rev D uses true hardware sizes and a hex pocket |
| 2 | Lift assumption of 0.77 g/L | Sea-level helium lifts about 0.94 to 1.03 g/L. A full 76.8 L envelope floats up by about 12 to 18 g, outside the ±10 gf rule | High on physics, medium on envelope volume | Plan a partial fill near 59 to 64 L, or ballast. Weigh to confirm |
| 3 | Pitch trim was not analyzed | Forward thrust acts 246 mm below the envelope centre. Steady nose-up pitch is about 10° at PWM 40 per motor, 21° at 80 and 55° at 180 | Medium. Assumes thrust linear in PWM | Fast flight tilts the camera and climbs. Limit forward power |
| 4 | `StateMachine.cpp:110-113` | `fabs(pitchError)` drops the sign, so the craft always climbs and the down motor M3 can never run | High, from the code | The craft cannot descend to a target |
| 5 | `blimp.ino:43` | Vertical degrees per pixel divides by the width, 320, not the height, 240 | High | Vertical error reads 25% low |
| 6 | Turn trigger, `Vision.cpp:341-356` | Reported width and height include 30 px of padding per side. On a level approach the trigger fires 0.6 to 0.9 m before contact, not the 0.1 to 0.3 m implied by Rev C's true-box screen | High on the code, medium on distance | The craft turns away before it touches |
| 7 | Off-axis forward load, `rev-c/verification/Structural_Cases.csv` | 0.566 mm, the largest deflection in the nominal set. Recorded, but not called out | High for the model | Became the main Rev D target |
| 8 | "Worst combined gap 0.383 mm" | The fine run omitted ring contact and an aft guard knock. With half stiffness and double load, the aft knock leaves 0.257 mm | High for the model | Rev C still passes 0.25 mm, with almost no margin |
| 9 | Saddle mesh | The uneven load gives 0.308, 0.292 and 0.280 mm as the mesh refines | High | The recorded saddle value is not converged |
| 10 | Drawing sheet 3 | Dimension text overlaps a table | High | Fixed in Rev D |
| 11 | `#include "Motor.h"` with a file named `motor.h` | Fails on case-sensitive systems such as Linux | High | Rename the file. Also confirm the M2/M3 comments on the bench |

## 2. What changed in Rev D

| Change | Why | Cost |
|---|---|---|
| Forward rails: 2.40 × 1.80 mm flange with a tapered 1.35 mm web below | Resists vertical and sideways bending | Peak local stress rises, see section 3 |
| Aft guard posts moved flush with the ring bore | Aft gap grows from 1.45 to 1.90 mm | None measurable |
| Hex pocket in each saddle foot, ISO hardware, M1.6 × 5 screw | One 1.5 mm key, no loose nut to hold | +0.28 g sliced filament. Uneven saddle load moves 11% more |
| Fit coupon gains three nut pockets | Pick the pocket size before printing a frame | 0.8 g |

**Kept from Rev C:** one-piece frame, Ø34.8 mm rings, aft ribs, battery and camera mounts. No measured problem justified changing them.

### Rail trade study

Medium mesh, same loads and supports. [Full table](verification/Trade_Study.csv)

| Rail | Frame CAD volume, mm³ | Off-axis motion, mm |
|---|---:|---:|
| Rev C flat 3.2 mm (control) | 8512 | 0.565 |
| 3.0 mm, web 1.2 deep | 8670 | 0.274 |
| 2.4 mm, web 1.8 deep, 1.20 thick | 8557 | 0.249 |
| **2.4 mm, web 1.8 deep, 1.35 thick (chosen)** | **8589** | **0.238** |
| 2.6 mm, web 1.8 deep, 1.44 thick | 8662 | 0.222 |
| 2.4 mm, web 2.6 deep, 1.44 thick | 8741 | 0.179 |

The deeper web is stiffer still, but it would push the structure above the Rev B mass ceiling. The chosen rail is the stiffest tested option that stays under it.

## 3. Rev C and Rev D compared

Same scripts, loads, supports and mesh size for both.

| Measure | Rev C | Rev D | Result |
|---|---:|---:|---|
| Off-axis forward load, max motion | 0.566 mm | **0.240 mm** | 58% better |
| Forward ring knock | 0.302 mm | **0.263 mm** | 13% better |
| Minimum aft rotor gap | 1.45 mm | **1.90 mm** | 31% better |
| Worst combined gap, soft material and double load | 0.257 mm | **0.391 mm** | Better |
| Aft up load / aft knock | 0.164 / 0.306 mm | 0.165 / 0.309 mm | Same |
| Straight forward thrust, max motion | 0.110 mm | 0.113 mm | 2% worse |
| Forward motor seat, straight thrust | 0.059 mm | 0.072 mm | 22% worse, small |
| Peak local stress, off-axis | 1.81 MPa | 2.98 MPa | Worse, not converged |
| 99th percentile stress, off-axis | 0.73 MPa | 0.50 MPa | Better |
| Saddle, uneven load | 0.280 mm | 0.312 mm | 11% worse |
| Structure mass, solid PLA | 12.63 g | 12.75 g | +0.12 g |
| Dry mass with envelope | 60.14 g | 60.53 g | +0.39 g |
| Frame slice at +30° | 23.28 g, 3 h 41 m | 23.74 g, 3 h 44 m | +2% |
| Saddle slice | 3.71 g, 37 m | 3.99 g, 40 m | +8% |

![Comparison plot](Engineering_Comparison.png)

- **Mesh.** Medium to fine changes displacement by at most 2.45%. Force balance is within about 1e-6 N on every nominal case.
- **Stress is not converged.** The off-axis peak rises from 2.12 to 2.98 MPa between meshes at the web root. Do not use it as a strength margin. Inspect that corner after proof loading.
- **Supports.** Gripping the saddle feet faces instead of the bores changes the off-axis result by about 8% and keeps the ranking.
- **Layers.** With 40% lower stiffness across layers at a 30° tilt, Rev D off-axis is 0.248 mm and Rev C is 0.572 mm. Print strength is still unknown.
- **Tool check.** A [cantilever benchmark](verification/Cantilever_Benchmark.json) lands within 1% of beam theory on all three meshes.
- **Fit.** The audit shows only the two intended motor-lead entries, 0.0037 mm³ each. All four driver paths, battery trim, battery removal and the camera view are clear.

## 4. Flight and contact simulation

**What was real:** the club's `StateMachine.cpp` and `motor.cpp`, compiled for the computer and unmodified for the "as delivered" rows.
**What was a stand-in:** camera and colour detection, IMU, thrust curve, drag, the rigid envelope and the tethered balloons. The model used ballast so it was neutrally buoyant.

| Controller | One balloon, 27 trials | Contact before turning | Rectangle, 5 trials | Figure-eight, 5 trials |
|---|---:|---:|---|---|
| As delivered | 0 | 0 | 1 of 5 contacts each time | 1 of 5 |
| Pitch sign and scale fixed only | 0 | 0 | 1 of 5 | 1 of 5 |
| Proposal without the delay before turning | 3 | 0 | 1 to 2 of 5 | 1 of 5 |
| **Rev D proposal** | **27** | **27** | 1 to 2 of 5 | 1 to 2 of 5 |

**No controller completed either course.** The proposal solves the first contact, not the race. Its gains were tuned on this same model, so 27 of 27 is not an independent test.

![Flight paths](verification/Flight_Paths.png)

In the [sensitivity sweep](verification/robust.csv), three seeds each, the proposal kept contacting with ±10% motor mismatch, 60% thrust, ±10 mm balance shift, 10% lost frames, a 2 s blackout, 150 ms delay and balloons 0.2 m high or low.

**How strong is the test?** With the up and down steering reversed on purpose, the 27-flight test still passed 18 times. Moving the balloon from 0.4 m low to 0.4 m high separates them: the proposal made contact in all 54 flights, and the reversed version only near level. [Proposal](verification/height_sweep_proposed.csv) · [reversed](verification/height_sweep_reversed.csv). The 27 flights also pass without the `MAX_H` correction, so they cannot confirm it.

The proposal failed in these cases:

- **Buoyancy +5 g, +10 g or −10 g: 0 of 3.** All are inside the ±10 gf rule. Trim much tighter than the rule, about 0 to −5 g.
- **Gusts of 0.2 m/s: 2 of 3.**
- **Thrust that follows PWM squared: 3 of 3 contacts, but it turned before contact.** Measure the real thrust curve before setting gains.
- **At −10 g the tether entered an open rotor disk** for 1.5 s in total. The rings do not protect the rotor faces.

**Model limits.** Simulated drag is about 2.3 times a flat drag coefficient of 0.5, giving 0.75 m/s at PWM 40 against 1.17 m/s by hand. Real drag is unmeasured. See [model checks](verification/Model_Checks.json) and [trim calculations](verification/Trim_and_Buoyancy.json). The 0.92 m trigger distance in the trim file ignores the envelope blocking part of the camera view; the [waypoint screen](verification/Waypoint_Approach.csv) includes it and gives 0.6 to 0.9 m.

**Reference only.** The unmodified [MochiSwarm race scene](https://github.com/TongshuWu1/mochi-swarm-sim) touched four of five balloons in 200 s. It is a different robot, so this is not a score comparison. [Result](verification/stock_reference.json)

## 5. Rotor covers and bumpers

No cover was added. A face grille would reduce snag risk but blocks some thrust, adds mass and is hard to print. No thrust data exists to weigh that. Decide after the P04 thrust test and a tether pull-past test with the power off.

## 6. Public benchmarks

| Design | Disclosed facts | Fair comparison |
|---|---|---|
| [ARC Blimp Kit](https://arcup.ai/kit) | $190. Envelope, printed gondola, electronics, three motors. Helium and battery excluded | Whole kit against whole vehicle only. No published stiffness or clearance |
| [Seeed ESP-FLY drone kit](https://www.seeedstudio.com/ESP-FLY-co-create-p-6744.html) | $59.99. Controller, driver, four 6 × 15 mm motors, 30 mm propellers, battery. No camera listed | Possible source for electronics. Confirm it matches the club's board. Its 30 mm propeller is smaller than our Ø31 mm CAD allowance |
| [MochiSwarm](https://arxiv.org/abs/2503.03077) | Published modular research platform | Architecture and autonomy only |

Prices were checked on 27 December 2026.

## 7. Score

**58 of 58 digital points, 58 of 100 overall. The >95 target was not reached** and cannot be without physical tests. See the [scorecard](verification/SCORECARD.csv) and [open risks](OPEN_RISKS.md).
