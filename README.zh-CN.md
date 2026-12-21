<p align="center"><img src="docs/wordmark.svg" alt="GripDeck 机器人操作界面对照实验" width="100%"></p>

<p align="center"><b><a href="https://sfliucug-tech.github.io/GripDeck/?lang=zh">▶ 在线观看 9 支演示</a></b>　·　<a href="README.md">English</a>　·　<a href="#本地运行">本地运行</a>　·　<a href="study/主报告.md">研究报告</a>　·　<a href="study/pairs.csv">配对数据</a>　·　<a href="CITATION.cff">引用</a></p>

**同一台机器人，从同一个姿态出发。两边都抓起来了，为什么只有一边送到了？**

左侧，Skydive 只能用方向按钮移动夹爪，还没松手，物体就滑落了。右侧，Skydive 还可以直接点击画面指定移动位置，6 条指令就完成了搬放。换一批场景，点选还占优势吗？

<p align="center"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=zh#transfer"><img src="docs/films/transfer.gif" width="840" alt="Sawyer 搬放实验第 158 与 144 轮回放"></a><br><sub>Sawyer · 种子 1512 · 仿真慢放　 ·　<a href="https://sfliucug-tech.github.io/GripDeck/?lang=zh#transfer">播放高清对照</a>　 ·　<a href="study/runs/C/46-pick-place-v3-step-f67e93.jsonl">#158 Step</a>　 ·　<a href="study/runs/C/32-pick-place-v3-point-409be4.jsonl">#144 Point</a></sub></p>

**GripDeck** 是一个研究操作界面如何影响屏幕智能体的开源机器人仿真平台。我们让 ChatGPT Skydive 观察网页、选择动作、根据反馈重试。实验没有为这些任务专门训练机器人模型。项目从 [Shengqian Chen 的 Skydive-Humanoid](https://github.com/ShengqianChen/Skydive-Humanoid) 起步，先扩展 G1 仿真，再为 Sawyer 和 Fetch 独立实现跨任务配对评测。

## 我们的贡献

| 研究问题 | GripDeck 提供的方法 |
|---|---|
| **换一种界面有用吗？** | [配对评测](study/pairs.csv)。同一机器人、初始状态、相机和动作预算，交替安排按键与可点选模式谁先出场。 |
| **哪次决策改变了结果？** | [从轨迹中途分叉](examples/README.md)。选一条指令，验证并恢复之前的物理状态，保留剩余仿真步数，换操作者或界面继续试。 |
| **抓起来后还能稳住吗？** | [在成功之后继续观察](study/retention.csv)。分开检查环境达标、持续达标、双指接触与离线延长后的表现。 |

## 直接看决策过程

<table>
<tr>
<td width="50%" valign="top"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=zh#hinge"><img width="100%" src="docs/films/hinge.gif" alt="沿着铰链转动"><br><b>▶ 沿着铰链转动</b></a><br><sub>同一个门把手，两条不同的轨迹。</sub></td>
<td width="50%" valign="top"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=zh#fork"><img width="100%" src="docs/films/fork.gif" alt="从第 7 条指令重新开始"><br><b>▶ 从第 7 条指令重新开始</b></a><br><sub>同一先导实验状态，换种方式继续。</sub></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=zh#button"><img width="100%" src="docs/films/button.gif" alt="按到和按住的区别"><br><b>▶ 按到和按住的区别</b></a><br><sub>两边都触发了按钮，只有一边持续达标。</sub></td>
<td width="50%" valign="top"><a href="https://sfliucug-tech.github.io/GripDeck/?lang=zh#g1"><img width="100%" src="g1/recovery.gif" alt="G1 第三次尝试抓起罐子"><br><b>▶ G1 第三次尝试抓起罐子</b></a><br><sub>独立的早期多视角仿真。</sub></td>
</tr>
</table>

[推方块](https://sfliucug-tech.github.io/GripDeck/?lang=zh#push)　 ·　[拉抽屉](https://sfliucug-tech.github.io/GripDeck/?lang=zh#drawer)　 ·　[复核抓取](https://sfliucug-tech.github.io/GripDeck/?lang=zh#lift)　 ·　[滑块越过目标](https://sfliucug-tech.github.io/GripDeck/?lang=zh#slide)

9 支演示均为精选案例。配对影片按动作日志重放，较短片段停在最后一帧。分支与 G1 演示独立于 280 轮主实验。[视频制作与证据说明](docs/films/README.md)。

## 结果

14 项任务，每项 10 个种子，两种操作条件，共 140 对。前 112 轮用于基线和界面开发，后 168 轮冻结版本验收。Skydive 自主选择动作，无 VLA 和预设抓取序列。

| 冻结验收 | STEP 按键 | POINT 可点选 |
|---|---:|---:|
| 连续达标 | 70/84（83.3%） | 74/84（88.1%） |
| 平均动作指令 | 8.98 | 7.68 |
| 仅本条件通过 | 3 | 7 |

点选模式平均少用 **1.30 条动作指令**，95% 分层自助区间为 −2.39 至 −0.25。成功率差为 +4.76 个百分点，95% 区间为 −3.57 至 +14.29，双侧精确 McNemar 检验 p = 0.344。现有证据不足以确认成功率提高。指令数不包括切档和推理等待，不能直接换算成时间。

![冻结验收的逐任务对比](study/paired.svg)

40 轮搬放中，39 轮达到环境目标，39 轮满足几何抓起条件，同时满足两项的是 38 轮。要判断是否真正完成搬放，需要逐步核对接触和物体高度。

### 三个值得复查的样本

- **第 138 轮**　物体已经提起，几何距离规则却漏判了接触。我们保留原始结果，并用双指受力做事后复核。
- **第 158 轮**　物体升高了 81.1 mm，在发出松手指令前就回落了。配对的第 144 轮用 6 条动作指令完成搬放。
- **第 206 轮**　滑块曾满足持续 0.10 秒的成功门槛。在离线副本中多保持 40 毫秒后，它又滑出了目标区。

[主报告](study/主报告.md) · [配对数据](study/pairs.csv) · [全部原始轨迹](study/runs) · [复核记录](study/replay.txt)

## 本地运行

新版自由实验台支持悬停预览。虚线终点是限幅后的请求位置，动作执行后会显示实际位移。[原研究界面](ui/)保留了当时的设置，未使用这项新功能。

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
