# Rev D, the pilot frame

The version to print and test first. It has not been printed yet.

![Rev C has flat front arms. Rev D adds a rib under each arm](../../docs/images/rev-d-ribs.png)

1. **Ribs under the front arms.** Depth stiffens a beam far more than width does, so a narrow strip with a rib beats a wide flat one.
2. **More room for the rear propellers.** The guard post now sits flush with the ring instead of poking inside it.
3. **Nuts that hold themselves.** Each saddle nut sits in a six-sided pocket, so one 1.5 mm key does the job.

## How the arm was chosen

I compared arm shapes under the same load. A deeper rib bends less but weighs more. I set a weight ceiling, the weight of Rev B, and took the stiffest tested option under it. [All results](verification/Trade_Study.csv)

| Arm | Frame volume, mm³ | Bending, mm |
|---|---:|---:|
| Flat 3.2 mm, as on Rev C | 8512 | 0.565 |
| 3.0 mm wide, shallow rib | 8670 | 0.274 |
| 2.4 mm wide, thin rib | 8557 | 0.249 |
| **2.4 mm wide, 1.35 mm rib (chosen)** | **8589** | **0.238** |
| 2.6 mm wide, thicker rib | 8662 | 0.222 |
| 2.4 mm wide, deepest rib | 8741 | 0.179 |

## Drawings

<img src="../../docs/readme-assets/drawing-frame.svg" width="100%" alt="Rev D frame drawing in millimeters. Overall 88.4 long, 151.8 wide, 48.4 high. Front motors 112.25 apart, front propellers 62.50 ahead of the rear axis. Four rings 34.8 inside diameter, three motor seats 6.30, four saddle holes 1.80 on a 31.00 by 23.30 pattern.">

<img src="../../docs/readme-assets/drawing-saddle.svg" width="100%" alt="Rev D saddle drawing in millimeters. Plate 42.00 by 24.00, 33.825 high, 29.30 across the feet, holes 31.00 apart, four hex nut pockets 3.35 across and 0.90 deep.">

**All eight sheets.** Select one to see it full size, or get the [PDF](ESP_FLY_Rev_D_Drawings_and_Specifications.pdf).

<table>
<tr>
<td width="50%"><a href="drawings/sheet-1-general-arrangement.png"><img src="drawings/sheet-1-general-arrangement.png" width="100%" alt="Rev D drawing sheet 1: Whole blimp"></a><br><sub>1. Whole blimp</sub></td>
<td width="50%"><a href="drawings/sheet-2-assembly-and-parts.png"><img src="drawings/sheet-2-assembly-and-parts.png" width="100%" alt="Rev D drawing sheet 2: Assembly and parts list"></a><br><sub>2. Assembly and parts list</sub></td>
</tr>
<tr>
<td width="50%"><a href="drawings/sheet-3-frame.png"><img src="drawings/sheet-3-frame.png" width="100%" alt="Rev D drawing sheet 3: Frame"></a><br><sub>3. Frame</sub></td>
<td width="50%"><a href="drawings/sheet-4-frame-sections.png"><img src="drawings/sheet-4-frame-sections.png" width="100%" alt="Rev D drawing sheet 4: Frame cross-sections"></a><br><sub>4. Frame cross-sections</sub></td>
</tr>
<tr>
<td width="50%"><a href="drawings/sheet-5-saddle.png"><img src="drawings/sheet-5-saddle.png" width="100%" alt="Rev D drawing sheet 5: Saddle"></a><br><sub>5. Saddle</sub></td>
<td width="50%"><a href="drawings/sheet-6-fit-coupon.png"><img src="drawings/sheet-6-fit-coupon.png" width="100%" alt="Rev D drawing sheet 6: Fit coupon"></a><br><sub>6. Fit coupon</sub></td>
</tr>
<tr>
<td width="50%"><a href="drawings/sheet-7-exploded-and-bench-test.png"><img src="drawings/sheet-7-exploded-and-bench-test.png" width="100%" alt="Rev D drawing sheet 7: Taken apart, and the load test"></a><br><sub>7. Taken apart, and the load test</sub></td>
<td width="50%"><a href="drawings/sheet-8-inspection.png"><img src="drawings/sheet-8-inspection.png" width="100%" alt="Rev D drawing sheet 8: Inspection checklist"></a><br><sub>8. Inspection checklist</sub></td>
</tr>
</table>

## Files

| Use | Files |
|---|---|
| **Print** | [Fit coupon, first](Rev_D_Fit_Coupon.stl) · [Frame STL](Rev_D_Frame.stl) · [Saddle STL](Rev_D_Saddle.stl) · [Frame 3MF](Rev_D_Frame_Orientation.3mf) · [Saddle 3MF](Rev_D_Saddle_Orientation.3mf) |
| **Build** | [Drawings, 8 sheets](ESP_FLY_Rev_D_Drawings_and_Specifications.pdf) · [Parts list](BOM.csv) |
| **Edit** | [STEP files](Rev_D_STEP_Files.zip) · [CadQuery source](build_blimp.py) |
| **Check** | [Engineering report](Engineering_Report.md) · [Test register](verification/TEST_REGISTER.csv) · [All results](verification) |
| **Next** | [Print and bench plan](BENCH_AND_PRINT_PLAN.md) · [Open risks](OPEN_RISKS.md) |

[All frame versions](../README.md) · [Back to the project](../../README.md)
