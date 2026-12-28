# Open risks

| ID | Risk | Evidence today | Severity | How to close it | Owner |
|---|---|---|---|---|---|
| K1 | Firmware turns before contact and cannot descend | Code reading and 0 of 27 simulated contacts. The proposal also needs a one-line change in `blimp.ino`: divide the vertical field of view by `MAX_H`, not `MAX_W` | High | Review the proposal, then repeat supervised tethered tests | Firmware lead |
| K2 | No controller completes a simulated course | 0 of 40 course runs | High | Fix the turn and re-acquire logic | Firmware lead |
| K3 | Tether can enter an open rotor face | Seen in simulation at −10 g | High, safety | Power-off pull-past test, then decide on a cover | Team and supervisor |
| K4 | Too much lift at full fill | Calculation, +12 to +18 g at sea level | High | Weigh, partial fill, trim to 0 to −5 g | Student lead |
| K5 | Printed strength, creep and fatigue unknown | None | High | P02 on three prints | Student lead |
| K6 | Web-root stress not mesh converged | 2.12 to 2.98 MPa | Medium | Inspect after proof load; add a fillet if it whitens or cracks | Student lead |
| K7 | Nose-up pitch under forward thrust | Calculation and simulation | Medium | Measure pitch at PWM 40, 80 and 120 | Firmware lead |
| K8 | Nut pocket fit depends on the printer | CAD only | Medium | Print the coupon first | Student lead |
| K9 | Combined thrust may exceed the 100 gf rule | Two forward motors at 25 gf each are assumed; four add up to 100 gf, with no margin | High, rule | P04 measurement and a firmware limit | Propulsion lead |
| K10 | Envelope size and mass are assumed | 18 g and 76.8 L | High | Measure both | Student lead |
| K11 | M2 and M3 direction unclear | Code comments disagree with CAD | Medium | Low-power guarded check | Propulsion lead |
| K12 | Event rules may change | 2026 rules used | Medium | Check the edition for your event | Student lead |
