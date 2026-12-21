# Does a point-and-move option help a screen agent?

[Study manifest](../study/manifest.json) · [Per-episode results](../study/metrics.csv) · [Matched pairs](../study/pairs.csv) · [Analysis](../analysis280.py) · [中文全文](../study/主报告.md)

## Experimental unit

The unit is a pair of episodes with one task and one reset seed. Both modes receive the same calibrated overhead, frontal and oblique views. The gripper centre and, on spatial tasks, the desired goal are projected into the orthographic views. Neither mode receives the achieved object pose, a suggested move or a grasp macro. Step has six signed direction buttons, six increments and open, close and hold controls. Point adds a two-axis image click. It leaves the original buttons available.

The screen operator was ChatGPT Skydive on an Apple M1 Mac, in Chrome at 75% zoom. Each phase used the [same instructions](../study/prompt.txt). The software runs the simulation and checks completion. The operator chose the commands. The actor label is self-reported. No hidden model state, account tier or exact model build was controlled. Session interruptions were logged in the [operator notes](../study/session.md). The study manifest was recorded locally in advance and has no independent preregistration timestamp.

## Split and scoring

| Phase | Reset pairs | Sustained | Purpose |
|---|---:|---:|---|
| A | 28 | 46 / 56 | Baseline |
| B | 28 | 51 / 56 | UI development |
| C | 84 | 144 / 168 | Frozen evaluation on new seeds |

Ten blocks each included 14 tasks, then the same 14 tasks with interface modes swapped. The first interface alternates across tasks and blocks. Among the 84 held-out pairs, each mode appeared first 42 times. Development added finger contact, finger-pad spacing, prior movement and low-travel feedback. Phases B and C used identical instrument and web files. Comparing A to B alone cannot isolate the effect of feedback, because seeds and exposure changed.

Episodes have a ceiling of 18 motion commands. Native horizons are 500 steps for Sawyer and 50 for Fetch. **Ever** means that the environment returned a success flag on at least one native step. **Sustained** requires a consecutive run of successful native steps covering 0.10 s at a command endpoint. A successful endpoint can receive a zero-translation check within the native budget. See [the full timing contract](protocol.md). This differs from the [official Meta-World evaluation](https://metaworld.farama.org/evaluation/evaluation/).

## Held-out findings

![Step and Point outcomes by task](../study/paired.svg)

Of 84 matched pairs, 67 passed both ways, seven passed only with Point, three passed only with Step and seven failed both ways. The Point–Step difference in sustained success was +4.76 percentage points (95% interval −3.57 to +14.29, exact two-sided McNemar p = 0.344). Ten discordant pairs provide limited evidence about a difference.

Point consumed 645 motion commands and Step consumed 754. Point averaged 1.30 fewer commands per episode (95% interval for Point minus Step −2.39 to −0.25). Among pairs successful both ways, the mean difference was −1.10. Counts exclude selecting a step size and do not measure wall-clock time. Native steps have different durations across robots. The [sensitivity tables](../study/sensitivity.json) give per-robot totals.

The percentile intervals use 20,000 hierarchical bootstrap replicates, sampling tasks with replacement and then six within-task pairs with replacement. Dependencies across episodes from the same operator and from prior exposure remain possible. All held-out Point episodes used the image control at least once. The second exposure to a scene underperformed the first by 7.14 points across these pairs.

## What the success flag missed

- **Trial 138** reached its goal and lifted the object 226.5 mm. A strict nonpositive-contact-distance rule failed. Under the simulator's [contact margin](https://mujoco.readthedocs.io/en/3.3.0/computation/index.html#contact), bilateral force can be positive at a small positive separation. We retained the original result and ran a separate [force check](../study/force.csv) across all 40 transport trials.
- **Trial 158** lifted the object before it fell during transfer. The downward return preceded the first release command. Its paired Point episode, 144, completed in six commands.
- **Trial 206** was the only sustained FetchSlide success in all 20 attempts. One more simulated step moved the puck out of tolerance.

Of 40 transport trials across all phases, 39 reached their task goal, 39 met the geometric lift criterion and 38 met both. The post hoc force check gave 40/40. It cannot replace the frozen success outcome. The goal was already satisfied on reset for one development pair. Excluding it leaves 239 sustained successes in 278 episodes and does not change the held-out comparison.

A separate offline continuation of successful states applied zero translation with unchanged grip for approximately 0.50 s. Of 241 sustained episodes, 208 retained success, 30 lost it and three ran out of native time. An offline continuation cannot tell us what the agent would have done next. [Per-episode continuation data](../study/retention.csv)

## Reproduction

Install from the repository root using the [quick start](../README.md#quick-start). The core engine is pinned to its 0.1.0 revision for replay. The v0.2.0 research release adds the 280-episode study, candidate panel and G1 materials.

```bash
python -m gripdeck --verify study/runs/*/*.jsonl
python analysis280.py
python -m pytest -q
```

Replay uses the logged commands and compares native action vectors, per-tick success and selected state digests. It needs no model access. For end-to-end regeneration with video checks, download [GripDeck-Media.zip](https://github.com/sfliucug-tech/Skydive-GripDeck/releases/download/v0.2.0/GripDeck-Media.zip) to the checkout. Extract from the repository root. An empty desktop environment may need Xvfb or EGL.

```bash
unzip -n GripDeck-Media.zip
bash reproduce.sh
```

Open `study/index.html` locally to view the 280 videos by task, seed and interface. The G1 viewer is `g1/bench30/复盘.html`. The archive contains 280 study clips, 30 G1 clips and two montages. The recordings show simulator output, not the operator’s desktop.

To repeat the complete experiment with a new operator, work in a separate clone. Move `study/runs` and `study/checked` aside first. Start `python study280.py A`, then `python feedback280.py B`, then `python feedback280.py C`, one server at a time. Use the same port, 18775, and refresh the browser at each phase boundary. The original 18-command budget and manifest are fixed. For research changes, retain separate experiment identifiers and do not overwrite the reference data.
