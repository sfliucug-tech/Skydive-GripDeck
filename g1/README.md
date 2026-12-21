# G1 · Where the study began

We built the G1 experiments on **[Skydive-Humanoid by Shengqian Chen](https://github.com/ShengqianChen/Skydive-Humanoid)**. The upstream project provided the G1 simulation, browser-control architecture, controller integration, original scene assets and recording tools. Our pinned reference is [d44abb3](https://github.com/ShengqianChen/Skydive-Humanoid/tree/d44abb3de723d0de91893a589eece384d15d820a). Thank you to the original author and to [Archon Robotics](https://github.com/ArchonRobotics/anchor) for Anchor 1.

[Upstream attribution and model terms](https://github.com/ShengqianChen/Skydive-Humanoid/blob/d44abb3de723d0de91893a589eece384d15d820a/NOTICE.md) · [Software license](notices/UPSTREAM-LICENSE) · [Model license](notices/Anchor1-weight-license.txt)

![G1 round 30, a successful recovery on the third closure](recovery.gif)

**Round 30** shows the simulated right hand recovering from two incomplete closures. This clip shows the simulator recorder, not the agent's screen.

## Two observation conditions

| Folder | Operator view | Evidence |
|---|---|---|
| [bench30](bench30) | Head RGB-D plus two calibrated simulation views | 25 of 30 lifts, including 7 of 10 on new can positions |
| [head-rgb](head-rgb) | Head RGB by default. Optional simulated depth from the same viewpoint | Software tests only. Autonomous performance has not yet been measured |

The 30 historical trials used a fixed stance and 20 distinct can locations. The first two batches scored 9/10 each at matched positions. Ten new positions scored 7/10. A pass required a stable lift of at least 30 mm for 0.50 s, a can centre above 825 mm and thumb contact plus at least two other digits. Earlier sessions on this machine included a demonstration. We cannot exclude carryover. No result here is a real-robot result. Do not pool these trials with the 280 Sawyer and Fetch episodes.

[Recorded commands](bench30/task.txt) · [Per-trial results](bench30/逐轮结果.csv) · [Events](bench30/rounds) · [中文报告](bench30/实验报告.md)

## Optional simulation

Use an independent environment because these experiments require a different MuJoCo version. The upstream kit contains noncommercial model weights and model-specific metadata. Review its terms before downloading or running it. Skydive-GripDeck does not distribute that kit. The following commands assume a Unix-like system and start from the Skydive-GripDeck repository root.

```bash
python3.12 -m venv g1/.venv
source g1/.venv/bin/activate
python -m pip install -r g1/requirements.txt
git clone https://github.com/ShengqianChen/Skydive-Humanoid.git g1/upstream
git -C g1/upstream checkout --detach d44abb3de723d0de91893a589eece384d15d820a
python g1/link_assets.py g1/upstream
cd g1/head-rgb
python -m unittest -v
python server.py --open
```

The head-only console listens on loopback port 18770. Third-person video is an evaluation artifact. Simulated hand contact and task labels are still present. An RGB view alone does not establish equivalence to actual hardware.

For a fresh historical-protocol session, copy the bench30 directory separately, excluding the archived rounds and recordings. Create an empty rounds directory, link the upstream kit there, then run `python bench.py A` from that copy. Keep the archived evidence untouched. The low-level controller, contact checks, recorder and original tests derive from Skydive-Humanoid. Changes include finer translations and wrist increments, feedback, a hold check and a local-only evaluation runner. The frozen-original checksum list records the experimental files before attribution headers were added. The second list covers the distributed versions.
