# GripDeck · 屏幕智能体操控实验台

[English](README.md) · [实验协议](docs/protocol.md) · [首轮数据](docs/results.md) · [原始轨迹](examples/README.md) · [后续实验设计](docs/roadmap.md)

同一个屏幕智能体、同一个机器人、同一个场景，仅改变可用的操作方式，会发生什么？GripDeck 把这个问题变成可重放的配对实验。默认仅使用本机仿真，没有真机入口。操作员可以是人，也可以是能够看屏幕、操作网页的智能体。

![四个实际仿真片段](docs/demo.gif)

上图为四轮实测的仿真器视角，慢放并在较短片段末帧停留。左上、右上分别为 Sawyer 和 Fetch 搬放，左下为滑窗，右下为开抽屉。

## 五分钟上手

推荐 Apple Silicon 和 Python 3.12。Linux 需要可用的 OpenGL 显示环境。先进入源码目录。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m gripdeck --open
```

打开浏览器后可选择任务、模式和种子，点击「新场景」。绿色十字表示夹爪中心。带明确空间目标的任务会额外显示金色目标环。两种模式的观察信息相同。界面右上角可切换中英文。

| 模式 | 操作 |
|---|---|
| STEP | 选择步长，使用方向按钮、开合或等待 |
| POINT | 保留上述按钮，另外允许点击俯视图或平视图指定平面内的相对位移，每次最多 120 mm |

位移来自点击位置与夹爪中心的投影差。程序不会识别物体或生成抓取动作。一次界面操作可能消耗多个仿真步。Fetch 的部分任务固定夹爪，相关按钮自动禁用。

## 本地实验

```bash
python -m gripdeck --pilot --actor Skydive --out study --open
# 第一批结束后，在启动终端按 Ctrl+C 关闭，再开始第二批。
python -m gripdeck --extension --seed 171 --actor Skydive --port 18772 --out study --open
python -m gripdeck.report study
python -m gripdeck --verify study/*/*.jsonl
```

前两条命令只启动本地实验台。Skydive 需另外从 ChatGPT 桌面端启用，分别提交[第一批](docs/prompt.zh.txt)和[第二批](docs/extension.zh.txt)任务。也可自己操作并改用 human 标签。每批顺序交替，后半程对相同初始状态换一种界面。每次复现实验请使用新目录，避免重复配对。

结果在 study/index.html，包含同步录像、动作、实测位移与可复制的分支命令。录像来自仿真器，不含桌面和推理等待时间。运行原始日志重放不需要连接大模型。命令示例见 [examples](examples/README.md)。

## 结果边界

- Meta-World 选用 Sawyer V3 的目标可观测类。Gymnasium-Robotics 使用 Fetch v4。两者均基于 MuJoCo。
- 曾达标表示任一原生环境步返回成功。持续达标要求指令结束时连续成功至少 0.10 秒。这是自定义稳定性检查，不能代替各 benchmark 的完整协议。
- 演示只覆盖每个任务一个种子，不能推断普遍优势。屏幕操作者可能延续先前经验。实时耗时字段还包含环境加载后的空闲时间。
- 本项目源自对 Skydive-Humanoid 的实验探索。新代码独立实现，不包含 G1 的模型权重、相机地址、账号或控制驱动。第三方依赖、场景素材各自遵循上游条款。见 [NOTICE](NOTICE)。
