# Evaluation protocol

## Research question

Holding the robot, simulator state, goal signal and display fixed, does access to a two-axis click change outcomes and action cost? Step has six signed Cartesian buttons, five to 120 mm, plus open, close and hold. Point adds a two-coordinate displacement in XY or XZ. A point is converted relative to the current projected tool centre with the orthographic camera scale, capped radially to 120 mm then rounded to whole millimetres. No trajectory is suggested. Native actions along each axis remain clipped to their valid range.

## Sampling and comparison

The CLI manifests live in [run.py](../gripdeck/run.py) and [the task catalog](../gripdeck/world.py). In each block task i uses the base seed plus i, starting at zero. The second pass keeps task order and seed and swaps the interface. Even-indexed tasks first use Step and odd-indexed ones first use Point. This balances first exposure across tasks. With one seed per task, carryover cannot be separated from interface effects. Use independent sessions, multiple seeds, randomized sequence order and preregistered comparisons for a full study.

The panel exposes images, tool-centre projections, requested gripper state, the previous measured displacement, and task feedback. A desired-goal ring appears on reach, push, slide and transport tasks, using the goal-observable task definition. Mechanism tasks show their native scene markers. The environment’s achieved object pose, displacement-to-object, rewards and recommended movements are not sent to the browser. The two orthographic cameras use fixed workspace framing and near clipping to reduce arm occlusion. The third view uses an oblique camera. This is a simulation-only assisted visual interface, not a wrist-camera benchmark.

## Physics and metrics

| Component | Meta-World | Gymnasium-Robotics |
|---|---|---|
| Construction | V3 goal-observable class with seed, then reset | Fetch v4 via gym.make, then seeded reset |
| Translation | Divide vector into at most 10 mm per axis per environment step, then 6 settling steps | Relative Cartesian command scaled by 50 mm, using the current gripper position to track the requested endpoint, with one correction step |
| Gripper | Held command, positive closes | Opposite sign, blocked by the environment on tasks without gripper control |
| Native success | info.success | info.is_success |
| Nominal budget | 500 steps | 50 steps |

Open, close and hold consume 18 motion steps plus six settling steps on Sawyer, three steps on Fetch. A native episode never runs beyond its own limit. The pilot uses an additional 18 movement-command ceiling. Changing the step size or language costs no simulator step. Actions are recorded immediately, with no retries removed. The first sustained endpoint ends a trial. An operator can end a trial early. Report early exits separately.

**Ever** means any native step returned success. **Sustained** means the command endpoint has a consecutive run of successful native steps spanning at least 0.10 s (8 Sawyer or 3 Fetch). Where necessary, the adapter extends a successful endpoint with zero translation and unchanged grip until confirmed, interrupted or out of steps. A task can have ever=true and sustained=false even with last=true. This criterion is deliberately different from the [Meta-World protocol](https://metaworld.farama.org/evaluation/evaluation/). The same 0.10 s rule does not measure long-term stability or prove a physical grasp. Placement and reach follow each environment's own tolerance.

The app samples MP4s at 20 playback frames per second, selecting every third Sawyer tick or each Fetch tick, plus episode boundaries as needed. Playback is illustrative. Use the tick records for timing. Session elapsed includes operator idle time and initial setup, so it is not a model latency measure.

## Reproducibility and forks

The reset record contains task ID, seed, mode, budget, versions, actor label and initial digest. Each move records the selected command, native control vector and binary success at each tick, end-effector displacement and post-command digest. The digest covers joint position and velocity, mocap pose, controls and the desired goal rounded to 8 decimals. It is a comparison aid, not proof of who operated the UI. Small solver differences across architectures can invalidate exact replay.

Verification recreates the episode on the installed stack, comparing native actions, success bits and post-command state. A fork first verifies the selected prefix, restores state by replay, and writes a separate trace containing the input prefix. Its budget of browser commands restarts, but the environment horizon does not. Forks are exploratory and excluded from the paired report. Open the report from a folder containing only trusted local traces from one experiment. No credentials, other app windows or desktop recordings are collected by the simulator.
