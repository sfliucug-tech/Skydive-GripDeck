# Compare two ways to move a gripper · 自己做一组对照

[English](#one-scene-two-attempts) · [中文](#用同一场景做两次尝试) · [README](../README.md)

## One scene, two attempts

Install Skydive-GripDeck using the [quick start](../README.md#quick-start). Stop any running panel on port 18771 with Ctrl+C. Run commands from the repository root with the virtual environment active.

**1. Start a matched pair.** This opens two consecutive attempts at the same scene shown in the [transfer demo](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=en#transfer).

```bash
python -m gripdeck --pair pick-place-v3 --seed 1512 --out my-pair --open
```

**2. Pick an operator.** Try it yourself, or open a screen agent separately. Give it the same goal for both attempts. Here is a sample goal.

> Use only the visible Skydive-GripDeck simulation controls. Move the object to the marked goal in both trials. Choose your own actions and stop when the session ends.

In the first attempt, use the direction buttons. The second also lets you click in a plane. The top view controls horizontal motion. The front view controls horizontal and vertical motion. A single click requests at most 120 mm. The robot may move less if it meets resistance.

**3. Read the comparison.** The next trial loads automatically after success or when the command or environment budget runs out. After both attempts, stop the server with Ctrl+C and generate the report.

```bash
python -m gripdeck.report my-pair
```

Open `my-pair/index.html` locally. Compare the number of motion commands, native simulator steps and success marks. Look for the first point where the two attempts diverge. Each command in the report has a fork command that restores the preceding state. Use a fresh output directory for another pair.

A single pair helps identify a failure worth testing. It cannot tell you how often the same failure will occur. See the [study design](study.md) for more seeds, the frozen interfaces and the scoring rules.

## 用同一场景做两次尝试

按[中文首页](../README.zh-CN.md#本地运行)安装项目，在启动终端按 Ctrl+C 关闭已经运行的实验台。在仓库根目录、虚拟环境已激活的状态下操作。

**第一步，打开配对实验。** 下面的命令会连续加载两次[演示中的搬放场景](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#transfer)，物体和夹爪都从相同位置开始。

```bash
python -m gripdeck --pair pick-place-v3 --seed 1512 --out my-pair --open
```

**第二步，选一个操作者。** 可以自己操作，也可以另外打开能控制浏览器的 AI。两轮给它相同的目标。可以这样说。

> 只用 Skydive-GripDeck 仿真网页上可见的控件，把物体搬到标记位置。两轮都由你自己选择动作，显示测试结束时停止。

第一轮只能用方向按钮，第二轮还能点击图像。俯视图控制桌面方向的移动，平视图控制左右和升降。单次点击最多请求移动 120 毫米，遇到阻力时实际位移可能更小。

**第三步，比较结果。** 达标或用完预算后会自动进入下一轮。两次都结束后，在终端按 Ctrl+C，执行下面的命令。

```bash
python -m gripdeck.report my-pair
```

用浏览器打开本地的 `my-pair/index.html`，查看动作指令数、仿真步数和成功标记。找到两条轨迹第一次明显不同的位置，点击对应指令即可查看恢复到这一步之前的命令。下一组请换用新的输出目录。

一对录像可以帮你发现值得追查的问题。要知道问题出现得多频繁，还需要换初始位置、交换两种界面的出场顺序。参见[完整研究报告](../study/主报告.md)。
