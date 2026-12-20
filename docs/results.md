# One seeded pilot across 14 tasks

Each row below is one matched reset on one task. An episode ends on sustained success, the native horizon, an operator stop, or 18 browser commands. These are screen-agent pilot results under a custom protocol. They are not official benchmark scores.

| Environment | Seed | Step result | Commands | Point result | Commands |
|---|---:|---|---:|---|---:|
| reach-v3 | 71 | Sustained | 4 | Sustained | 3 |
| FetchReach-v4 | 72 | Sustained | 4 | Sustained | 3 |
| button-press-v3 | 73 | Sustained | 6 | Sustained | 4 |
| drawer-close-v3 | 74 | Sustained | 3 | Sustained | 3 |
| FetchPush-v4 | 75 | Sustained | 10 | Transient | 14 |
| pick-place-v3 | 76 | Sustained | 9 | Sustained | 6 |
| button-press-topdown-v3 | 171 | Transient | 18 | Sustained | 10 |
| coffee-button-v3 | 172 | Sustained | 5 | Sustained | 4 |
| drawer-open-v3 | 173 | Sustained | 7 | Sustained | 6 |
| window-open-v3 | 174 | Sustained | 8 | Sustained | 7 |
| door-open-v3 | 175 | Sustained | 12 | Miss | 18 |
| push-v3 | 176 | Sustained | 6 | Sustained | 4 |
| FetchSlide-v4 | 177 | Miss | 15 | Miss | 14 |
| FetchPickAndPlace-v4 | 178 | Sustained | 11 | Sustained | 9 |

## Interpretation

Step sustained 12/14 and Point sustained 11/14. Step used 118 commands and Point used 105, including failures. Of 14 pairs, 10 passed both ways, two passed only with Step, one passed only with Point and one passed neither way. Sliding the puck failed in both conditions. The agent was faster in command count on some tasks and less reliable on others. Browser command cost and native action cost should be reported together.

The branch study reran one failure from a logged intermediate state. See [the replay guide](../examples/README.md).

Data came from the ChatGPT Skydive desktop interface operated locally on an Apple M1 Mac. The operator label is self-reported. Model version, account tier and hidden agent context were not controlled. No simulator state was provided outside the displayed interface. Repeat with more seeds and isolated agent sessions before making comparative claims.

## 中文摘要

14 个任务各测 1 个种子，按键与点选各跑一次。两种操作模式共同通过 10 项，按键单独通过 2 项，点选单独通过 1 项，另有 1 项都没通过。点选共用 105 条动作指令，按键共用 118 条，两者都含失败轮。持续达标采用自定义门槛。数据仅供复现和形成假设。
