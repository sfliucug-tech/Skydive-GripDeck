<p align="center"><img src="docs/wordmark-zh.svg" alt="GripDeck · 在浏览器里测试 AI 操控机械臂的能力" width="100%"></p>

**GripDeck 是一个在浏览器里测试 AI 操控机械臂的仿真平台。** 你给出“把桌上的方块搬到目标区”这样的任务，AI 看画面、点按钮、根据反馈调整动作。如果方块掉了，你可以回放录像，停在掉落前一刻，接手试试另一种操作。

开发智能体时，你可以用它定位失败的那一步。设计控制界面时，你可以用它比较同一个 AI 在两种界面下的表现。**14 个仿真任务都能在电脑上运行**，无需实体机器人。你可以自己操作，也可以另行启动能控制浏览器的 AI。我们用的是 ChatGPT Skydive。

**[在线观看 9 支演示](https://sfliucug-tech.github.io/GripDeck/?lang=zh)**　·　[本地运行](#本地运行)　·　[研究报告](study/主报告.md)　·　[English](README.md)

## 为什么我们开始研究操作界面？

最初，我们在 [Shengqian Chen 的 Skydive-Humanoid](https://github.com/ShengqianChen/Skydive-Humanoid) 里让仿真 G1 抓易拉罐。我们以为，步长越小，AI 就越容易把手对准罐子。于是加了 1、2、5 毫米三个微调档位。结果[做完 30 轮](g1/bench30/逐轮结果.csv)，**Skydive 一次也没用过这三个档位**。

于是我们想，既然 AI 能看到想去的位置，能不能让它直接点那里，省去把位置换算成一连串按键的过程？我们在 Sawyer 和 Fetch 两种机械臂上做了对照。每一对实验都从相同状态开始，机器人、相机和动作预算保持一致。

| 左侧 · STEP 按键 | 右侧 · POINT 可点选 |
|---|---|
| 选择步长，每次沿一个方向移动夹爪。 | 保留所有按钮，还能直接点击俯视图或平视图，一次沿两个方向移动。 |

<p align="center"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=zh#transfer"><img src="docs/films/transfer.gif" width="840" alt="同一起点的两次搬放实验，左侧中途掉落，右侧成功送达"><br><sub>Sawyer 机械臂 · 种子 1512 · 仿真慢放 · 播放高清对照 ↗</sub></a></p>

两边都把物体抓起来了。[左侧第 158 轮](study/runs/C/46-pick-place-v3-step-f67e93.jsonl)中，第 7 条指令执行时物体已经回落，第 8 条才松手。[右侧第 144 轮](study/runs/C/32-pick-place-v3-point-409be4.jsonl)只用了 6 条指令，就把物体送到了目标区。

## 你可以用它做什么？

- **设计控制界面。** 把同一个场景交给 AI 做两遍，比较两种操作方式各用多少条指令、能否完成任务。[看配对数据](study/pairs.csv)
- **找出失败发生在哪一步。** 回到第 7 条指令之前，保留当时的物理状态和剩余仿真步数，换个动作试试。下方给出了[接手这次实验的命令](#本地运行)。
- **检查成功能持续多久。** 圆块可能刚进入目标区就滑了出去。把录像和[逐轮保持结果](study/retention.csv)放在一起看，就能判断现有的评分规则是否适合你的任务。

## 换到更多场景，点选还有用吗？

**Skydive 平均少用了 1.30 条动作指令。能否提高成功率，目前还没有定论。** 我们在 Sawyer 和 Fetch 上做了 280 轮实验，前 112 轮用于建立基线和改进界面，随后固定版本，用新种子完成 168 轮验收。

| 冻结验收 · 84 对相同初始状态 | STEP 按键 | POINT 可点选 |
|---|---:|---:|
| 每轮平均动作指令数 | 8.98 | **7.68** |
| 连续达标至少 0.10 秒 | 70/84（83.3%） | 74/84（88.1%） |

其中 7 对只有点选模式通过，3 对只有按键模式通过。指令数不含切换步长和模型思考时间，不能直接换算成节省的时间。所有试验使用同一款智能体，其他智能体的表现可能不同。

<details>
<summary><b>展开查看 14 项任务的成绩、统计区间和主要失败场景</b></summary>

![冻结验收逐任务对照](study/paired.svg)

点选减按键的平均指令数差为 −1.30，95% 分层自助区间为 −2.39 至 −0.25。成功率差为 +4.76 个百分点，95% 区间为 −3.57 至 +14.29，双侧精确 McNemar 检验 p = 0.344。滑动圆块仅 1/12 通过，打开铰链门为 6/12。

[分任务结果](study/by_task.csv) · [280 份轨迹](study/runs/) · [重放核验记录](study/replay.txt) · [完整研究报告](study/主报告.md)

</details>

## 本地运行

建议使用 Python 3.12 和支持 OpenGL 的图形环境。已在 Apple Silicon 上实测。以下命令会打开上面视频里的场景。

```bash
git clone https://github.com/sfliucug-tech/GripDeck.git
cd GripDeck
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m gripdeck --task pick-place-v3 --seed 1512 --mode point --open
```

在[本地控制台](http://127.0.0.1:18771/)里，青色十字代表夹爪中心，金色圆环代表目标。悬停预览位移，点击执行。位置由你选，单次最多移动 120 毫米，程序不会自动吸附目标。悬停预览是研究完成后新增的功能。

**想从物体滑落前接手？** 在终端按 Ctrl+C 停止服务，再执行下面的命令。程序会恢复第 158 轮前 6 条指令执行完的状态，下一步由你决定。

```bash
python -m gripdeck --fork study/runs/C/46-pick-place-v3-step-f67e93.jsonl --at 6 --mode point --open
```

[自己做一组对照](docs/first-experiment.md) · [复现完整实验](README-280.md) · [我们给 Skydive 的原始指令](study/prompt.txt)

## 再看几个例子

<table>
<tr>
<td width="50%"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=zh#hinge"><img width="100%" src="docs/films/hinge.gif" alt="开门轨迹对照"><br><b>把手沿弧线移动，夹爪能跟上吗？</b></a></td>
<td width="50%"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=zh#fork"><img width="100%" src="docs/films/fork.gif" alt="分支实验"><br><b>从同一时刻重新决策，能挽回失败吗？</b></a></td>
</tr>
<tr>
<td width="50%"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=zh#button"><img width="100%" src="docs/films/button.gif" alt="按钮持续性对照"><br><b>按钮被按到了，还是被按住了？</b></a></td>
<td width="50%"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=zh#g1"><img width="100%" src="g1/recovery.gif" alt="G1 第三次抓起可乐罐"><br><b>G1 抓空两次后，如何重新抓起罐子？</b></a></td>
</tr>
</table>

[全部 9 支演示](https://sfliucug-tech.github.io/GripDeck/?lang=zh) · [视频来源](docs/films/README.md) · [下载完整录像包](https://github.com/sfliucug-tech/GripDeck/releases/download/v0.2.0/GripDeck-Media.zip)

## 工作来源与使用范围

感谢 **Shengqian Chen** 开源 [Skydive-Humanoid](https://github.com/ShengqianChen/Skydive-Humanoid)。我们的 [G1 仿真分支](g1/README.md)基于该项目扩展。历史多视角抓罐实验为 25/30，后续头部 RGB 单视角版尚未复测。G1 实验和[先导试验](docs/results.md)都不计入 280 轮主研究。

Sawyer 和 Fetch 评测采用 Meta-World、Gymnasium-Robotics 和 MuJoCo。仓库只做仿真，不包含真机驱动或 G1 模型权重。上游权重有独立的非商业使用条款。

[上游贡献与 BibTeX](docs/related-work.md) · [引用本项目](CITATION.cff) · [贡献指南](CONTRIBUTING.md) · [代码许可](LICENSE) · [第三方声明](NOTICE)
