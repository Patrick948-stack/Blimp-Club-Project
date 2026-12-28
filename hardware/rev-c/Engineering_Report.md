# ESP-FLY Rev C · Engineering refinement and verification

**Decision:** Send Rev C to a supervised first-article and prototype review. Use the scorecard in the lead-engineer handoff as the release record. The digital work supports a prototype decision. Printed durability, joint retention, propulsion, and actual autonomous flight remain physical acceptance tests.

## What changed and why

- **Rear stiffness.** Moved the vertical motor stack 3 mm toward the center and added two tapered vertical webs. The medium-mesh no-web Rev C control moves about 0.505 mm in the upward-thrust case. Adding the webs reduces this to about 0.163 mm on the equivalent mesh. The previous Rev B frame moved 0.592 mm on its fine mesh. The web geometry makes the larger contribution to the stiffness improvement.
- **Guard clearance.** Increased the ring bore to Ø34.8 mm and axial depth to 4.4 mm. The rings keep rounded axial lips. The first Rev C draft retained only 0.159 mm in the conservative combined forward contact screen. Spreading the forward supports another 0.24 mm per side increased clearance without increasing rotor diameter or changing motor spacing. Fore thrust deflection increased modestly relative to Rev B. The side rings remain open axially and can affect thrust or tether contact. Measure both when testing.
- **Saddle and packing.** Shortened the suspension by 5.5 mm and replaced the four nominal pins with M1.6 × 6 screw and nut proxies. The 2.5 mm underside driver approach is clear in CAD. The first assembly audit found four small nut-to-strut overlaps. Moving the struts 0.35 mm farther from the nut axes cleared them. The removable saddle lets the team separate the envelope for storage. Validate wrench access and retention with actual hardware.
- **Mass.** The frame and saddle total about **12.63 g PLA-equivalent**, versus **12.76 g** for Rev B and **13.59 g** for the original two STEP parts. The assembled dry-mass estimate rises about **0.4 g** relative to Rev B because of the positive fasteners. The approximately 60 g dry figure includes an assumed 18 g envelope but excludes the helium. Predicted near-neutral buoyancy depends on actual fill and ambient density. No balancing weight is specified until measurement.
- **Fabrication.** Retained a single frame solid to avoid four new structural joints and alignment stacks at the motor guards. Supplied a separate, shorter saddle and a fit coupon. The frame is small enough for a typical 250 × 210 mm study envelope. Orientation, supports, layer strength, cleanup and fit still require a real sample.

## Tests and results

| Check | Result |
|---|---|
| STEP, STL and interfaces | Frame and saddle are valid connected solids. Frame, saddle and coupon meshes are each watertight and consistently wound. Final assembly has 44 modeled components and 946 pairs screened. The two residual intersections are intentional motor-lead entries (0.00369 mm³ each). |
| Rotor keep-out | Minimum stock CAD sweep distance is 1.845 mm forward and 1.450 mm aft. Battery travel and removal clear; the camera’s modeled frustum clears through 250 mm. |
| Larger/shifted rotor screen | Used a Ø32 mm cylinder with ±2.15 mm axial extent, 1.25° tilt and 0.20 mm offset. Subtracted the largest local relative motion on the nearby FEA surface of each rotor. The final worst combined gap is 0.383 mm, above the 0.25 mm screening criterion. This is a conservative screen for the stated hypothetical inputs. It assumes accurate CAD shape, excludes print imperfections outside the stated allowances, and uses a discretized linear elastic field. |
| Structural solver | Six frame load cases at each of two mesh sizes, three soft-material/double-load sensitivity cases, two saddle cases and the no-web control. Loads use N and dimensions use mm. The four frame support bores were fixed and the saddle plate support was idealized as rigid. |
| Durability limits | This solver setup does not capture motor thrust in real airflow, creep, impact, fatigue, thread slip, contact compliance or material anisotropy. Review local stresses across meshes and set physical acceptance with the team before testing. |
| Optical proxy | Screened a centered 550 mm target sphere approaching at multiple heights. Check the timing difference between visual area trigger and true contact. The camera model does not execute the actual flight software. |
| Print study | PrusaSlicer 2.9.8 used the same generic comparison settings across revisions. Compared flat, tilted and organic-supported paths. The +30° organic candidate saves more than half the filament versus Rev C flat rectilinear supports. Print angle and perimeter continuity must be reviewed against physical loads and actual layer bonding. |

[CAD measurements](CAD_Checks.json) · [Final interference audit](verification/Assembly_Final.json) · [Combined clearance results](verification/Combined_Clearance.json) · [Structural case results](verification/Structural_Cases.csv) · [Print orientation table](verification/Slicer_Study.csv) · [Waypoint table](verification/Waypoint_Approach.csv)

### Short fabrication bill of materials

| Item | Quantity | Record to close before flight |
|---|---:|---|
| Printed frame and saddle | 1 each | Material, supports removed, fitted and weighed |
| M1.6 × 6 screws and matching nuts | 4 each | Actual measured hardware, threads engaged, backed out or loosened during cycling, wrench access |
| Envelope interface foam pads | 2 | Actual adhesive and foam compatibility with envelope, load distribution and peel behavior |
| Battery restraints | 2 | Strap routing, tension, retention, actual pack fit |
| Fit coupon | 1 per material/setup | 6.15/6.30/6.45 mm and 1.7/1.8/1.9 mm nominal sizes |

At $25/kg, the main frame and saddle candidate paths use about **$0.67 of modeled filament** including supports. This comparison price covers filament. Account for lab time, fasteners, scrap, electronics and the envelope separately.

## Benchmarks

| Design | Published architecture or price | Engineering comparison for this project |
|---|---|---|
| ESP-FLY Rev B, internal baseline | Four motors and integral side rings. 1.000 mm minimum nominal rotor clearance. 0.592 mm modeled M2 deflection | Matched load and fixture benchmark. Rev C trades a small increase in installed dry mass for better rear stiffness, guard clearance and removable hardware. |
| MochiSwarm, published research platform | Modular hardware and detachable perception. The IAR rulebook identifies it as a baseline. | Strong reference for replaceable subsystems and autonomy research. No disposition or comparable assembled guard test on our fixture was established. [MochiSwarm paper](https://arxiv.org/abs/2503.03077) · [IAR baseline appendix](https://mecatronica.umng.edu.co/index.html/rules/IAR_LARC2026.pdf#page=7) |
| ARC individual blimp kit, commercial reference | Published $190 kit with a printed gondola and motor mounts, three motors and Bluetooth control. Excludes battery and helium. | Shows what a packaged indoor build includes. The retail kit total and Rev C’s print-only cost cover different scopes. The cited kit page provides architecture and retail price and calls for a separate matched physical test to compare guard clearance and joint service time. [ARC kit specification](https://arcup.ai/kit) |

The product score in the handoff uses the same documented, evidence-based checkpoints for every candidate tested in this program. Public benchmarks inform decisions. Comparable measurements for their entire weightings are unavailable, so no total score is assigned to a public design.

[2026 IAR technical rules](https://mecatronica.umng.edu.co/index.html/rules/IAR_LARC2026.pdf#page=4) · [Prusa on designing for printing](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135) · [FreeCAD FEM walkthrough](https://www.freecad.org/news/getting-started-with-fem/)
