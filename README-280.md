# Skydive-GripDeck 280 · 研究复现说明

完整视频与 G1 录像见 [发布附件](https://github.com/sfliucug-tech/Skydive-GripDeck/releases/download/v0.2.0/GripDeck-Media.zip)。在仓库根目录解压后再做全流程核验。仅重放轨迹无需视频。

本目录由 GripDeck 源码提交 `2d0ba1f` 独立复制，保留原版和旧试验。原版入口见 README.zh-CN.md。实际研究使用 study280.py 和 feedback280.py。研究数据目录为 study。请在副本中运行新实验，防止参考记录和新试验混合。

## 回看

[实验台账](study/index.html)　[研究报告](study/主报告.md)　[种子表](study/manifest.json)　[计分方案](study/protocol.md)　[统一指令](study/prompt.txt)　[运行事件](study/session.md)

每一行是一个任务，每一列代表该任务的一个独立种子。S 与 P 分别代表按键和可点选。选择任意单元格并点击“查看配对轮”可核对另一界面。若单独移动 HTML，需要同时保留相同相对路径下的 runs、表格和说明。动作日志的时间戳为 UTC，elapsed 包含页面空闲、等待及中断，不用作模型反应时。

## 重放已有记录

在项目根目录，推荐使用 Python 3.12、Apple Silicon 和有图形会话的 macOS。先创建虚拟环境，安装依赖。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-mac.lock
python -m pytest -q
python -m gripdeck --verify study/runs/*/*.jsonl
python audit280.py
python analysis280.py
python initial280.py
python diagnostic280.py
python lift280.py
python force280.py
python transport280.py
python retention280.py
python check_candidate.py
python progress280.py
```

本地的数字核对以每条命令后的 MuJoCo 状态摘要、原生动作和成功标记为准。换平台或依赖版本可能产生求解器差异。audit280.py 使用 checked 目录缓存，若需要完整重建，用一份不含 checked 目录的副本。verify 命令总是从零重放。离线复核不调用 Skydive，也不会新增实验样本。

## 另起新实验

在新克隆中先将 study/runs、study/checked 移到仓库以外备份，使用不含运行结果的源码副本，保持 study 中的方案和提示词。先核对 18775 端口空闲。逐阶段运行，实验服务不自动打开任何 AI 客户端。用 Chrome 打开 http://127.0.0.1:18775/，启动 ChatGPT Skydive，提交 study/prompt.txt。每阶段结束在对应启动终端按 Ctrl+C，再启动下一阶段、刷新实验页、向 Skydive 提交相同提示词。想观察进度，可另开终端运行 python audit280.py --follow 和 python progress280.py --follow。

```bash
python study280.py A
python feedback280.py B
python feedback280.py C
```

A、B、C 分别为基线 56、开发 56 和同版本冻结验收 168 轮。控制器无动作宏、目标吸附或自动解题逻辑。更换种子和版本应作为独立研究，保留新方案。三阶段都在同一物理引擎中，评估的是控制界面与操作者组合。界面提供辅助相机、夹爪投影、环境目标环以及上一次指令反馈，不能等同于只用单目相机的真机实验。模型上下文受 Skydive 产品管理，无法证明轮次彼此独立。

## 实验后候选版 D

```bash
python candidate.py --task FetchPickAndPlace-v4 --mode point --port 18776 --open
```

D 用指侧受力代替基于几何距离的接触指示。保持闭合且双侧法向力各自超过 0.1 N 达到 0.10 秒后，如果一侧失去支持，显示提示。力信号可能来自桌面或其他物体，提示只表示受力间断，不作掉落判定或动作决策。D 只在记录副本上回放核验，不参与冻结统计。该版本尚需独立新种子验证才能判断有无增益。

## 最终产物和统计复核

在完整数据副本内执行 `bash reproduce.sh` 可顺序核对 280 轮并重建表格，无需打开浏览器或 AI 客户端。文件清单如下。

| 文件 | 含义 |
|---|---|
| study/metrics.csv | 每轮任务、种子、结果、物理抓取、动作数量、日志和视频校验值 |
| study/pairs.csv | 按同种子配对，差值统一为 POINT 减 STEP。first_delta 为第二次减第一次 |
| study/summary.json | 按阶段和模式拆分的汇总、验收的分层自助区间与精确检验 |
| study/by_task.csv | 14 项任务的验收成绩及全部 20 轮的通过数 |
| study/grasp.csv | 闭合与重试、连续双指接触抬高 |
| study/force.csv、contact_ticks.csv | 接触力敏感性及逐步记录。inf 表示该侧在接触清单中没有目标接触 |
| study/transport.csv、transport_ticks.csv | 物体高度、误差和夹爪闭合指令时序 |
| study/slide.csv、motion.csv | 滑块误差和位移不足诊断 |
| study/retention.csv | 成功轨迹末端的离线零平移延长，超过剩余原生时长时标记 censored |
| study/initial.csv、sensitivity.json | 初始即达标的检查和排除配对后的比较 |
| study/candidate-offline.csv | D 版双侧受力监测在原轨迹中的回放结果 |
| study/freeze-*.json、feedback-*.json | 各阶段源代码与输入文件校验摘要 |
| study/runs/ | 三个阶段的日志与原录像。按全局 episode 字段定位，文件名前缀是阶段内的顺序 |

软件测试不计为试验。评测模型、硬件、用户网络和操作系统没有由这套代码自动配置。公用实验包不含登录身份、桌面图像或 G1 模型。依赖见 requirements-mac.lock，原始来源说明见 NOTICE。

发布包保留原 GripDeck 的独立 examples 目录，里面 28 条试跑及一条分支仅供原版软件测试，不在 study/runs 和统计口径内。完整复核针对 study/runs 中恰好 280 份在线记录，数据和源码包不含本机虚拟环境，须先安装依赖。
