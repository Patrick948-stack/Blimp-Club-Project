# Print and bench plan

Go in order. A failed step stops the sequence until you and the supervisor agree on a fix.

## Lab safety and who to call

- Follow the lab's own rules first. This plan does not replace them.
- Wear eye protection when removing supports, load testing and running motors.
- Remove propellers for every step before P04. Never put fingers near a powered rotor; the guard faces are open.
- LiPo: charge attended on a suitable charger. Stop using a swollen, hot, dented or punctured pack and tell the lab staff.
- Helium: ventilate, secure the cylinder, use a regulator and never inhale it.
- **Stop and call the supervisor** for a crack, smoke, heat, a rubbing rotor, a motor that keeps running, an escaped blimp or any injury.

## Print

| Setting | Starting value for the study |
|---|---|
| Material | PLA |
| Nozzle, layer | 0.4 mm, 0.20 mm |
| Walls, infill | 3 perimeters, 20% |
| Frame | +30° about Y, organic supports, about 3 h 44 m |
| Saddle | Plate side down, organic supports, about 40 m |
| Coupon | Flat, no supports, about 21 m |

1. Print the [coupon](Rev_D_Fit_Coupon.stl) first. Choose the smallest hex pocket that a real nut enters by hand, and the hole a real motor and screw fit.
2. If the best pocket is not 3.35 mm, or the best motor hole is not 6.30 mm, change the CAD before printing the frame.
3. Open the [frame](Rev_D_Frame_Orientation.3mf) and [saddle](Rev_D_Saddle_Orientation.3mf) files. Apply the lab's own printer profile and make new G-code.
4. In Preview, check that rails, webs and rings have continuous walls.
5. Remove supports slowly around the rings and nut pockets. Weigh the part and the waste separately.

## P01 · Fit (60 min, power off)

Measure ring bores, motor seats, propeller diameter, shaft play and nut fit. Turn each rotor by hand.
**Proposed pass:** every rotor has at least 0.25 mm left after play, nuts do not spin, nothing rubs, no cracks.

## P02 · Proof load (two 45 min sessions per print, three prints, propellers off)

**Session 1:** set up the fixture and do the load steps. **Session 2:** do the 20 cycles and inspect.

Use the fixture on drawing sheet 7. Bolt the four saddle holes to a rigid plate. Hang calibrated masses.

| Step | Mass | Simulated motion at the seat |
|---|---:|---:|
| Aft seat, first step | 12.5 g | 0.05 mm |
| Aft seat, reference | 25 g | 0.09 mm |
| Forward seat, vertical | 10.2 g | about 0.2 mm |

A real print should move more, because the model is solid plastic.
**Proposed pass:** no crack or sudden change, and at most 0.10 mm left 60 s after unloading. Then 20 cycles at the reference load.
Look closely at the web roots where the rails meet the deck. The supervisor sets any higher load.

## P03 · Service (45 min)

Someone who did not build it swaps the battery and removes the saddle with one 1.5 mm key.
**Proposed pass:** three battery swaps under 2 min each and three saddle swaps under 5 min each, with no damage or lost nuts. Hand tight only; the floor under each nut is 1.2 mm of plastic.

## P04 · Guarded propulsion (two sessions of 60 min or less, supervisor present)

**Session 1:** steps 1 and 2. **Session 2:** steps 3 to 5.

1. Confirm which way M1 to M4 push, at low power.
2. Measure thrust at PWM 40, 80, 120, 180 and 255. The simulation assumed a straight line; check it.
3. Measure combined thrust. **Pass:** at or below the event limit, 100 gf in the 2026 rules.
4. Cut the command link. **Pass:** every motor stops within the time agreed with the supervisor.
5. With power off, pull a tether past each open rotor face. Note any snag. Use that to decide on covers.

## P05 · Trim and first contact (supervised, tethered)

1. Weigh the whole craft. Fill slowly to between 0 and −5 g, tighter than the ±10 gf rule.
2. Measure pitch at PWM 40.
3. Try one balloon. Log contact and turn as separate times, on video.

**Pass:** contact happens before the turn in at least 8 of 10 tries, a proposed target. Only then try a course.
