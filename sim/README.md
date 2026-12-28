# Flight simulator

A virtual room with real physics, built with [MuJoCo](https://mujoco.org). It runs the club's real flight code, so you can test an idea in seconds without a blimp.

<img src="../docs/readme-assets/hero.webp" width="100%" alt="A simulated flight, replayed in 3D from the logged positions">

```mermaid
flowchart TB
    WORLD["Virtual room<br/>blimp, balloon, air"] -->|"what it sees"| EYE["Pretend camera<br/>and motion sensor"]
    EYE --> CODE["The real<br/>flight code"]
    CODE -->|"what it decides"| MOTOR["Pretend motors"]
    MOTOR -->|"push"| WORLD
    WORLD --> LOG["Results you can check"]
```

## Run it

Do the [one-time setup](../docs/CODE_REVIEW.md#run-the-tests-yourself), then run from the main folder:

| Command | What it tests | Flights | Recorded result |
|---|---|---:|---|
| `simenv/bin/python sim/run_batch.py single` | One balloon, four versions of the code | 108 | Proposed fix 27 of 27, original code 0 of 27 |
| `simenv/bin/python sim/run_batch.py course` | Two full courses | 40 | None finished |
| `simenv/bin/python sim/run_batch.py robust` | Weak motors, gusts, delay, lost frames | 57 | Fails at +5, +10 and -10 g of lift |

Try a range of values for one setting and get a graph. This one changes the lift, in grams:

```bash
simenv/bin/python sim/practice_sweep.py net_buoyancy_g -10 -5 0 5
```

## Test your own idea

1. Copy the proposal: `cp -r firmware_proposal my_firmware`
2. Edit the copy.
3. Rebuild: `sh sim/build_controllers.sh`
4. Compare it with the other versions: `simenv/bin/python sim/run_batch.py mine`

Good problems to try: [search for the next balloon](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/3), [cope with lift errors](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/5) or [finish the course](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/6).

## What is real and what is not

| Real | Estimated |
|---|---|
| The flight code, compiled from [`src`](../src) | Camera, with perfect color detection and no blur |
| Weights and motor positions, from CAD | Thrust, assumed to rise in a straight line with power |
| Balloon contact and tether physics | Air drag, about 2.3 times a simple hand estimate |

Checks against hand calculations: [`Model_Checks.json`](Model_Checks.json).

[Back to the project](../README.md)
