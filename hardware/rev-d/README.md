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

## Files

| Use | Files |
|---|---|
| **Print** | [Fit coupon, first](Rev_D_Fit_Coupon.stl) · [Frame STL](Rev_D_Frame.stl) · [Saddle STL](Rev_D_Saddle.stl) · [Frame 3MF](Rev_D_Frame_Orientation.3mf) · [Saddle 3MF](Rev_D_Saddle_Orientation.3mf) |
| **Build** | [Drawings, 8 sheets](ESP_FLY_Rev_D_Drawings_and_Specifications.pdf) · [Parts list](BOM.csv) |
| **Edit** | [STEP files](Rev_D_STEP_Files.zip) · [CadQuery source](build_blimp.py) |
| **Check** | [Engineering report](Engineering_Report.md) · [Test register](verification/TEST_REGISTER.csv) · [All results](verification) |
| **Next** | [Print and bench plan](BENCH_AND_PRINT_PLAN.md) · [Open risks](OPEN_RISKS.md) |

[All frame versions](../README.md) · [Back to the project](../../README.md)
