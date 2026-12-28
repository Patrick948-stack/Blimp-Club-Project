<picture>
  <source media="(prefers-color-scheme: light)" srcset="docs/readme-assets/hero-light.svg">
  <img src="docs/readme-assets/hero-dark.svg" width="100%" alt="ESP-FLY, an autonomous racing blimp. Animation of two simulated flights: the current code climbs over a balloon, and the proposed fix flies into it at 5.3 seconds.">
</picture>

<h3 align="center">A hand-sized robot under a helium balloon. It finds targets with a camera and flies into them.</h3>

<p align="center">
<img src="https://img.shields.io/badge/ESP32--S3-C%2B%2B-55565c?style=flat-square&labelColor=2a2b2f" alt="ESP32-S3, C++">
<img src="https://img.shields.io/badge/Simulation-MuJoCo-55565c?style=flat-square&labelColor=2a2b2f" alt="Simulation: MuJoCo">
<img src="https://img.shields.io/badge/CAD-CadQuery-55565c?style=flat-square&labelColor=2a2b2f" alt="CAD: CadQuery">
<img src="https://img.shields.io/badge/Stress_analysis-CalculiX-55565c?style=flat-square&labelColor=2a2b2f" alt="Stress analysis: CalculiX">
<a href="https://github.com/Patrick948-stack/Blimp-Club-Project/issues"><img src="https://img.shields.io/github/issues/Patrick948-stack/Blimp-Club-Project?style=flat-square&labelColor=2a2b2f&color=55565c" alt="Open issues"></a>
</p>

I redesigned the frame of a blimp from Lehigh's Swarm Robotics Club. Then I simulated the club's flight code on it and found that **it never touched a balloon it flew straight at**. This repository holds the redesigned frame, a proposed code fix, and the tests behind both.

| 0 → 27 of 27 | 58% less | 361 | 58 of 100 |
|:---:|:---:|:---:|:---:|
| simulated contacts, before and after the fix | front arm bending than my last version | recorded test flights in simulation | points on my scorecard; the rest need real parts |

