# Roadmap

The detailed work is in the [issues](https://github.com/Patrick948-stack/Blimp-Club-Project/issues), grouped into three milestones:

1. [Finish the course in simulation](https://github.com/Patrick948-stack/Blimp-Club-Project/milestone/1). No hardware needed.
2. [Print and prove Rev D](https://github.com/Patrick948-stack/Blimp-Club-Project/milestone/2).
3. [First tethered contact](https://github.com/Patrick948-stack/Blimp-Club-Project/milestone/3), with a supervisor.

## Progress

- [x] Model the frame and assembly, and release Rev C engineering drawings for prototype review.
- [x] Run digital fit, structural, and print-process screens.
- [x] Release Rev D, the pilot version, with stiffer arms, simulated flights and one-hour practices.
- [ ] Reproduce the arm and rear-load cases independently and print the fit coupon.
- [ ] Verify printed fits and fastener retention, then run supervised propulsion and waypoint tests.
- [ ] Finish a full simulated course, then a real one.
- [ ] **Up next — Yo Ava.**

## Tools I intend to learn

| Tool | What I plan to learn and verify |
|---|---|
| [FreeCAD](https://www.freecad.org/download/) | Inspect the assembly, measure critical fits, and compare CAD with as-printed parts. |
| [CadQuery](https://cadquery.readthedocs.io/en/latest/quickstart.html) | Change the frame parametrically and document why I selected one geometry over another. |
| [Gmsh](https://gmsh.info/) and [CalculiX](https://anaconda.org/conda-forge/calculix) | Create and refine a mesh, replay the aft-thrust case, and verify load and reaction balance. |
| [PrusaSlicer](https://www.prusa3d.com/p/prusaslicer/) and [Lehigh Design Labs](https://designlabs.lehigh.edu/design-labs-wilbur/3d-printing) | Compare support strategies, print a fit coupon, and record first-article measurements. |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | Run the shared Python CAD and analysis scripts with reproducible dependencies. |
| [Arduino IDE / Arduino-ESP32](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) | Build and flash the test firmware, then verify motor mapping, telemetry, and command-loss behavior under lab supervision. |
| [MochiSwarm / MuJoCo](https://github.com/TongshuWu1/mochi-swarm-sim) | Reproduce a simulated waypoint approach and compare true contact with the vision trigger. |

## Local files

The full local project archive is at `project-archive/esp-fly/` in Patrick’s checkout. It holds every revision, the interactive viewers, editable CAD and the complete test and solver files. It is too large for GitHub.

[Back to the project](../README.md)
