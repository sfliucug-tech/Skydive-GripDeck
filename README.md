# GripDeck

**How much does a screen agent’s control panel change its ability to manipulate objects?**

GripDeck pairs the same initial physics state with two browser interfaces, records the actual simulator actions, and lets you branch before a mistake. It runs locally against **14 tasks, two robot embodiments, and two MuJoCo benchmark suites**. Bring a human, Skydive, or another screen agent. No model endpoint is required by the simulator.

[中文说明](README.zh-CN.md) · [Protocol](docs/protocol.md) · [Pilot results](docs/results.md) · [Next experiment](docs/roadmap.md) · [Contributing](CONTRIBUTING.md)

![Sawyer and Fetch manipulating objects in four simulation episodes](docs/demo.gif)

*Four recorded Point trials, slowed for inspection. Clockwise from the top left: Sawyer pick and place, Fetch pick and place, opening a drawer, and sliding a window. These are third-person simulator views. The agent also sees two orthographic views.*

## Run locally

Use 64-bit Python 3.12 and a working OpenGL display. Tested on Apple Silicon. The CLI also permits Python 3.11. Linux headless environments can try Xvfb with Mesa or set MUJOCO_GL=egl before starting Python.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m gripdeck --open
```

The app binds to [localhost](http://127.0.0.1:18771/). Choose a task, control mode, and seed. **Reset** starts a fresh episode. Select EN or 中文 to switch languages. Ctrl+C closes the server. Use a single active browser tab per port. Logs stay in a new folder under `runs/`.

| Mode | What the operator can do |
|---|---|
| Step | Select a 5–120 mm increment, move along an axis, open, close or hold. |
| Point | Same controls plus a click in the XY or XZ pane. Each click requests a single straight displacement capped at 120 mm. |

The turquoise cross marks the gripper. An amber ring projects a desired goal for spatial tasks. Both interfaces share those overlays. No object detector, action sequence, or target snapping is used. A click and a native environment step are different units.

## Reproduce the study

```bash
python -m gripdeck --pilot --actor Skydive --out study --open
# After the final episode, exit the server before starting the second block.
python -m gripdeck --extension --seed 171 --actor Skydive --out study --open
python -m gripdeck.report study
python -m gripdeck --verify study/*/*.jsonl
```

These commands start a console. They do not invoke or bundle Skydive. Open the desktop agent over the simulation and supply the goal. The recorded prompts are [here](docs/prompt.zh.txt) and [here](docs/extension.zh.txt). The original extension ran on port 18772. Adjust the port in your prompt if needed. The actor field is a user-supplied label, not an authentication mechanism.

Open `study/index.html` for synchronized clips, native vs. browser action counts and command-level fork links. Use a fresh study directory per replicate. The report refuses to pair different reset digests or duplicate conditions.

### Fork a decision

```bash
python -m gripdeck --pair FetchReach-v4 drawer-open-v3 --seed 10 --open
# Example in a shell with the package installed. Use a real trace path.
python -m gripdeck --fork runs/SESSION/TRACE.jsonl --at 2 --mode point --open
```

The second command reconstructs the state **after two commands**, verifies each prefix transition, and returns control to a new operator. Native steps already spent remain spent. Branches carry the parent ID and input prefix. They are excluded from the main comparison. [Recorded examples](examples/README.md) work offline once the dependencies are installed.

## Design

- [Physics adapters](gripdeck/world.py) expose a shared Cartesian interface to Meta-World Sawyer and Gymnasium-Robotics Fetch. Each uses native actions, contacts and success tests.
- [Cameras](gripdeck/optics.py) project both workspaces at known scales. The command mapper reads only the selected displacement and robot state.
- [Trial runner](gripdeck/run.py) captures every native action, success bit, measured tool displacement, and state digest. [Report](gripdeck/report.py) pairs records by task and seed.
- [Tests](tests/) exercise all tasks, command validation, duplicate input protection, replay and branch integrity.

The use of visual interfaces for manipulation has prior art, including [VIA](https://arxiv.org/abs/2607.11119) and [Skydive-Humanoid](https://github.com/ShengqianChen/Skydive-Humanoid). The focus here is controlled interface comparison and auditable failure recovery. There is no robot driver, no bundled G1 policy, no cloud service and no official benchmark score. See [NOTICE](NOTICE) and [LICENSE](LICENSE).