> [!IMPORTANT]
> Every number here comes from computer models. The new frame, Rev D, has not been printed or flown yet. [See what is left](#what-is-not-proven-yet).

<p align="center">
<a href="#the-bug">The bug</a> &nbsp;·&nbsp;
<a href="#the-frame">The frame</a> &nbsp;·&nbsp;
<a href="#how-it-flies">How it flies</a> &nbsp;·&nbsp;
<a href="#what-is-not-proven-yet">What is not proven</a> &nbsp;·&nbsp;
<a href="#explore">Explore</a> &nbsp;·&nbsp;
<a href="#help-build-it">Help build it</a>
</p>

## The bug

The blimp has one motor that lifts and one that pushes down. The second could never run:

```diff
- out.m2 = max(0, DEFAULT_UPWARD_POWER + correction);      // correction came from fabs(), so it is never negative
- out.m3 = max(0, -(DEFAULT_UPWARD_POWER + correction));   // always 0
+ int vertical = DEFAULT_UPWARD_POWER + (pitchError > 0 ? -correction : correction);
+ out.m2 = max(0, vertical);
+ out.m3 = max(0, -vertical);
```

**Fixing it changed nothing.** The blimp still missed every balloon, so I added the other changes one at a time to see which one mattered.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="docs/readme-assets/contacts-light.svg">
  <img src="docs/readme-assets/contacts-dark.svg" width="100%" alt="Simulated flights that touched the balloon: current code 0 of 27, steering fix 0 of 27, gentler turns and speed 3 of 27, keep going until contact 27 of 27">
</picture>

The code was also turning toward the next balloon 0.6 to 0.9 m too early. It took all of the changes together to make contact.

**Then I tested the test.** I reversed the steering on purpose, and the simple test still passed 18 of 27 flights. A harder test, with the balloon at nine heights, caught it.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="docs/readme-assets/bug-test-light.svg">
  <img src="docs/readme-assets/bug-test-dark.svg" width="100%" alt="At nine balloon heights the proposed fix touches 6 of 6 every time. The same code with steering reversed touches only when the balloon is level or 0.1 m high.">
</picture>

<details>
<summary><b>Run it yourself</b></summary>
<br>

This rebuilds the flight code and flies all 108 single-balloon flights, usually in under a minute. You need git, a C++ compiler and [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
git clone --depth 1 https://github.com/Patrick948-stack/Blimp-Club-Project.git
cd Blimp-Club-Project
uv venv simenv --python 3.12
uv pip install -p simenv/bin/python -r sim/requirements.txt
sh sim/build_controllers.sh
simenv/bin/python sim/run_batch.py single --procs 4
```

</details>

<details>
<summary><b>How far to trust these results</b></summary>
<br>

- **Real:** the club's own flight code, compiled for a computer without changes.
- **Estimated:** the camera, air drag and motor power.
- **Tuned on the same simulator that tested it,** so 27 of 27 is a good sign and not proof.
- **Survived:** weaker motors, lost camera frames and 150 ms of delay. [Stress tests](sim/results/robust.csv)
- **Failed:** when the blimp was 4 g too light or 8 g too heavy. [Lift sweep](sim/results/trim_sweep.csv)

</details>

## The frame

<a href="hardware/README.md"><img src="docs/images/rev-d-orbit.gif" width="100%" alt="The Rev D frame turning, with four guarded propellers, a blue controller board and a red camera. Select it to open the 3D view."></a>

<p align="center"><b><a href="hardware/README.md">Spin it yourself in 3D</a></b> &nbsp;·&nbsp; <a href="hardware/rev-d/ESP_FLY_Rev_D_Drawings_and_Specifications.pdf">Drawings</a> &nbsp;·&nbsp; <a href="hardware/rev-d/Engineering_Report.md">Engineering report</a></p>

A bent arm points its motor the wrong way. On Rev C, the front arms were the weak spot, so Rev D adds a rib under each one. Here is the same push on both, with the movement drawn 30 times larger:

<img src="docs/images/rev-d-bend.gif" width="100%" alt="The same load bends the Rev C arm 0.566 mm and the Rev D arm 0.240 mm">

The frame weighs 12.75 g with its saddle, so every gain had a price. This is the whole trade, including what got worse:

<picture>
  <source media="(prefers-color-scheme: light)" srcset="docs/readme-assets/frame-light.svg">
  <img src="docs/readme-assets/frame-dark.svg" width="100%" alt="Rev D compared with Rev C. Front arm bending 58% better, worst-case propeller gap 52% better, rear propeller gap 31% better, front ring knock 13% better, printed weight 1% worse, saddle bending 11% worse.">
</picture>

| Decision | Why | What it cost |
|---|---|---|
| Ribs under the front arms | Depth stiffens a beam far more than width | 0.12 g, and a stress corner that still needs checking |
| Rear guard posts flush with the ring | More room for the propellers | Nothing measurable |
| Pockets that hold the nuts | One 1.5 mm key does the whole job | The saddle bends 11% more |
| No covers over the propellers | No thrust data yet to weigh them against | A balloon tether could get in ([#11](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/11)) |

## How it flies

```mermaid
flowchart LR
    subgraph blimp["On the blimp"]
        CAM["Camera<br/>320 x 240"] --> BRAIN["ESP32-S3<br/>flight code"]
        IMU["Gyro"] --> BRAIN
        BAT["Battery"] --> BRAIN
        BRAIN --> FWD["M1, M4<br/>forward and turn"]
        BRAIN --> VERT["M2, M3<br/>up and down"]
    end
    BRAIN <-->|ESP-NOW radio| RELAY["ESP32-S3<br/>relay"]
    RELAY <-->|USB| PC["Ground station<br/>on a laptop"]
```

All flight decisions happen on the blimp. The laptop shows live data and can take over at any time.

```mermaid
stateDiagram-v2
    direction LR
    Searching --> Tracking: balloon in view
    Tracking --> Searching: balloon lost
    Tracking --> Committed: balloon looks big
    Committed --> Turning: 2 s later, after contact
    Turning --> Searching: turn finished
```

The *Committed* step is the proposed fix. The club's code goes straight from *Tracking* to *Turning*. *Searching* has no real search yet: the blimp just keeps flying forward ([#3](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/3)).

## What is not proven yet

<picture>
  <source media="(prefers-color-scheme: light)" srcset="docs/readme-assets/score-light.svg">
  <img src="docs/readme-assets/score-dark.svg" width="100%" alt="Scorecard: 58 of 100 points earned. The other 42 need real prints, measurements and flights.">
</picture>

The [scorecard](hardware/rev-d/verification/SCORECARD.csv) reserves 42 points for real hardware, so computer results alone cannot fill it. The biggest gaps:

| Gap | Today | Issue |
|---|---|:---:|
| Finish a whole course | 0 of 40 recorded simulated runs | [#6](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/6) |
| Stop a turn if the gyro fails | The blimp keeps turning until someone steps in | [#4](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/4) |
| Prove the frame is strong enough | No printed frame has been loaded | [#10](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/10) |
| Know the real motor thrust | Assumed, and right at the 100 g rule limit | [#12](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/12) |

## Explore

| If you have | Go to |
|---|---|
| **2 minutes** | [Spin the frame in 3D](hardware/README.md), right here on GitHub |
| **5 minutes** | The [interactive page](docs/index.html): take the frame apart, bend it and replay flights. Select **Download raw file**, then open it. It works offline. |
| **15 minutes** | The [engineering report](hardware/rev-d/Engineering_Report.md), with every result and its limits |
| **An hour** | One of 14 [hands-on practices](docs/PRACTICES.md), from beam theory to breaking the simulator |

| Folder | What is inside |
|---|---|
| [`hardware`](hardware) | Every frame version, print files and drawings |
| [`sim`](sim) | The flight simulator, its tests and results |
| [`firmware_proposal`](firmware_proposal) | The proposed fix, explained change by change |
| [`src`](src) and [`examples`](examples) | The club's flight code and sketches |
| [`docs`](docs) | Guides, competition notes and the roadmap |

## Help build it

Every known problem is an [issue](https://github.com/Patrick948-stack/Blimp-Club-Project/issues) with evidence, steps, what a good solution looks like and how to know it is done.

- **New to the project?** Start with a [good first issue](https://github.com/Patrick948-stack/Blimp-Club-Project/issues?q=is%3Aopen+label%3A%22good+first+issue%22).
- **Have a 3D printer or a lab?** Take one that [needs a real part](https://github.com/Patrick948-stack/Blimp-Club-Project/issues?q=is%3Aopen+label%3A%22needs+a+real+part%22).
- **Want a hard one?** [Finish the course](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/6).

See the [milestones](https://github.com/Patrick948-stack/Blimp-Club-Project/milestones) for the order of work, and [CONTRIBUTING](CONTRIBUTING.md) for how to send a change.

## Contributor

<table>
<tr>
<td width="110"><a href="https://github.com/Patrick948-stack"><img src="https://github.com/Patrick948-stack.png?size=200" width="90" alt="Patrick Mulikuza"></a></td>
<td><b><a href="https://github.com/Patrick948-stack">Patrick Mulikuza</a></b><br>Mechanical engineering, Lehigh University<br>Frame design (Rev B, C and D), simulation and tests, proposed code fix, documentation</td>
</tr>
</table>

**Built on** the original blimp by Lehigh's Swarm Robotics Club. [David Cai Liang](https://github.com/David-Cai-Liang) wrote the original firmware, hardware and ground station software.

Some of the code and documentation was written with AI help. The [code review guide](docs/CODE_REVIEW.md) shows how to check it.
