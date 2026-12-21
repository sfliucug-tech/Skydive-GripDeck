<p align="center"><img src="docs/wordmark.svg" alt="GripDeck — paired controls for screen-based robot manipulation" width="100%"></p>

<p align="center"><b><a href="https://sfliucug-tech.github.io/GripDeck/?lang=en">▶ Watch all 9 demos</a></b>　·　<a href="README.zh-CN.md">简体中文</a>　·　<a href="#quick-start">Quick start</a>　·　<a href="docs/study.md">Study</a>　·　<a href="study/pairs.csv">Data</a>　·　<a href="CITATION.cff">Cite</a></p>

**Same robot. Same start. Both grippers lift the object. Only one delivers it.**

On the left, Skydive uses direction buttons. The object slips before the gripper opens. On the right, Skydive can also point in the camera view. It delivers the object in six commands. How often does that advantage hold up?

<p align="center"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=en#transfer"><img src="docs/films/transfer.gif" width="840" alt="Sawyer replay of matched trials 158 and 144"></a><br><sub>Sawyer · Seed 1512 · Slowed simulation replay　 ·　<a href="https://sfliucug-tech.github.io/GripDeck/?lang=en#transfer">Watch in HD</a>　 ·　<a href="study/runs/C/46-pick-place-v3-step-f67e93.jsonl">#158 Step</a>　 ·　<a href="study/runs/C/32-pick-place-v3-point-409be4.jsonl">#144 Point</a></sub></p>

