# Rev C

The version before [Rev D](../rev-d). Kept for comparison.

![Rev C turning, showing the rear ribs, motor guards, electronics and saddle](../../docs/images/rev-c-orbit.gif)

I moved the aft motor bank 3 mm forward, added two ribs to stiffen its load path, widened the clearances around the propellers, and replaced the saddle pins with removable screw hardware.

| Measure | Rev B | Rev C |
|---|---:|---:|
| Rear mount movement under a simulated 0.245 N upward load | 0.592 mm | **0.164 mm** |
| Minimum nominal rotor-to-frame clearance in CAD | 1.00 mm | **1.45 mm** |
| Printed frame and saddle, CAD estimate | 12.76 g | **12.63 g** |

The removable hardware adds about 0.4 g to the estimated assembled dry mass. The minimum clearance in the combined tolerance and deflection screen was 0.383 mm. The 30° organic-support slice used 23.3 g of estimated filament, compared with 53.9 g for Rev C sliced flat with rectilinear supports. [Engineering report](Engineering_Report.md)

- [Structural results](verification/Structural_Cases.csv): 18 recorded CalculiX cases across mesh, load, and geometry comparisons.
- [Assembly audit](verification/Assembly_Final.json): 946 component pairs screened.
- [Rotor clearance screen](verification/Combined_Clearance.json) and [waypoint approach screen](verification/Waypoint_Approach.csv): geometric and simulated checks.
- [Engineering report](Engineering_Report.md#benchmarks): comparisons with Rev B, MochiSwarm, and the ARC kit, with scope and evidence identified for each.
- [Evidence scorecard](verification/Scorecard.csv) and [test log](verification/Lead_Test_Log.csv): 58/58 digital points and 58/100 overall at handoff. The remaining 42 points require physical evidence.

Files: [drawings](ESP_FLY_Rev_C_Drawings_and_Specifications.pdf) · [STEP files](Rev_C_STEP_Files.zip) · [frame STL](Rev_C_Frame.stl) · [saddle STL](Rev_C_Saddle.stl) · [CadQuery source](build_blimp.py)

[All frame versions](../README.md) · [Back to the project](../../README.md)
