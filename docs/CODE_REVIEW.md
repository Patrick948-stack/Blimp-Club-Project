# Code review guide

How to review the Rev D changes, even if you have never seen this code. Some of it was written with AI help, so read it the way an experienced engineer would: friendly to the author, doubtful about the code.

Work in three sessions of an hour or less. [Practices T13 and T14](PRACTICES.md) cover the first two.

| Session | Do | Time |
|---|---|---:|
| **1. Read** | Go through changes 1 to 5 and write a comment for each | 45 min |
| **2. Test** | Run the tests, then put in a bug and see which test catches it | 60 min |
| **3. Question** | Go through changes 6 to 8 and trace three numbers to their source | 45 min |

## Seven habits of a good reviewer

1. **Run it before you read it.** See what it does, then find out how. You will ask better questions.
2. **Ask where each number came from.** AI often writes confident numbers. Each one needs a source, a measurement or the word assumed.
3. **Do not trust comments.** A comment says what someone meant. Only a test shows what happens.
4. **Check the test as well as the code.** The same author, or the same AI, may have made the same mistake in both.
5. **Break it on purpose.** Put in a bug. If the test still passes, the test is too weak.
6. **Change one thing at a time.** If two things change, you cannot tell which one mattered.
7. **Look for what is missing.** Ask about lost signals, zero, negative numbers and things that never finish.

## How to write a comment

Say what you saw, why it matters and what you suggest. Mark how serious it is.

> **Must fix.** The 2 second timer keeps running if the balloon leaves the picture, so the blimp turns after a miss. Could it cancel when no balloon is seen for half a second?

Use **must fix** for something unsafe or wrong, **question** when you do not understand, and **small** for style. Comment on the code, never on the person.

## The changes

Guess the answer to each question before you open it.

### 1. Steer down as well as up

File: [`firmware_proposal/StateMachine.cpp`](../firmware_proposal/StateMachine.cpp)

Before:

```cpp
out.m2 = max(0, DEFAULT_UPWARD_POWER + correction);
out.m3 = max(0, -(DEFAULT_UPWARD_POWER + correction));
```

After:

```cpp
int vertical = DEFAULT_UPWARD_POWER + (pitchError > 0 ? -correction : correction);
out.m2 = max(0, vertical);
out.m3 = max(0, -vertical);
```

**In plain words:** M2 lifts and M3 pushes down. The old code removed the plus or minus sign from the aim error, so it could only climb. The new code keeps the sign. In a camera picture, y grows downward, so a positive error means the balloon is below the center.

**What a reviewer asks:** How would you prove that plus and minus are the right way round?

<details><summary>Show the answer</summary>

Do not trust the comment. Move the balloon up and down and watch the blimp. We reversed the sign on purpose: the simple test still passed 18 of 27 flights, but the height test caught it at once.

</details>

