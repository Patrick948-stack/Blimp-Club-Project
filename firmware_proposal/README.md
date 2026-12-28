# Proposed flight code

A replacement for `StateMachine` in [`src`](../src). **It has not been reviewed or flown.** Track it in [#1](https://github.com/Patrick948-stack/Blimp-Club-Project/issues/1).

<p>
<picture>
  <source media="(prefers-color-scheme: light)" srcset="../docs/readme-assets/contacts-light.svg">
  <img src="../docs/readme-assets/contacts-dark.svg" width="100%" alt="Simulated contacts: current code 0 of 27, steering fix 0 of 27, gentler turns and speed 3 of 27, keep going until contact 27 of 27">
</picture>
</p>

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
