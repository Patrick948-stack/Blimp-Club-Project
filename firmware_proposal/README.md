# Proposed flight code

The *state machine* is the part of the code that decides what the blimp does next. This is my replacement for the one in [`src`](../src), which comes from the [original project](https://github.com/David-Cai-Liang/ESP-FLY-BLIMP-WITH-CAM/tree/e8d1a03edb6ff802fc1af54c7e0d5bed915bab94) as it was on September 15, 2026. **It has not been reviewed or flown.** Track it in [#1](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/1).

<img src="../docs/readme-assets/bug.svg" width="100%" alt="The old code pushes up and sails over a low balloon. The fix pushes down and lines up.">

<p>
<picture>
  <source media="(prefers-color-scheme: light)" srcset="../docs/readme-assets/contacts-light.svg">
  <img src="../docs/readme-assets/contacts-dark.svg" width="100%" alt="Simulated contacts: original code 0 of 27, steering fix 0 of 27, gentler turns and speed 3 of 27, keep going until contact 27 of 27">
</picture>
</p>

Power runs from 0 (off) to 255 (full). *Damping* is how hard the blimp resists spinning.

| Change | Before | After |
|---|---|---|
| Up and down steering | Could only climb | Climbs and descends |
| When to turn | As soon as the balloon looks big | 2 s later, after contact |
| Constant upward push | 20 | 0, to be trimmed on the real blimp |
| Forward power | 40 | 30 |
| Turn damping while tracking | 5 | 100 |
| Turn damping while turning | 5 | 40 |
| Turn accuracy | Stops up to 18 degrees short | Stops within about 5 degrees |

Each change is marked `REV D PROPOSAL` in the code. See them all:

```bash
git diff --no-index src/StateMachine.cpp firmware_proposal/StateMachine.cpp
```

It also needs a one-line fix in `blimp.ino` ([#2](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/2)).

**Still missing:** a real search ([#3](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/3)), a turn time limit ([#4](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/4)) and tolerance for lift errors ([#5](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/5)).

[Code review guide](../docs/CODE_REVIEW.md) · [Back to the project](../README.md)