**Learn:** [Arduino: constrain and limits](https://docs.arduino.cc/language-reference/en/functions/math/constrain/) · [Video: What Is PID Control?](https://www.youtube.com/watch?v=wkfEZmsQqiA)

### 2. Calm the steering

File: [`firmware_proposal/StateMachine.h`](../firmware_proposal/StateMachine.h)

Before:

```cpp
const float STRAIGHT_KD = 5;
```

After:

```cpp
const float STRAIGHT_KD = KD_VALUE;   // 100 by default
```

**In plain words:** The gyro measures how fast the blimp is turning. Damping pushes back against that turn, so the nose stops swinging. It went from 5 to 100.

**What a reviewer asks:** The value is 20 times bigger. What happens if the real gyro is noisy or reads a little off when still?

<details><summary>Show the answer</summary>

Its error is multiplied by 100 as well. The simulator adds only a small amount of noise, and the code assumes zero offset. Log the real gyro while it sits still before trusting 100.

</details>

**Learn:** [Video: What Is PID Control?](https://www.youtube.com/watch?v=wkfEZmsQqiA) · [C++: what #define does](https://www.learncpp.com/cpp-tutorial/introduction-to-the-preprocessor/)

### 3. Keep flying until contact

File: [`firmware_proposal/StateMachine.cpp`](../firmware_proposal/StateMachine.cpp)

Before:

```cpp
bool turnConfirmed = closeEnough && (closeEnoughFrameCount_ >= CLOSE_ENOUGH_FRAME_CONFIRM);
```

After:

```cpp
if (!committed_ && closeEnoughFrameCount_ >= CLOSE_ENOUGH_FRAME_CONFIRM) {
  committed_ = true;
  commitStartMs_ = millis();
}
bool turnConfirmed = committed_ && (millis() - commitStartMs_ >= COMMIT_MS);
```

**In plain words:** The old code turned as soon as the balloon looked big, which was before touching it. The new code starts a 2 second timer and keeps flying at the balloon until it runs out. millis() is a clock that counts milliseconds.

**What a reviewer asks:** What happens if the balloon drifts out of view during those 2 seconds?

<details><summary>Show the answer</summary>

Nothing cancels the timer, so the blimp turns even if it missed. A timer is also only a guess at contact. A better version would use a bump in the motion sensor.

</details>

**Learn:** [Arduino: millis()](https://docs.arduino.cc/language-reference/en/functions/time/millis/) · [Read: the State pattern](https://gameprogrammingpatterns.com/state.html)

### 4. Finish the turn

File: [`firmware_proposal/StateMachine.h`](../firmware_proposal/StateMachine.h)

Before:

```cpp
const float TURN_DEADBAND_RAD = PI / 10;
```

After:

```cpp
const float TURN_DEADBAND_RAD = DB_VALUE;       // 0.08 by default
const int TURN_CORRECTION_CAP = TURN_CAP_VALUE;  // 120
const int TURN_BASE_POWER = TURN_BASE_VALUE;     // 0
```

**In plain words:** The old code called a turn finished 18 degrees early. The new limit is about 4.6 degrees. It also turns on the spot instead of driving forward, and limits how hard it can turn.

**What a reviewer asks:** Is there any way for a turn to never end?

<details><summary>Show the answer</summary>

Yes. The turn only ends when the angle and the spin speed are both small, and there is no time limit. Ask for one.

</details>

**Learn:** [Read: the State pattern](https://gameprogrammingpatterns.com/state.html)

### 5. The line that is missing

File: [`examples/blimp/blimp.ino`](../examples/blimp/blimp.ino)

Before:

```cpp
const float VERTICAL_DEG_PER_PIXEL = VERTICAL_FOV_DEG / MAX_W;
```

After:

```cpp
const float VERTICAL_DEG_PER_PIXEL = VERTICAL_FOV_DEG / MAX_H;   // still to be changed
```

**In plain words:** This turns pixels into degrees. The picture is 320 wide and 240 tall, and the code divides the height by the width. The simulator fixes it with a build flag, V_DIV, so the fix is not in the firmware yet.

**What a reviewer asks:** All 27 flights pass with or without this fix. Does that mean it does not matter?

<details><summary>Show the answer</summary>

No. It means this test cannot see it. Up and down aim is 25% weaker than intended. A change that no test can detect needs a new test.

</details>

**Learn:** [Google: what to look for in a review](https://google.github.io/eng-practices/review/reviewer/looking-for.html)

### 6. The flight simulator

File: [`sim/blimp_sim.py`](../sim/blimp_sim.py)

```python
buoy = np.array([0, 0, disp * 9.81])
...
mujoco.mj_applyFT(m, d, buoy, np.zeros(3), pos, bid, d.qfrc_applied)
mujoco.mj_step(m, d)
```

**In plain words:** Every 5 milliseconds this Python code adds the lift of the helium, asks MuJoCo to move everything, and 20 times a second shows a fake camera picture to the real flight code.

**What a reviewer asks:** Which numbers did somebody measure, and which did somebody assume?

<details><summary>Show the answer</summary>

The envelope size, 18 g envelope weight, 0.245 N per motor and the drag model are all assumed. Look for each in the code and ask for its source.

</details>

**Learn:** [MuJoCo: how it models air](https://mujoco.readthedocs.io/en/stable/computation/fluid.html) · [The Python tutorial](https://docs.python.org/3/tutorial/index.html)

### 7. The rib under the arm

File: [`hardware/rev-d/build_blimp.py`](../hardware/rev-d/build_blimp.py)

Before:

```python
def board_frame(arm_width=3.2, rib_height=3.45):
```

After:

```python
def rail_web(a, b, depth, thick):
    ...
    s0 = (13.3 - abs(a[1])) / abs(dy) * length
```

**In plain words:** CadQuery builds solid shapes from code. This new function draws the side view of a rib, gives it thickness and turns it to line up with the arm.

**What a reviewer asks:** Where does 13.3 come from?

<details><summary>Show the answer</summary>

The deck is 27 mm wide, so its edge is at 13.5. The rib starts 0.2 mm inside it. A bare number like this should have a name, because it breaks quietly if the deck changes.

</details>

**Learn:** [CadQuery primer](https://cadquery.readthedocs.io/en/latest/primer.html)

### 8. The bending solver

File: [`hardware/rev-d/verification/solve_frame.py`](../hardware/rev-d/verification/solve_frame.py)

```python
"M2": ([-43, 0, 22], [0, 0, 1], "m2", 1.45),
...
if args.cad_checks:
    set_exact_clearance(args.cad_checks)
```

**In plain words:** This script sets the loads, runs CalculiX and reads the answer. The 1.45 is the propeller gap of the old Rev C frame. The --cad-checks option replaces it with the right one.

**What a reviewer asks:** What happens if you forget --cad-checks on Rev D?

<details><summary>Show the answer</summary>

It runs without a warning and judges the rear propellers with Rev C's gap. The bending numbers are still right. An old default that fails silently is worth a review comment.

</details>

**Learn:** [Video: Understanding the Finite Element Method](https://www.youtube.com/watch?v=GHjopp47vvQ)

## Run the tests yourself

Do the setup once. On a Mac, run `xcode-select --install` first. Run everything from the main folder.

```bash
uv venv simenv --python 3.12
```

```bash
uv pip install -p simenv/bin/python -r sim/requirements.txt
```

```bash
sh sim/build_controllers.sh
```

**See every line that changed in the flight code:**

```bash
git diff --no-index src/StateMachine.cpp firmware_proposal/StateMachine.cpp
```

**Check that the recorded results are real.** This flies 108 simulated flights and takes seconds.

```bash
simenv/bin/python sim/run_batch.py single --procs 4
```

```bash
git diff --stat sim/results/single.csv
```

No output means your results match the saved ones exactly. Another kind of computer may differ in the last digits.

| Code | Should touch the balloon |
|---|---:|
| `delivered`, the current code | 0 of 27 |
| `pitch_fix_only` | 0 of 27 |
| `no_commit` | 3 of 27 |
| `proposed` | 27 of 27 |

**Change one number.** This builds your own version, called `mine`, with a 1 second timer instead of 2.

```bash
sh sim/build_controllers.sh -DCOMMIT_MS_VALUE=1000
```

```bash
simenv/bin/python sim/run_batch.py mine --procs 4
```

It still touches 27 of 27, but `contact_before_turn` drops to 0. The blimp now starts turning before it arrives. One score can hide what another one shows.

## Is the test any good?

![Contact rate against balloon height for the proposed code and for the same code with a bug](images/test-catches-bug.png)

We reversed the up and down steering on purpose. The simple test still passed 18 of 27 flights. Moving the balloon to nine heights made the bug obvious. The proposed fix touched the balloon at every height, so it really does steer. Practice T14 shows you how to repeat this.

## How to read a test result

- **What was compared?** Only one thing should differ between the two runs.
- **How many tries?** 27 of 27 says more than 3 of 3.
- **Who picked the settings?** This fix was tuned in the same simulator that tests it. That is like writing your own exam.
- **What was not tested?** No real motor, camera or air. No version finishes a full course.
- **Could a broken version pass?** If you have not checked, you do not know.

## Before you approve

- [ ] I ran the tests and got the same numbers.
- [ ] I can explain each change in my own words.
- [ ] I put in a bug and a test caught it.
- [ ] I traced at least three numbers to a source, or marked them as assumed.
- [ ] Someone who knows the hardware checked the motor directions.
- [ ] The first flight is tethered and supervised.

## Learn more

- [Google: what to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html)
- [GitHub: about pull request reviews](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews)
- [MIT: The Missing Semester, for the terminal, git and debugging](https://missing.csail.mit.edu/)
