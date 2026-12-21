<p align="center"><img src="docs/wordmark.svg" alt="GripDeck 机器人操作界面对照实验" width="100%"></p>

<p align="center"><a href="README.md">English</a> · <a href="study/主报告.md">研究报告</a> · <a href="study/metrics.csv">逐轮数据</a> · <a href="https://github.com/sfliucug-tech/GripDeck/releases/tag/v0.2.0">实验录像</a> · <a href="g1/README.md">G1 实验</a></p>

**机器人、任务和起始状态都相同，只让智能体多一种操作方式，结果会怎样？** GripDeck 把这个问题做成可重放的配对实验。STEP 使用方向按钮，POINT 保留全部按钮，额外允许在画面上点选位置。每对实验使用相同观测信息、相机和动作预算。

项目起点是 **Shengqian Chen 的 [Skydive-Humanoid](https://github.com/ShengqianChen/Skydive-Humanoid)**。我们在它的 G1 仿真基础上改进了操作与反馈，随后为 Sawyer 和 Fetch 单独实现了跨任务对照、轨迹核验和决策分支。感谢原作者开源。[查看上游版本与衍生工作](g1/README.md)

![Skydive 独立操作的四个先导实验片段](docs/demo.gif)

上图是两种机械臂搬放、开抽屉和滑窗的实测慢放。记录的是仿真器视角。以下结果来自另外开展的 280 轮实验。

## 结果

14 项任务，每项 10 个种子，两种操作条件，共 140 对。前 112 轮用于基线和界面开发，后 168 轮冻结版本验收。Skydive 自主选择动作，无 VLA 和预设抓取序列。

| 冻结验收 | STEP 按键 | POINT 可点选 |
|---|---:|---:|
| 连续达标 | 70/84（83.3%） | 74/84（88.1%） |
| 平均动作指令 | 8.98 | 7.68 |
| 仅本条件通过 | 3 | 7 |

点选模式平均少用 **1.30 条动作指令**，95% 分层自助区间为 −2.39 至 −0.25。成功率差为 +4.76 个百分点，95% 区间为 −3.57 至 +14.29，双侧精确 McNemar 检验 p = 0.344。现有证据不足以确认成功率提高。指令数不包括切档和推理等待，不能直接换算成时间。

![冻结验收的逐任务对比](study/paired.svg)

### 三个值得复查的样本

- **第 138 轮**　物体已经提起，几何距离规则却漏判了接触。我们保留原始结果，并用双指受力做事后复核。
- **第 158 轮**　物体升高了 81.1 mm，在发出松手指令前就回落了。配对的第 144 轮用 6 条动作指令完成搬放。
- **第 206 轮**　滑块曾满足持续 0.10 秒的成功门槛。在离线副本中多保持 40 毫秒后，它又滑出了目标区。

[主报告](study/主报告.md) · [配对数据](study/pairs.csv) · [全部原始轨迹](study/runs) · [复核记录](study/replay.txt)

## 本地运行

推荐 Python 3.12 和可用的 OpenGL 图形环境。已在 Apple Silicon 上实测。

```bash
git clone https://github.com/sfliucug-tech/GripDeck.git
cd GripDeck
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m gripdeck --open
```

在[本地控制台](http://127.0.0.1:18771/)选择任务和种子。青色十字代表夹爪中心，金色圆环标示适用任务的目标。点选只把投影差换算为最大 120 mm 的相对位移，程序不吸附物体。可由人操作，也可以另外打开 Skydive。启动器不会调用大模型或连接真机。

只核验 280 条轨迹无需 Skydive。运行 `python -m gripdeck --verify study/runs/*/*.jsonl` 即可。若需观看录像，下载 [GripDeck-Media.zip](https://github.com/sfliucug-tech/GripDeck/releases/download/v0.2.0/GripDeck-Media.zip)，解压到仓库根目录，再用浏览器打开 `study/index.html`。选择任意任务和种子即可查看相应录像、动作数和配对轮。

[复现指南](README-280.md) · [从失败动作前恢复仿真](examples/README.md) · [研究方法](docs/study.md)

## G1 与许可

G1 独立实验使用 [Skydive-Humanoid d44abb3](https://github.com/ShengqianChen/Skydive-Humanoid/tree/d44abb3de723d0de91893a589eece384d15d820a) 的仿真和全身控制基础。历史多视角抓取成功 25/30，新位置为 7/10。后续头部 RGB 单视角版本完成了软件测试，尚无自主抓取成功率。两者均不计入 280 轮。

本仓库不含 G1 权重、现场设备信息或真机驱动。代码采用 [Apache-2.0](LICENSE)。上游 [Anchor 1 模型](https://github.com/ArchonRobotics/anchor) 权重适用单独的非商业许可，详见 [NOTICE](NOTICE) 和[上游说明](https://github.com/ShengqianChen/Skydive-Humanoid/blob/main/NOTICE.md)。
