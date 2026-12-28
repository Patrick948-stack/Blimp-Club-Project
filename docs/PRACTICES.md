# One-hour practices

Do one at a time. Each builds one skill and leaves you with something to show. **Every tool is free.** The [interactive page](index.html) has the same list with the labs and graphs.

Run the commands from the main folder of this repository. After T15, follow the [print and bench plan](../hardware/rev-d/BENCH_AND_PRINT_PLAN.md) with your supervisor. T13 and T14 go with the [code review guide](CODE_REVIEW.md).

**For every practice:** write your prediction, run it, record what happened, then make one decision. Never claim a result you did not get yourself.

| Practice | Skill | Time |
|---|---|---:|
| [T01 · Read a real design](#t01--read-a-real-design) | CAD inspection | 45 min |
| [T02 · Predict before you simulate](#t02--predict-before-you-simulate) | Beam theory | 45 min |
| [T03 · Prove the solver tells the truth](#t03--prove-the-solver-tells-the-truth) | Finite element analysis | 60 min |
| [T04 · Compare two designs fairly](#t04--compare-two-designs-fairly) | Matched comparison | 45 min |
| [T05 · Design your own arm](#t05--design-your-own-arm) | Parametric CAD and trade studies | 60 min |
| [T06 · Slice it three ways](#t06--slice-it-three-ways) | Design for 3D printing | 45 min |
| [T07 · Make it float](#t07--make-it-float) | Buoyancy and error limits | 45 min |
| [T08 · Tame the wobble](#t08--tame-the-wobble) | Feedback control | 45 min |
| [T09 · Fly the real code in a simulator](#t09--fly-the-real-code-in-a-simulator) | Robot simulation | 60 min |
| [T10 · Break it on purpose](#t10--break-it-on-purpose) | Robustness testing | 60 min |
| [T11 · Measure a real print](#t11--measure-a-real-print) | Metrology | 60 min |
| [T13 · Review the flight code](#t13--review-the-flight-code) | Code review | 45 min |
| [T14 · Catch a bug on purpose](#t14--catch-a-bug-on-purpose) | Test review | 60 min |
| [T15 · Tell the story](#t15--tell-the-story) | Technical communication | 45 min |

## Setup · 60 min, once

1. Install the free tools: git, uv, FreeCAD, PrusaSlicer and Miniforge.
2. In Terminal, copy this repository to your computer with the first command.
3. Run the rest one at a time. The last one should print a CalculiX version number.

**Free tools:** [uv, runs the scripts](https://docs.astral.sh/uv/getting-started/installation/) · [FreeCAD, 3D design](https://www.freecad.org/download/) · [PrusaSlicer, print preparation](https://www.prusa3d.com/p/prusaslicer/) · [Miniforge, installs CalculiX](https://github.com/conda-forge/miniforge)

```bash
git clone https://github.com/Patrick948-stack/Blimp-Club-Project.git
```

```bash
cd Blimp-Club-Project
```

```bash
conda create -n espfly -c conda-forge calculix=2.24
```

```bash
conda activate espfly
```

```bash
ccx -v
```

## T01 · Read a real design

**45 minutes · CAD inspection · FreeCAD**

1. Unzip hardware/rev-d/Rev_D_STEP_Files.zip and open Rev_D_Frame.step in FreeCAD.
2. Measure one ring bore, one motor hole and the width of a front arm.
3. Find the same three sizes on the drawing PDF.

- **Record:** A table with three sizes: CAD, drawing and difference.
- **Graph:** None. Save one screenshot with a dimension on it.
- **You should see:** 34.8 mm bore, 6.30 mm motor hole, 2.40 mm arm.
- **Think about:** The ring is 1.90 mm from the propeller. Why is the smallest front gap only 1.845 mm?
- **Learn:** [Video: Basic Beginners FreeCAD course](https://www.youtube.com/watch?v=t_yh_S31R9g) · [Read: FreeCAD getting started](https://wiki.freecad.org/Getting_started)
- **For your résumé, once you have done it:** Inspected a 44-part CAD assembly and checked critical dimensions against engineering drawings.

## T02 · Predict before you simulate

**45 minutes · Beam theory · This page and any spreadsheet**

1. Open the Arm stiffness lab on the interactive page.
2. Write down your guess: how much stiffer is an arm with a 1.8 mm rib?
3. Read the stiffness for rib depths of 0, 0.6, 1.2, 1.8 and 2.4 mm.

- **Record:** Rib depth, stiffness and weight for five points.
- **Graph:** Stiffness against rib depth.
- **You should see:** A curve that gets steeper. The rib depth matters far more than its thickness.
- **Think about:** The simple formula says Rev D is over four times stiffer. The full simulation says about 2.4 times. What does the formula leave out?
- **Learn:** [Video: Understanding the Area Moment of Inertia](https://www.youtube.com/watch?v=Bls5KnQOWkY) · [Video: Understanding Stresses in Beams](https://www.youtube.com/watch?v=f08Y39UiC-o)
- **For your résumé, once you have done it:** Used beam theory to predict stiffness before running simulation.

## T03 · Prove the solver tells the truth

**60 minutes · Finite element analysis · Gmsh and CalculiX**

1. Watch the video first.
2. Run the beam test. It solves a simple bar with three mesh sizes.
3. Compare each answer with the formula.

```bash
uv run hardware/rev-d/verification/cantilever_benchmark.py My_Beam --solver "$(command -v ccx)"
```

- **Record:** Number of elements, tip movement and error for each mesh.
- **Graph:** Error against number of elements.
- **You should see:** Every mesh lands within 1% of theory.
- **Think about:** Why should you test a solver on a problem you can already answer?
- **Learn:** [Video: Understanding the Finite Element Method](https://www.youtube.com/watch?v=GHjopp47vvQ) · [Read: FreeCAD cantilever lesson](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/FEM_CalculiX_Cantilever_3D.md)
- **For your résumé, once you have done it:** Checked a finite-element workflow against closed-form beam theory.

## T04 · Compare two designs fairly

**45 minutes · Matched comparison · CalculiX**

1. Predict which frame bends more when one front arm is pulled forward and lifted.
2. Run the same load on Rev C and Rev D.
3. Check that the force balance error is close to zero in both.

```bash
unzip -o hardware/rev-c/Rev_C_STEP_Files.zip -d My_STEP
```

```bash
unzip -o hardware/rev-d/Rev_D_STEP_Files.zip -d My_STEP
```

```bash
uv run hardware/rev-d/verification/mesh_frame.py My_STEP/Rev_C_Frame.step My_MeshC --size 1.55
```

```bash
uv run hardware/rev-d/verification/mesh_frame.py My_STEP/Rev_D_Frame.step My_MeshD --size 1.55
```

```bash
uv run hardware/rev-d/verification/solve_frame.py My_MeshC My_RevC --solver "$(command -v ccx)" --cases M1_off_axis M2_up --cad-checks hardware/rev-c/CAD_Checks.json
```

```bash
uv run hardware/rev-d/verification/solve_frame.py My_MeshD My_RevD --solver "$(command -v ccx)" --cases M1_off_axis M2_up --cad-checks hardware/rev-d/CAD_Checks.json
```

- **Record:** Largest movement for two loads on two frames.
- **Graph:** A bar chart with Rev C and Rev D side by side.
- **You should see:** Pull and lift: 0.565 mm on Rev C and 0.238 mm on Rev D. Rear lift: about 0.164 mm on both.
- **Think about:** What must stay the same for this comparison to be fair?
- **Learn:** [Read: CalculiX and FreeCAD lesson](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/FEM_CalculiX_Cantilever_3D.md)
- **For your résumé, once you have done it:** Reproduced a matched structural comparison of two 3D-printed frame designs.

## T05 · Design your own arm

**60 minutes · Parametric CAD and trade studies · CadQuery, Gmsh and CalculiX**

1. Pick one rib thickness between 1.0 and 1.8 mm. Predict the result.
2. Run the three commands. Change 1.6 to your number.
3. Add your point to the trade study table.

```bash
uv run hardware/rev-d/build_blimp.py --web-thickness 1.6 --frame-only-output My_Frame.step
```

```bash
uv run hardware/rev-d/verification/mesh_frame.py My_Frame.step My_Mesh --size 1.55
```

```bash
uv run hardware/rev-d/verification/solve_frame.py My_Mesh My_Result --solver "$(command -v ccx)" --cases M1_off_axis --cad-checks hardware/rev-d/CAD_Checks.json
```

- **Record:** Frame volume, weight and movement for your design.
- **Graph:** Weight against movement, with your point next to the seven in the study.
- **You should see:** At 1.6 mm: 8642 cubic mm and 0.224 mm.
- **Think about:** Would you keep it? Rejecting your own idea with numbers is a good result.
- **Learn:** [Read: CadQuery quick start](https://cadquery.readthedocs.io/en/latest/quickstart.html)
- **For your résumé, once you have done it:** Designed and simulated a frame variant and judged it on weight and stiffness.

## T06 · Slice it three ways

**45 minutes · Design for 3D printing · PrusaSlicer**

1. Import hardware/rev-d/Rev_D_Frame.stl.
2. Slice it flat, at 30 degrees and at 60 degrees with organic supports.
3. In Preview, look for gaps in the thin arms and rings.

- **Record:** Filament, support and time for each angle.
- **Graph:** Stacked bars: part and support grams for each angle.
- **You should see:** With the study settings: 27.0 g flat, 23.7 g at 30 degrees and 23.6 g at 60 degrees. Your profile will differ.
- **Think about:** More than half the filament at 30 degrees is support. What would you redesign to need less?
- **Learn:** [Read: Modeling with 3D printing in mind](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135) · [Read: Support material](https://help.prusa3d.com/article/support-material_1698)
- **For your résumé, once you have done it:** Compared print orientations for filament, support waste and time.

## T07 · Make it float

**45 minutes · Buoyancy and error limits · This page and any spreadsheet**

1. Work out by hand the lift of 60 liters of helium at 20 degrees C and 1000 hPa.
2. Check your answer in the Lift lab.
3. Set the helium to 61 liters, then to 76. For each, note the lift at 0, 10, 20, 30 and 40 degrees.

- **Record:** Temperature and net lift, five points for each fill.
- **Graph:** Two lines on one graph, with the plus and minus 10 g limits marked.
- **You should see:** 61 liters balances. Its line stays flat. The 76 liter line drops once the envelope is tight.
- **Think about:** Why does warming a slack balloon not change its lift, and why does that stop when it is tight?
- **Learn:** [Read: Archimedes' principle, OpenStax](https://openstax.org/books/college-physics-2e/pages/11-7-archimedes-principle)
- **For your résumé, once you have done it:** Calculated buoyancy and trim limits for a helium vehicle.

## T08 · Tame the wobble

**45 minutes · Feedback control · This page**

1. Open the Steering lab. Press Current code. Its damping is 5.
2. Raise it in steps to 200 and watch the turn.
3. Go back to 100, then add delay until it never settles.

- **Record:** Damping, overshoot and settling time for five settings.
- **Graph:** Overshoot against damping.
- **You should see:** Damping of 5 keeps swinging. 100 settles in about a second. At 100, it stops settling near 600 ms of delay.
- **Think about:** Why does more delay make a good controller go bad?
- **Learn:** [Video: What Is PID Control?](https://www.youtube.com/watch?v=wkfEZmsQqiA)
- **For your résumé, once you have done it:** Tuned a yaw controller in simulation and measured overshoot and settling time.

## T09 · Fly the real code in a simulator

**60 minutes · Robot simulation · MuJoCo**

1. Build the flight code for your computer. On a Mac, run xcode-select --install once first.
2. Run 108 simulated flights.
3. Count contacts for each version of the code.

```bash
uv venv simenv --python 3.12
```

```bash
uv pip install -p simenv/bin/python -r sim/requirements.txt
```

```bash
sh sim/build_controllers.sh
```

```bash
simenv/bin/python sim/run_batch.py single --procs 4
```

- **Record:** Contacts out of 27 for four versions.
- **Graph:** A bar chart of contacts by version.
- **You should see:** 0, 0, 3 and 27.
- **Think about:** The proposed fix was tuned in this same simulator. Why is 27 of 27 weaker evidence than it looks?
- **Learn:** [Read: MuJoCo overview](https://mujoco.readthedocs.io/en/stable/overview.html) · [Read: MuJoCo in Python](https://mujoco.readthedocs.io/en/stable/python.html)
- **For your résumé, once you have done it:** Ran real flight-control code in a physics simulator to find why a blimp missed its target.

## T10 · Break it on purpose

**60 minutes · Robustness testing · MuJoCo**

1. Finish T09 first.
2. Guess how much extra lift the blimp can take before it misses.
3. Run the sweep, then try one of your own: gust, mismatch or drop_prob.

```bash
simenv/bin/python sim/practice_sweep.py net_buoyancy_g -10 -8 -5 -2 0 2 4 6
```

- **Record:** The CSV file the script writes.
- **Graph:** The PNG the script draws: contact rate against extra lift.
- **You should see:** 100% from -5 to +2 g. 0% at -8 g and at +4 g or more.
- **Think about:** The race rules allow plus or minus 10 g. Is the rule tight enough for this blimp?
- **Learn:** [Read: MuJoCo in Python](https://mujoco.readthedocs.io/en/stable/python.html)
- **For your résumé, once you have done it:** Mapped the operating limits of an autonomous blimp with parameter sweeps.

## T11 · Measure a real print

**60 minutes · Metrology · Calipers and the lab printer**

1. Ask the lab to print Rev_D_Fit_Coupon.stl. Printing takes about 21 minutes.
2. Measure each hole three times.
3. Try a real screw, nut and motor in each size.

- **Record:** Three readings for six holes, and which nut pocket fits.
- **Graph:** Measured size minus CAD size for each hole.
- **You should see:** Printed holes often come out small. Your data decides, not this guess.
- **Think about:** Is the error the same for big and small holes?
- **Learn:** [Video: How to use a vernier caliper](https://www.youtube.com/watch?v=4hlNi0jdoeQ)
- **For your résumé, once you have done it:** Measured 3D-print accuracy and chose fits from the data.

## T13 · Review the flight code

**45 minutes · Code review · Any browser or editor**

1. Read the seven review habits.
2. Open the first five code changes in the review guide. Say out loud what each one does before you read the explanation.
3. Write one review comment for each: what you saw, why it matters and what you suggest.

- **Record:** Five review comments. Mark each as must fix, question or small.
- **Graph:** None.
- **You should see:** At least one comment about something the code does not handle.
- **Think about:** Which change would you refuse to put on a real blimp today?
- **Learn:** [Read: what to look for in a review](https://google.github.io/eng-practices/review/reviewer/looking-for.html) · [Read: the State pattern](https://gameprogrammingpatterns.com/state.html)
- **For your résumé, once you have done it:** Reviewed flight-control code and reported missing edge cases.

## T14 · Catch a bug on purpose

**60 minutes · Test review · MuJoCo**

1. Finish T09 first.
2. Run the first command. In my_firmware/StateMachine.cpp, swap -correction and correction on the line that starts with int vertical.
3. Build and run. Compare your broken version with the real one.
4. Run the two height tests and compare them.

```bash
cp -r firmware_proposal my_firmware
```

```bash
sh sim/build_controllers.sh
```

```bash
simenv/bin/python sim/run_batch.py mine --procs 4
```

```bash
simenv/bin/python sim/practice_sweep.py balloon_dz -0.2 -0.1 0 0.1 0.2 --controller proposed
```

```bash
simenv/bin/python sim/practice_sweep.py balloon_dz -0.2 -0.1 0 0.1 0.2 --controller mine
```

- **Record:** Contacts for each version in both tests. Each height test writes over the last file, so rename it.
- **Graph:** Contact rate against balloon height, one line for each version.
- **You should see:** The broken code still passes 18 of 27 in the simple test. The height test shows it failing at -0.2, -0.1 and 0.2 m.
- **Think about:** What other bug could you add that the height test would miss?
- **Learn:** [Read: what to look for in a review](https://google.github.io/eng-practices/review/reviewer/looking-for.html) · [Read: git diff](https://git-scm.com/docs/git-diff)
- **For your résumé, once you have done it:** Used deliberate faults to show a simulation test was too weak, then built a stronger one.

## T15 · Tell the story

**45 minutes · Technical communication · Any editor**

1. Pick your best graph.
2. Write five sentences: problem, prediction, test, result, decision.
3. Explain it out loud in 60 seconds and record yourself.

- **Record:** One page with one graph and a 60 second recording.
- **Graph:** Your best one, with labeled axes and units.
- **You should see:** A friend can repeat your main point.
- **Think about:** What would change your mind about your decision?
- **Learn:** [Read: a sample report in this package](../hardware/rev-d/Engineering_Report.md)
- **For your résumé, once you have done it:** Presented a simulation-backed design decision to a non-specialist audience.

## Open challenges

Nobody has solved these in this project yet.

### Finish a course · Hard

- **Today:** 0 of 40 simulated runs complete all balloons.
- **Goal:** Finish the four-balloon course in 4 of 5 new seeds.
- **Hint:** After a turn, the blimp loses sight of the next balloon. Try turning until it sees one.
- **Start in:** `firmware_proposal/StateMachine.cpp`

### Survive extra lift · Medium

- **Today:** The proposed code only works from about -5 to +2 g.
- **Goal:** Touch the balloon at every setting from -8 to +8 g.
- **Hint:** The code reacts to where the balloon is, but never learns that it is drifting up.
- **Start in:** `sim/practice_sweep.py`

### Cut the support waste · Medium

- **Today:** 13.2 of 23.7 g of frame filament is support.
- **Goal:** Get below 10 g of support without adding weight to the frame.
- **Hint:** Look at the undersides of the rings and arms in Preview.
- **Start in:** `hardware/rev-d/build_blimp.py`

### Win back the saddle · Medium

- **Today:** Rev D's saddle bends 11% more than Rev C's under an uneven load.
- **Goal:** Match 0.280 mm and keep the one-tool screws.
- **Hint:** Try the post angle before you make the posts thicker.
- **Start in:** `hardware/rev-d/build_blimp.py`

### Close the propeller face · Hard

- **Today:** The rings are open at the front and back. A tether got in during one simulation.
- **Goal:** Design a light cover, then estimate its weight and blocked area.
- **Hint:** Fewer, thinner ribs block less air. Real thrust data comes later.
- **Start in:** `hardware/rev-d/build_blimp.py`

### Calm the stress corner · Hard

- **Today:** Peak stress where the rib meets the deck still changes with the mesh.
- **Goal:** Add a rounded corner and show the stress settles within 5%.
- **Hint:** Refine the mesh only near that corner.
- **Start in:** `hardware/rev-d/verification/mesh_frame.py`
