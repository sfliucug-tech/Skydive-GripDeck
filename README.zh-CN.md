<p align="center"><img src="docs/wordmark-zh.svg" alt="Skydive-GripDeck · 用 ChatGPT Skydive 操控仿真机器人" width="100%"></p>

**只靠看屏幕、点鼠标，ChatGPT Skydive 能操控机器人吗？** 我们给它一只仿真机械臂、一个网页和一个目标——把抽屉拉开。该往哪儿移、什么时候合拢夹爪、抓空了怎么调整，都由 Skydive 根据画面和反馈自己决定。我们没有预设动作顺序，也没有为这些任务训练新模型。

**Skydive-GripDeck 是我们为此搭建的开源机器人实验台。** 一台电脑就能跑 14 个仿真任务。你可以自己操作，也可以换成其他能控制浏览器的 AI，比较同一只机械臂用按键和点选有什么不同。碰到失败案例，还能回到物体滑落前一步，接手试试另一种动作。

**[▶ 在线看 9 支演示](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh)**　·　[本地运行](#本地运行)　·　[查看 280 轮实验](study/主报告.md)　·　[English](README.md)

⭐ **想看 Skydive 挑战更多机器人任务？** 欢迎给 [Skydive-GripDeck 点个 Star](https://github.com/sfliucug-tech/Skydive-GripDeck)，也可以[告诉我们下一个想看的任务](https://github.com/sfliucug-tech/Skydive-GripDeck/issues/new?title=Task%20idea%3A%20)。

<p align="center"><a href="https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh"><img src="docs/demo.gif" width="812" alt="ChatGPT Skydive · Sawyer &amp; Fetch · MuJoCo"></a><br><sub>四段 MuJoCo 先导实验慢放 · 搬放物体、滑动开窗和拉开抽屉</sub></p>

## 为什么我们开始研究操作界面？

最初，我们在 [Shengqian Chen 的 Skydive-Humanoid](https://github.com/ShengqianChen/Skydive-Humanoid) 里让仿真 G1 抓易拉罐。我们以为，步长越小，AI 就越容易把手对准罐子。于是加了 1、2、5 毫米三个微调档位。结果[做完 30 轮](g1/bench30/逐轮结果.csv)，**Skydive 一次也没用过这三个档位**。

于是我们想，既然 AI 能看到想去的位置，能不能让它直接点那里，省去把位置换算成一连串按键的过程？我们在 Sawyer 和 Fetch 两种机械臂上做了对照。每一对实验都从相同状态开始，机器人、相机和动作预算保持一致。

| 左侧 · STEP 按键 | 右侧 · POINT 可点选 |
|---|---|
| 选择步长，每次沿一个方向移动夹爪。 | 保留所有按钮，还能直接点击俯视图或平视图，一次沿两个方向移动。 |

<p align="center"><a href="https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#transfer"><img src="docs/films/transfer.gif" width="840" alt="同一起点的两次搬放实验，左侧中途掉落，右侧成功送达"><br><sub>Sawyer 机械臂 · 种子 1512 · 仿真慢放 · 播放高清对照 ↗</sub></a></p>

两边都把物体抓起来了。[左侧第 158 轮](study/runs/C/46-pick-place-v3-step-f67e93.jsonl)中，第 7 条指令执行时物体已经回落，第 8 条才松手。[右侧第 144 轮](study/runs/C/32-pick-place-v3-point-409be4.jsonl)只用了 6 条指令，就把物体送到了目标区。

## 你可以用它做什么？

- **设计控制界面。** 把同一个场景交给 AI 做两遍，比较两种操作方式各用多少条指令、能否完成任务。[看配对数据](study/pairs.csv)
- **找出失败发生在哪一步。** 回到第 7 条指令之前，保留当时的物理状态和剩余仿真步数，换个动作试试。下方给出了[接手这次实验的命令](#本地运行)。
- **检查成功能持续多久。** 圆块可能刚进入目标区就滑了出去。把录像和[逐轮保持结果](study/retention.csv)放在一起看，就能判断现有的评分规则是否适合你的任务。

## 换到更多场景，点选还有用吗？

**允许点选后，Skydive 少用了 14.5% 的动作指令。成功率是否提高，证据还不充分。** 我们在 14 项任务上做了 280 轮实验。前 112 轮用于建立基线和改进界面，随后固定版本，用 84 个新初始状态各测两次。

| 冻结验收 · 84 对相同初态 | STEP 按键 | POINT 可点选 | 点选减按键 |
|---|---:|---:|---:|
| 每轮平均动作指令数 | 8.98 | **7.68** | −1.30 |
| 动作指令总数 | 754 | **645** | −109 |
| 至少一次达到目标 | 71/84（84.5%） | 75/84（89.3%） | +4.76 个百分点 |
| 连续达标至少 0.10 秒 | 70/84（83.3%） | 74/84（88.1%） | +4.76 个百分点 |

**哪些任务省了动作？** 84 对实验里，点选在 55 对中少用指令，14 对持平，15 对反而更多。比如 Sawyer 抓取搬放从平均 10.67 条降到 6.00 条，但滑动开窗从 6.33 条升到 8.00 条。指令数不含切换步长和模型思考时间，不能直接换算成节省的时间。

<details>
<summary><b>哪些任务最难？展开查看 14 项任务的通过次数、平均指令数和录像</b></summary>

每项任务有 6 个新初始状态，每个状态分别用两种界面各跑一次。平均指令数包含失败轮次。点击带箭头的任务名可以观看对照录像。

| 机器人 | 任务 | 按键通过 | 点选通过 | 按键平均指令 | 点选平均指令 |
|---|---|---:|---:|---:|---:|
| Sawyer | 到达目标 | 6/6 | 6/6 | 4.17 | 3.50 |
| Sawyer | 推圆块 | 5/6 | 6/6 | 12.33 | 9.83 |
| Sawyer | [抓取搬放 ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#transfer) | 5/6 | 6/6 | 10.67 | 6.00 |
| Sawyer | [拉开抽屉 ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#drawer) | 6/6 | 6/6 | 9.50 | 6.00 |
| Sawyer | 关上抽屉 | 6/6 | 6/6 | 3.83 | 4.50 |
| Sawyer | 按正面按钮 | 6/6 | 6/6 | 6.67 | 5.00 |
| Sawyer | [按顶部按钮 ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#button) | 5/6 | 6/6 | 13.00 | 10.83 |
| Sawyer | 按咖啡机按钮 | 6/6 | 6/6 | 6.00 | 4.67 |
| Sawyer | 滑动开窗 | 6/6 | 6/6 | 6.33 | 8.00 |
| Sawyer | [打开铰链门 ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#hinge) | 2/6 | 4/6 | 16.67 | 16.17 |
| Fetch | 到达目标 | 6/6 | 6/6 | 2.83 | 2.00 |
| Fetch | [推方块 ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#push) | 4/6 | 4/6 | 10.00 | 8.83 |
| Fetch | [抓取搬放 ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#lift) | 6/6 | 6/6 | 10.17 | 8.17 |
| Fetch | [滑动圆块 ↗](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#slide) | 1/6 | 0/6 | 13.50 | 14.00 |

14 项任务中，有 8 项在两种模式下均为 6/6。冻结验收共 24 轮失败，**滑动圆块占 11 轮，打开铰链门占 6 轮**。这两项合计占失败数的 70.8%。

![冻结验收逐任务对照](study/paired.svg)

[分任务数据](study/by_task.csv) · [逐对记录](study/pairs.csv)

</details>

<details>
<summary><b>同一个起点，结果有多少次不同？展开查看配对结果与统计区间</b></summary>

| 同一初始状态下的结果 | 对数 |
|---|---:|
| 两种模式都通过 | 67 |
| 仅点选通过 | 7 |
| 仅按键通过 | 3 |
| 两种模式都未通过 | 7 |

只看两种模式都成功的 67 对，点选平均仍少用 1.10 条指令。84 轮允许点选的实验中，Skydive 每轮都至少点选过一次画面。

在全部 84 对验收实验中，平均指令数差（点选减按键）的 95% 分层自助区间为 **−2.39 至 −0.25 条**。成功率差的 95% 区间为 **−3.57 至 +14.29 个百分点**，双侧精确 McNemar 检验 p = 0.344。只有 10 对实验的成败不同，尚不能确认点选提高了成功率。所有试验使用同一款智能体，先前经验可能影响后续表现。

[统计方法与局限](study/主报告.md) · [汇总数据](study/summary.json)

</details>

<details>
<summary><b>抓起来、送到目标、停住后还能保持，是同一回事吗？</b></summary>

三个阶段合计 40 轮抓取搬放，**39 轮持续达到任务目标，39 轮满足几何抓起条件，同时满足两项的是 38 轮。** 几何抓起要求两侧手指同时接触物体、物体升高至少 30 毫米，并保持至少 0.10 秒。

- [第 158 轮 · 抓起后滑落](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#transfer)。物体升高了 81.1 毫米，在转移途中掉落。
- [第 138 轮 · 送到了，几何规则却漏判](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#lift)。模拟指面距离略大于零，事后核验发现两侧手指仍然受力。
- [第 206 轮 · 达标后又滑出](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#slide)。圆块通过了原来的判据，在离线副本里再过 40 毫秒就离开了目标区。

我们对全部 241 条成功轨迹另做离线检查，保持夹爪指令不变，不再请求平移，额外观察约 0.50 秒。**208 条保持达标，30 条失去达标状态，3 条剩余仿真时间不足。** 这项检查不改变原成绩。

[抓取明细](study/grasp.csv) · [受力复核](study/force.csv) · [延长保持记录](study/retention.csv)

</details>

<details>
<summary><b>280 轮分别取得了什么成绩？展开查看基线、开发和冻结验收</b></summary>

| 阶段 | 按键持续达标 | 点选持续达标 | 合计持续达标 | 平均指令数 |
|---|---:|---:|---:|---:|
| 基线 | 23/28 | 23/28 | 46/56（82.1%） | 8.79 |
| 界面开发 | 26/28 | 25/28 | 51/56（91.1%） | 8.25 |
| 冻结验收 | 70/84 | 74/84 | 144/168（85.7%） | 8.33 |
| 全部 | 119/140 | 122/140 | **241/280（86.1%）** | 8.40 |

Skydive 累计发出 2,353 条动作指令。245 轮曾达标，其中 4 轮未持续达标。开发组有一对初始状态已经满足目标，剔除后总体为 239/278，冻结验收结果不变。三个阶段使用了不同种子，不能仅凭阶段分数的高低判断界面改进的效果。

[逐轮数据](study/metrics.csv) · [全部 280 份轨迹](study/runs/) · [重放核验](study/replay.txt) · [初始状态核验](study/initial.csv)

</details>

## 本地运行

项目原名 GripDeck，Python 包名和启动命令仍为 `gripdeck`。这是独立开源项目，与 OpenAI 无隶属关系，Skydive 需另行启动。

建议使用 Python 3.12 和支持 OpenGL 的图形环境。已在 Apple Silicon 上实测。以下命令会打开上面视频里的场景。

```bash
git clone https://github.com/sfliucug-tech/Skydive-GripDeck.git
cd Skydive-GripDeck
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
<td width="50%"><a href="https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#hinge"><img width="100%" src="docs/films/hinge.gif" alt="开门轨迹对照"><br><b>把手沿弧线移动，夹爪能跟上吗？</b></a></td>
<td width="50%"><a href="https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#fork"><img width="100%" src="docs/films/fork.gif" alt="分支实验"><br><b>从同一时刻重新决策，能挽回失败吗？</b></a></td>
</tr>
<tr>
<td width="50%"><a href="https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#button"><img width="100%" src="docs/films/button.gif" alt="按钮持续性对照"><br><b>按钮被按到了，还是被按住了？</b></a></td>
<td width="50%"><a href="https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh#g1"><img width="100%" src="g1/recovery.gif" alt="G1 第三次抓起可乐罐"><br><b>G1 抓空两次后，如何重新抓起罐子？</b></a></td>
</tr>
</table>

[全部 9 支演示](https://sfliucug-tech.github.io/Skydive-GripDeck/?lang=zh) · [视频来源](docs/films/README.md) · [下载完整录像包](https://github.com/sfliucug-tech/Skydive-GripDeck/releases/download/v0.2.0/GripDeck-Media.zip)

## 工作来源与使用范围

感谢 **Shengqian Chen** 开源 [Skydive-Humanoid](https://github.com/ShengqianChen/Skydive-Humanoid)。我们的 [G1 仿真分支](g1/README.md)基于该项目扩展。历史多视角抓罐实验为 25/30，后续头部 RGB 单视角版尚未复测。G1 实验和[先导试验](docs/results.md)都不计入 280 轮主研究。

Sawyer 和 Fetch 评测采用 Meta-World、Gymnasium-Robotics 和 MuJoCo。仓库只做仿真，不包含真机驱动或 G1 模型权重。上游权重有独立的非商业使用条款。

[上游贡献与 BibTeX](docs/related-work.md) · [引用本项目](CITATION.cff) · [贡献指南](CONTRIBUTING.md) · [代码许可](LICENSE) · [第三方声明](NOTICE)
