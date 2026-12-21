<p align="center"><img src="docs/wordmark.svg" alt="GripDeck · A robot simulator for agents that use a browser" width="100%"></p>

**GripDeck is a browser-based robot simulator for testing AI agents.** Give an agent a goal like “move the block to the target.” It looks at the camera views, clicks the controls and checks what moved. If the block slips, you can replay the run, stop just before the drop and try a different move yourself.

If you build agents, you can see where a decision went wrong. If you design controls, you can test whether a different interface helps the same agent. **All 14 tasks run locally** without a physical robot. You can operate the panel yourself or start a browser agent separately. We used ChatGPT Skydive.

**[Watch 9 demos](https://sfliucug-tech.github.io/GripDeck/?lang=en)**　·　[Try it locally](#quick-start)　·　[Explore the data](docs/study.md)　·　[简体中文](README.zh-CN.md)

## Why test the controls?

We started by trying to pick up a can with a simulated G1 in [Shengqian Chen’s Skydive-Humanoid](https://github.com/ShengqianChen/Skydive-Humanoid). We thought smaller movements would help the agent line up its hand. We added 1, 2 and 5 mm increments. Across [30 trials](g1/bench30/summary.json), **Skydive never used any of them**.

That led to a different question. If the agent can see where it wants the gripper to go, why make it translate that location into a sequence of button presses? We tested two interfaces on Sawyer and Fetch, matching the robot, starting state, views and action budget within each pair.

| Step · left | Point · right |
|---|---|
| Choose a distance, then move along one axis at a time. | Keep those buttons and add a click in the top or front view to move along two axes at once. |

<p align="center"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=en#transfer"><img src="docs/films/transfer.gif" width="840" alt="Two Sawyer runs from the same starting state. Step loses the object during transfer. Point delivers it."></a><br><sub>Same Sawyer arm, same block, same target · Seed 1512 · Slowed simulation replay · <a href="https://sfliucug-tech.github.io/GripDeck/?lang=en#transfer">Watch in HD</a></sub></p>

Watch the hand after it lifts the object. In [Step #158](study/runs/C/46-pick-place-v3-step-f67e93.jsonl), it falls during the seventh command. The gripper opens on the eighth. In [Point #144](study/runs/C/32-pick-place-v3-point-409be4.jsonl), the agent delivers it in six commands.

## Three ways to use GripDeck

- **Design a better control panel.** Run both interfaces from a [matched starting state](study/pairs.csv). Compare how many commands the agent uses and whether it finishes the task.
- **Debug a decision.** Restore the moment before command seven and try another move. GripDeck checks the replay against the original simulator state and preserves the remaining simulation time. [Try the branch below](#quick-start).
- **Check whether success lasts.** A puck can enter the target and slide straight through it. Inspect [the success signal over time](study/retention.csv) alongside the video, then choose a criterion that fits your task.

## Did pointing help across tasks?

**The agent used fewer commands. The evidence for more successful attempts was inconclusive.** We ran 280 episodes across Sawyer and Fetch, using 112 for development and reserving 168 for evaluation after the interface was fixed.

| Held-out comparison · 84 matched pairs | Step | Point available |
|---|---:|---:|
| Mean motion commands per episode | 8.98 | **7.68** |
| Success held for at least 0.10 seconds | 70/84 (83.3%) | 74/84 (88.1%) |

Point used **1.30 fewer motion commands** on average. That measures actions sent to the simulator, not time spent thinking or selecting controls. Seven pairs passed only with Point, three only with Step. One screen agent ran the study, so results may differ for other agents.

<details>
<summary>See the task breakdown, uncertainty and failure cases</summary>

![Sustained success across 14 tasks](study/paired.svg)

The 95% hierarchical bootstrap interval for Point minus Step was −2.39 to −0.25 commands and −3.57 to +14.29 percentage points for success (exact two-sided McNemar p = 0.344). The two hardest held-out tasks were sliding the puck (1/12) and opening a hinged door (6/12).

[Study design and limits](docs/study.md) · [Per-task results](study/by_task.csv) · [All 280 traces](study/runs/) · [Replay checks](study/replay.txt)

</details>

## Quick start

Use Python 3.12 and an OpenGL display. We tested on Apple Silicon. The following commands open the scene shown above.

```bash
git clone https://github.com/sfliucug-tech/GripDeck.git
cd GripDeck
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m gripdeck --task pick-place-v3 --seed 1512 --mode point --open
```

On the [local panel](http://127.0.0.1:18771/), the cyan cross marks the gripper and the amber ring marks the goal. Hover over a view to preview a move, then click to send it. **You choose where to move.** The simulator caps each request at 120 mm and never snaps to the object. The hover preview was added after the study.

**Want to take over just before the drop?** Stop the server with Ctrl+C, then run the following command. The arm resumes after the first six recorded commands. You decide what happens next.

```bash
python -m gripdeck --fork study/runs/C/46-pick-place-v3-step-f67e93.jsonl --at 6 --mode point --open
```

[Run your own comparison](docs/first-experiment.md) · [Reproduce the study](docs/study.md#reproduction) · [Original Skydive prompt](study/prompt.txt)

## More experiments to watch

<table>
<tr>
<td width="50%"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=en#hinge"><img width="100%" src="docs/films/hinge.gif" alt="Door-opening comparison"><br><b>Can the gripper follow a moving handle?</b></a></td>
<td width="50%"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=en#fork"><img width="100%" src="docs/films/fork.gif" alt="Two continuations of a push"><br><b>Can a second attempt recover from the same state?</b></a></td>
</tr>
<tr>
<td width="50%"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=en#button"><img width="100%" src="docs/films/button.gif" alt="A transient press and a sustained press"><br><b>Did the button stay down?</b></a></td>
<td width="50%"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=en#g1"><img width="100%" src="g1/recovery.gif" alt="G1 grasps a can after two misses"><br><b>How did G1 recover after two misses?</b></a></td>
</tr>
</table>

[All 9 demos](https://sfliucug-tech.github.io/GripDeck/?lang=en) · [How the clips were made](docs/films/README.md) · [Download the video archive](https://github.com/sfliucug-tech/GripDeck/releases/download/v0.2.0/GripDeck-Media.zip)

## Origins and scope

The [G1 track](g1/README.md) extends **[Skydive-Humanoid by Shengqian Chen](https://github.com/ShengqianChen/Skydive-Humanoid)**. Its 30 historical multi-view trials and the [earlier pilot](docs/results.md) are separate from the 280-episode study. The later head-camera-only G1 variant has no autonomous score.

We built the Sawyer and Fetch evaluation using [Meta-World](https://github.com/Farama-Foundation/Metaworld), [Gymnasium-Robotics](https://github.com/Farama-Foundation/Gymnasium-Robotics) and [MuJoCo](https://github.com/google-deepmind/mujoco). GripDeck is simulation-only. It includes no hardware drivers or G1 policy weights. The upstream weights have separate noncommercial terms.

[Upstream credit and BibTeX](docs/related-work.md) · [Cite GripDeck](CITATION.cff) · [Contribute](CONTRIBUTING.md) · [Apache-2.0](LICENSE) · [Third-party notices](NOTICE)