**GripDeck** is an open-source testbed for measuring how control interfaces affect screen agents. ChatGPT Skydive chose the actions in our study using the visible browser controls. No robot-specific model was trained for these trials. We started from [Shengqian Chen’s Skydive-Humanoid](https://github.com/ShengqianChen/Skydive-Humanoid), extended the G1 simulator, and built a separate matched evaluation for Sawyer and Fetch.

## What GripDeck adds

| Research question | What you can do |
|---|---|
| **Did the interface matter?** | [Match the initial state](study/pairs.csv) across Step and Point. Each pair gets the same robot, cameras, seed and motion budget. Order is counterbalanced. |
| **Which decision changed the outcome?** | [Fork a replay](examples/README.md) at a chosen command. Resume with another operator or input mode, with the remaining simulator steps intact. |
| **Did the grasp hold?** | [Check what happened after success](study/retention.csv). Separate the environment’s success bit from continuous success, bilateral finger contact and offline persistence. |

## Watch the decisions

<table>
<tr>
<td width="50%" valign="top"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=en#hinge"><img width="100%" src="docs/films/hinge.gif" alt="Following a hinge"><br><b>▶ Following a hinge</b></a><br><sub>The same handle, two different paths.</sub></td>
<td width="50%" valign="top"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=en#fork"><img width="100%" src="docs/films/fork.gif" alt="Replay from command 7"><br><b>▶ Replay from command 7</b></a><br><sub>Two continuations of one pilot state.</sub></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=en#button"><img width="100%" src="docs/films/button.gif" alt="Touch versus hold"><br><b>▶ Touch versus hold</b></a><br><sub>Both touch the button. Only one sustains it.</sub></td>
<td width="50%" valign="top"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=en#g1"><img width="100%" src="g1/recovery.gif" alt="G1 recovers on attempt three"><br><b>▶ G1 recovers on attempt three</b></a><br><sub>A separate multi-view simulation.</sub></td>
</tr>
</table>

[Push a block](https://sfliucug-tech.github.io/GripDeck/?lang=en#push)　 ·　[Open a drawer](https://sfliucug-tech.github.io/GripDeck/?lang=en#drawer)　 ·　[Inspect a lift](https://sfliucug-tech.github.io/GripDeck/?lang=en#lift)　 ·　[Catch a sliding puck](https://sfliucug-tech.github.io/GripDeck/?lang=en#slide)

The nine clips are selected examples. The paired films are rendered from recorded simulation actions, with slower playback and a final-frame hold. The decision fork and G1 demo are outside the 280-episode study. [How the films were made](docs/films/README.md).

## What changed when the agent could point?

**280 episodes · 14 tasks · 140 matched pairs.** We used 112 episodes for baseline and development, then froze the panel for 168 episodes on new seeds. Across all 40 transport trials, 39 reached the task goal and 39 met the geometric lift test. The two checks differed in [two revealing cases](docs/study.md#what-the-success-flag-missed).

Across **84 held-out pairs**, access to point-and-move reduced the average number of motion commands by **1.30**. The difference in sustained success was less certain. Sliding a puck remained difficult even when the agent could point directly at the workspace.

| Frozen evaluation | Step | Point available | Point − Step |
|---|---:|---:|---:|
| Sustained success | 70/84 · 83.3% | 74/84 · 88.1% | +4.76 pp |
| Motion commands per episode | 8.98 | 7.68 | −1.30 |
| Passed only in this condition | 3 | 7 | 10 discordant pairs |

The 95% hierarchical bootstrap interval for the success difference spans **−3.57 to +14.29 percentage points**. The two-sided exact McNemar test gives *p* = 0.344. The interval for mean command count spans −2.39 to −0.25. One operator completed these trials under a custom protocol. The results do not establish a general advantage or an official benchmark ranking.

<details>
<summary><b>Explore all 14 tasks, from sliding a puck to opening a hinged door</b></summary>

![Held-out paired task results](study/paired.svg)

[Per-task counts](study/by_task.csv) · [Per-episode audit](study/metrics.csv) · [中文研究报告](study/主报告.md)

</details>

## Quick start

The current sandbox previews the requested displacement on hover. A dashed line ends at the capped command position. The live readout reports the measured displacement after the move. The original study panels remain [frozen](ui/) and do not include this preview.

Use Python 3.12 with an OpenGL display. Tested on Apple Silicon. On Linux, a virtual display with Mesa and Xvfb is an option.

```bash
git clone https://github.com/sfliucug-tech/GripDeck.git
cd GripDeck
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m gripdeck --open
```

Choose a task, seed and mode at [the local console](http://127.0.0.1:18771/). The cyan cross marks the gripper. The amber ring projects the desired goal where applicable. Both modes share these cues. Point converts a click into a relative translation capped at 120 mm. There is no object snapping, task-specific trajectory or model endpoint in the control panel.

A human can use the same controls. For a screen agent, start it separately and give it a goal. The [study prompt](study/prompt.txt) records the original instructions. Changing the CLI actor label only changes metadata.

## Three ways to investigate a failure

**1. Compare two interfaces.** This generates a fresh study. Each task appears in both modes and the initial mode alternates between tasks.

```bash
python -m gripdeck --pair FetchReach-v4 drawer-open-v3 --seed 71 --out trial --open
# When the final episode ends, exit the server with Ctrl+C.
python -m gripdeck.report trial
```

Open `trial/index.html` to compare clips, commands and native actions. Use a fresh output directory per replicate.

**2. Replay the recorded actions.** Each trace records native control vectors, success flags and state digests. Replay requires the simulator dependencies and no model access.

```bash
python -m gripdeck --verify study/runs/*/*.jsonl
```

**3. Branch at a decision.** In this [pilot trace](examples/pairs/11-FetchPush-v4-point-8e4bf4.jsonl), a block entered its target too late to verify persistence. Restore the simulator after command seven and try a different continuation.

```bash
python -m gripdeck --fork examples/pairs/11-FetchPush-v4-point-8e4bf4.jsonl --at 7 --mode step --open
```

The branch retains the 24 native steps already spent. A [recorded continuation](examples/branch/01-FetchPush-v4-step-d608be.jsonl) reached sustained success at step 43 of 50. That branch is excluded from the main results.

## Evidence map

| Track | Included | Interpretation |
|---|---|---|
| [Main study](docs/study.md) | 14 tasks × 10 seeds × 2 interface conditions. All 280 traces and [analysis code](analysis280.py). | 56 baseline, 56 development and 168 held-out episodes. All 280 traces replayed successfully on the tested stack. |
| [Unitree G1](g1/README.md) | 30 historical can-lift trials and a separate head-RGB implementation. | 25/30 with auxiliary simulation cameras, including 7/10 at new positions. Head-only autonomous performance is unmeasured. |
| [Pilot](docs/results.md) | 28 episodes and one decision fork. | Used to develop the measurement tools. Excluded from the 280. |
| [Contact monitor](candidate.py) | Experimental UI for detecting interruptions in bilateral finger loading. | Offline checks only. Excluded from frozen evaluation. |

[Download the 312-video archive](https://github.com/sfliucug-tech/GripDeck/releases/download/v0.2.0/GripDeck-Media.zip) · [Reproduce the results](docs/study.md#reproduction) · [Contribute](CONTRIBUTING.md)

## Credit and license

Our starting point was **[Skydive-Humanoid](https://github.com/ShengqianChen/Skydive-Humanoid)** by **Shengqian Chen**. The optional G1 track adapts the simulation controller, original tests and video recorder at [revision d44abb3](https://github.com/ShengqianChen/Skydive-Humanoid/tree/d44abb3de723d0de91893a589eece384d15d820a). We thank the author for making this workflow available. Please cite the upstream project when using the G1 track.

GripDeck uses [Meta-World](https://github.com/Farama-Foundation/Metaworld), [Gymnasium-Robotics](https://github.com/Farama-Foundation/Gymnasium-Robotics) and [MuJoCo](https://github.com/google-deepmind/mujoco). Related work includes [VIA](https://arxiv.org/abs/2607.11119). Our focus is matched interface comparison, action-level replay and decision forks.

Source code is provided under [Apache-2.0](LICENSE). [Third-party notices](NOTICE) apply. No G1 policy weights, third-party meshes or hardware drivers are included. [Anchor 1](https://github.com/ArchonRobotics/anchor) has separate noncommercial terms for its released weights. This is an independent simulation study.
