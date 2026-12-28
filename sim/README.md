# Flight simulator

This runs the club's real flight code inside a [MuJoCo](https://mujoco.org) physics simulation, without a blimp.

<p>
<picture>
  <source media="(prefers-color-scheme: light)" srcset="../docs/readme-assets/hero-light.svg">
  <img src="../docs/readme-assets/hero-dark.svg" width="100%" alt="Two simulated flights replayed from path_single_delivered.csv and path_single_proposed.csv">
</picture>
</p>

```mermaid
flowchart TB
    WORLD["MuJoCo world<br/>lift, drag, tethers"] --> EYE["Simulated camera<br/>and gyro"]
    EYE --> CODE["StateMachine.cpp<br/>compiled, not rewritten"]
    CODE --> MOTOR["Motor power<br/>to thrust"]
    MOTOR --> WORLD
    WORLD --> LOG["results/*.csv"]
```

## Run it

Do the [one-time setup](../docs/CODE_REVIEW.md#run-the-tests-yourself), then run from the main folder:

| Command | What it tests | Flights | Recorded result |
|---|---|---:|---|
| `simenv/bin/python sim/run_batch.py single` | One balloon, four versions of the code | 108 | Proposed fix 27 of 27, current code 0 of 27 |
| `simenv/bin/python sim/run_batch.py course` | Two full courses | 40 | None finished |
| `simenv/bin/python sim/run_batch.py robust` | Weak motors, gusts, delay, lost frames | 57 | Fails at +5, +10 and -10 g of lift |

Sweep one setting and get a graph:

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
