<p align="center"><img src="docs/wordmark.svg" alt="Skydive-GripDeck · Testing ChatGPT Skydive on simulated robots" width="100%"></p>

**Can ChatGPT Skydive operate a robot just by looking at a screen and clicking?** We gave it a simulated arm, a browser and a goal like “open the drawer.” Skydive chose each move from the camera views and feedback on the page. We gave it no sequence of actions and trained no new robot policy.

**Skydive-GripDeck is an independent, open-source lab for testing that idea.** Run 14 tasks on your laptop, compare two ways to control the same arm, or take over a recorded failure one move before the object slips. Try the controls yourself or bring another browser agent. No physical robot required.

**[▶ Watch 9 demos](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en)**　·　[Run locally](#quick-start)　·　[Explore 280 trials](docs/study.md)　·　[简体中文](README.zh-CN.md)

⭐ **Want more Skydive robotics experiments?** [Star Skydive-GripDeck](https://github.com/sfliucug-tech/Skydive-GripDeck) or [suggest the next task](https://github.com/sfliucug-tech/Skydive-GripDeck/issues/new?title=Task%20idea%3A%20).

<p align="center"><a href="https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en"><img src="docs/demo.gif" width="812" alt="ChatGPT Skydive · Sawyer &amp; Fetch · MuJoCo"></a><br><sub>Four pilot runs in MuJoCo · Slowed simulation footage</sub></p>

## Why test the controls?

We started by trying to pick up a can with a simulated G1 in [Shengqian Chen’s Skydive-Humanoid](https://github.com/ShengqianChen/Skydive-Humanoid). We thought smaller movements would help the agent line up its hand. We added 1, 2 and 5 mm increments. Across [30 trials](g1/bench30/summary.json), **Skydive never used any of them**.

That led to a different question. If the agent can see where it wants the gripper to go, why make it translate that location into a sequence of button presses? We tested two interfaces on Sawyer and Fetch, matching the robot, starting state, views and action budget within each pair.

| Step · left | Point · right |
|---|---|
| Choose a distance, then move along one axis at a time. | Keep those buttons and add a click in the top or front view to move along two axes at once. |

<p align="center"><a href="https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#transfer"><img src="docs/films/transfer.gif" width="840" alt="Two Sawyer runs from the same starting state. Step loses the object during transfer. Point delivers it."></a><br><sub>Same Sawyer arm, same block, same target · Seed 1512 · Slowed simulation replay · <a href="https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#transfer">Watch in HD</a></sub></p>

Watch the hand after it lifts the object. In [Step #158](study/runs/C/46-pick-place-v3-step-f67e93.jsonl), it falls during the seventh command. The gripper opens on the eighth. In [Point #144](study/runs/C/32-pick-place-v3-point-409be4.jsonl), the agent delivers it in six commands.

## Three ways to use Skydive-GripDeck

- **Design a better control panel.** Run both interfaces from a [matched starting state](study/pairs.csv). Compare how many commands the agent uses and whether it finishes the task.
- **Debug a decision.** Restore the moment before command seven and try another move. Skydive-GripDeck checks the replay against the original simulator state and preserves the remaining simulation time. [Try the branch below](#quick-start).
- **Check whether success lasts.** A puck can enter the target and slide straight through it. Inspect [the success signal over time](study/retention.csv) alongside the video, then choose a criterion that fits your task.

## Did pointing help across tasks?

**Skydive used 14.5% fewer motion commands when it could point.** The difference in success rates was less clear. We ran 280 episodes on 14 tasks. After 112 baseline and development runs, we froze the interface and tested 84 new starting states twice each.

| Held-out evaluation · 84 matched pairs | Step | Point available | Point − Step |
|---|---:|---:|---:|
| Mean motion commands per episode | 8.98 | **7.68** | −1.30 |
| Total motion commands | 754 | **645** | −109 |
| Reached the goal at least once | 71/84 (84.5%) | 75/84 (89.3%) | +4.76 pp |
| Sustained success for ≥0.10 s | 70/84 (83.3%) | 74/84 (88.1%) | +4.76 pp |

**Where did the savings come from?** Point used fewer commands in 55 pairs, the same number in 14 and more in 15. For Sawyer pick-and-place, the average fell from 10.67 to 6.00. For sliding a window open, it rose from 6.33 to 8.00. Motion commands exclude selecting a step size and waiting for the agent to think.

<details>
<summary><b>Which tasks benefited? All 14 tasks, with videos</b></summary>

Each row covers six matched starting states, with one run per interface per state. Command averages include failures. Linked task names open selected replays.

| Robot | Task | Step passed | Point passed | Step commands | Point commands |
|---|---|---:|---:|---:|---:|
| Sawyer | Reach | 6/6 | 6/6 | 4.17 | 3.50 |
| Sawyer | Push a puck | 5/6 | 6/6 | 12.33 | 9.83 |
| Sawyer | [Pick and place ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#transfer) | 5/6 | 6/6 | 10.67 | 6.00 |
| Sawyer | [Open a drawer ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#drawer) | 6/6 | 6/6 | 9.50 | 6.00 |
| Sawyer | Close a drawer | 6/6 | 6/6 | 3.83 | 4.50 |
| Sawyer | Press a front button | 6/6 | 6/6 | 6.67 | 5.00 |
| Sawyer | [Press a top button ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#button) | 5/6 | 6/6 | 13.00 | 10.83 |
| Sawyer | Press a coffee machine button | 6/6 | 6/6 | 6.00 | 4.67 |
| Sawyer | Slide a window open | 6/6 | 6/6 | 6.33 | 8.00 |
| Sawyer | [Open a hinged door ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#hinge) | 2/6 | 4/6 | 16.67 | 16.17 |
| Fetch | Reach | 6/6 | 6/6 | 2.83 | 2.00 |
| Fetch | [Push a block ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#push) | 4/6 | 4/6 | 10.00 | 8.83 |
| Fetch | [Pick and place ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#lift) | 6/6 | 6/6 | 10.17 | 8.17 |
| Fetch | [Slide a puck ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#slide) | 1/6 | 0/6 | 13.50 | 14.00 |

Eight tasks passed in all 12 attempts. Sliding the puck (11 failures) and opening the hinged door (6 failures) accounted for **17 of the 24 held-out failures**.

![Sustained success across the 14 held-out tasks](study/paired.svg)

[Task data](study/by_task.csv) · [Matched pairs](study/pairs.csv)

</details>

<details>
<summary><b>How consistent was the advantage? Pair outcomes and uncertainty</b></summary>

| Outcome from the same start | Pairs |
|---|---:|
| Both passed | 67 |
| Only Point passed | 7 |
| Only Step passed | 3 |
| Neither passed | 7 |

Even among the 67 pairs in which both passed, Point averaged 1.10 fewer commands. The agent used the image control at least once in all 84 Point episodes.

Across all held-out pairs, the 95% hierarchical bootstrap interval for Point minus Step was **−2.39 to −0.25 commands**. For sustained success, it spanned **−3.57 to +14.29 percentage points** (two-sided exact McNemar *p* = 0.344). With only ten pairs differing in outcome, this study does not establish a success-rate gain. A single screen agent ran the trials, and earlier attempts may have influenced later ones.

[Analysis and limitations](docs/study.md) · [Summary statistics](study/summary.json)

</details>

<details>
<summary><b>Did the object stay in place? Grasp and persistence checks</b></summary>

Across the 40 pick-and-place episodes in all phases, **39 reached sustained task success and 39 met the geometric lift criterion. Only 38 met both.** A geometric lift requires contact with both fingers while the object stays at least 30 mm above its initial height for 0.10 s.

- [Trial 158 · Lifted, then dropped](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#transfer). The object rose 81.1 mm but slipped during transfer.
- [Trial 138 · Delivered, but missed by the contact test](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#lift). A separate force check detected a loaded grip while the simulated contact distance was slightly positive.
- [Trial 206 · A puck that kept moving](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#slide). It passed the original test and left the target region one simulator step later.

We also replayed the 241 successful episodes offline, holding the grip unchanged with no further translation for about 0.50 s. **208 stayed successful, 30 lost success and 3 ran out of simulator time.** This extra check did not change the original scores.

[Grasp data](study/grasp.csv) · [Force audit](study/force.csv) · [Persistence audit](study/retention.csv)

</details>

<details>
<summary><b>How do the 280 episodes break down? Baseline, development and held-out results</b></summary>

| Phase | Step sustained | Point sustained | Combined | Mean commands |
|---|---:|---:|---:|---:|
| Baseline | 23/28 | 23/28 | 46/56 (82.1%) | 8.79 |
| Interface development | 26/28 | 25/28 | 51/56 (91.1%) | 8.25 |
| Held-out evaluation | 70/84 | 74/84 | 144/168 (85.7%) | 8.33 |
| All phases | 119/140 | 122/140 | **241/280 (86.1%)** | 8.40 |

The agent issued 2,353 motion commands. The native success signal appeared in 245 episodes, including four that did not sustain it. One development pair already satisfied the goal at reset. Removing it gives 239/278 overall and leaves the held-out comparison unchanged. The phases used different seeds, so their scores cannot isolate the effect of the redesign.

[Episode data](study/metrics.csv) · [All 280 traces](study/runs/) · [Replay checks](study/replay.txt) · [Reset audit](study/initial.csv)

</details>

## Quick start

The project was formerly called GripDeck. Its Python package and command remain `gripdeck`. Skydive is an external operator and this project is not affiliated with OpenAI.

Use Python 3.12 and an OpenGL display. We tested on Apple Silicon. The following commands open the scene shown above.

```bash
git clone https://github.com/sfliucug-tech/Skydive-GripDeck.git
cd Skydive-GripDeck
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
<td width="50%"><a href="https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#hinge"><img width="100%" src="docs/films/hinge.gif" alt="Door-opening comparison"><br><b>Can the gripper follow a moving handle?</b></a></td>
<td width="50%"><a href="https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#fork"><img width="100%" src="docs/films/fork.gif" alt="Two continuations of a push"><br><b>Can a second attempt recover from the same state?</b></a></td>
</tr>
<tr>
<td width="50%"><a href="https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#button"><img width="100%" src="docs/films/button.gif" alt="A transient press and a sustained press"><br><b>Did the button stay down?</b></a></td>
<td width="50%"><a href="https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#g1"><img width="100%" src="g1/recovery.gif" alt="G1 grasps a can after two misses"><br><b>How did G1 recover after two misses?</b></a></td>
</tr>
</table>

[All 9 demos](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en) · [How the clips were made](docs/films/README.md) · [Download the video archive](https://github.com/sfliucug-tech/Skydive-GripDeck/releases/download/v0.2.0/GripDeck-Media.zip)

## Origins and scope

The [G1 track](g1/README.md) extends **[Skydive-Humanoid by Shengqian Chen](https://github.com/ShengqianChen/Skydive-Humanoid)**. Its 30 historical multi-view trials and the [earlier pilot](docs/results.md) are separate from the 280-episode study. The later head-camera-only G1 variant has no autonomous score.

We built the Sawyer and Fetch evaluation using [Meta-World](https://github.com/Farama-Foundation/Metaworld), [Gymnasium-Robotics](https://github.com/Farama-Foundation/Gymnasium-Robotics) and [MuJoCo](https://github.com/google-deepmind/mujoco). Skydive-GripDeck is simulation-only. It includes no hardware drivers or G1 policy weights. The upstream weights have separate noncommercial terms.

[Upstream credit and BibTeX](docs/related-work.md) · [Cite Skydive-GripDeck](CITATION.cff) · [Contribute](CONTRIBUTING.md) · [Apache-2.0](LICENSE) · [Third-party notices](NOTICE)
