# 我的待办清单（给学生本人）

更新：2026-12-06。按顺序做，做完一项在前面打勾。每一项都写了：做什么、打开哪个文件、大约多久、做完告诉 Claude 什么。

找不到别的文档时，看 [DOCS_INDEX.CN.md](../../DOCS_INDEX.CN.md)。

---

## 今天先做这三件（约 1.5 小时）

### ☐ 1. 看 6 段录像（20 分钟）

- **目的**：先对"机器狗坏了电机是什么样子"有直观感受，后面看数字才有感觉。
- **打开**：`D:\LYY\Graduation_Project_videos\2026-12-05\index.md`，按里面"建议先看"的顺序看。
- **边看边想**：
  - 正常行驶时，它是靠轮子滚还是迈腿？
  - 没练过故障的模型（`nofault`）和练过的（`fault`），坏一个小腿电机后差在哪？
  - 小腿电机和同一条腿的轮子一起坏，为什么就不行了？
- **告诉 Claude**：哪段和你预想的不一样；哪段看不懂。

### ☐ 2. 下载 6 篇最重要的文献（40 分钟）

- **目的**：这几篇我们用程序拿不到，需要学校账号。它们直接影响选哪个创新点。
- **打开**：[04_research/survey_tree/TODO_for_student.CN.md](../../04_research/survey_tree/TODO_for_student.CN.md)，只做"一、最重要"这一节的 6 项。
- **怎么做**：点表里的 DOI 链接，用学校图书馆账号登录后下载 PDF。
- **存到**：`D:\LYY\Graduation_Project\01_papers\survey_tree\`，文件名用"年份_第一作者_关键词.pdf"。
- **特别留意第 6 项**：CoRL 2026 的 "Damage-Aware Quadruped Locomotion"。它可能和我们的方向重叠，能找到全文最好。
- **告诉 Claude**："下载好了第几项"，以及哪几项下载不了。

### ☐ 3. 读课程总览（30 分钟）

- **目的**：脑子里先有一张整体框图，知道每个部分在哪。
- **打开**：[02_learning/course/00_overview.CN.md](../../02_learning/course/00_overview.CN.md)，读第 1 到 4 节。
- **不用**现在就懂每个细节，知道有哪几块、数据怎么流就行。
- **告诉 Claude**：图上哪一块完全不知道是什么。

---

## 明天做（约 3 小时）

### ☐ 4. 自己打开仿真，手动弄坏电机（1.5 小时）

- **目的**：亲手试，比看任何数字都直观。这也是找"差距"最直接的办法。
- **打开**：[02_learning/platform/visual_sim_guide.CN.md](../../02_learning/platform/visual_sim_guide.CN.md)
- **步骤**：
  1. 做 2.1 节（只做一次的准备）。
  2. 做 2.2 节（浏览器方式，推荐）。
  3. 做第 4 节的"十个实验"，从轻到重。
- **放开试**：让 2 个、4 个、8 个电机一起坏；加重物；把地面变滑；推它；把它掀翻。
- **结束时**：按第 6 节的方法关掉，不要影响服务器上别人的程序。
- **告诉 Claude**：
  - 哪一步卡住了或报错（把报错文字贴过来）。
  - 你觉得它"最不该摔却摔了"的是哪种情况。这很可能就是值得研究的差距。
- **说明**：画面会比较慢（约真实速度的 0.8 倍），因为显卡正在跑测试。

### ☐ 5. 学课程第 01、02 章（1.5 小时）

- **打开**：[01_simulator.CN.md](../../02_learning/course/01_simulator.CN.md)、[02_environment.CN.md](../../02_learning/course/02_environment.CN.md)
- **内容**：仿真器是什么；Go2-W 的环境是怎么搭起来的。
- **告诉 Claude**：自测题里哪道不会。

---

## 这一周陆续做

### ☐ 6. 继续学课程（每天 1 到 2 小时）

| 顺序 | 章节 | 内容 | 状态 |
|---|---|---|---|
| 1 | 03 + 仿真练习 1–3 | 怎么跑评估、加扰动、看结果 | 可以读 |
| 2 | 04、05 | 策略的输入输出；强化学习和 PPO | 可以读（12-06 已对照服务器代码核对） |
| 3 | 06、07 | 鲁棒与自适应的各种思路；GRAM | 可以读（12-06 已对照服务器代码核对） |
| 4 | 仿真练习 4–7 | 动手 | 可以做 |
| 5 | 08、10 | 我们的工作；科研思维 | 可以读 |

练习里的命令没有实际跑过，报错了把文字贴给 Claude。

### ☐ 7. 看综述树（1 小时）

- **目的**：学会"读综述、画树、找创新点"这套方法，并看看 Claude 画得对不对。
- **打开**（按顺序）：
  1. `04_research/survey_tree/final_tree.html`（双击，用浏览器打开）
  2. [03_final_tree.CN.md](../../04_research/survey_tree/03_final_tree.CN.md) 的"一页读图指南"
  3. [04_gaps_and_fit.CN.md](../../04_research/survey_tree/04_gaps_and_fit.CN.md)（哪些空白适合你）
- **告诉 Claude**：图能不能正常显示；你觉得哪个切入点最想做，为什么。

### ☐ 8. 下载其余文献、补检索（1 到 2 小时，可分几次）

- **打开**：[TODO_for_student.CN.md](../../04_research/survey_tree/TODO_for_student.CN.md) 的第二、三、四节。
- 第四节是用 IEEE Xplore、Google Scholar、知网各搜几个关键词，把看到的综述题目发给 Claude。

### ☐ 8b. 读 5 篇范文，学"一篇能发表的论文长什么样"（每篇 1–1.5 小时，本周内读完前 2 篇）

- **打开**：[how_to_read_a_paper.CN.md](../../04_research/exemplars/how_to_read_a_paper.CN.md) 第 3 节的阅读清单，按顺序读（Gravina → GRAM → DreamFLEX → Liu RA-L → CTS），先看第 2 节的示范。
- **告诉 Claude**：每篇填完的小表；读完 5 篇后回答"我们的论文只能有 3 张图，应该是哪 3 张"。背景结论在 [paper_blueprint.CN.md](../../04_research/exemplars/paper_blueprint.CN.md) 摘要。
- **还要问老师两件事**（可并入第 9 项）：Go2-W 能不能做底层关节控制、有没有吊架；RA-L 超页费和本科毕业论文的时间节点。

### ☐ 9. 问老师（10 分钟）

- **打开**：[TODO_for_student.CN.md](../../04_research/survey_tree/TODO_for_student.CN.md) 的第五节，里面列了要问的问题。
- 汇报用的文档是 [06_reports/topic_selection/proposal_brief.CN.md](../../06_reports/topic_selection/proposal_brief.CN.md)。它写到 12 月 5 日，之后的能力地图和综述树还没写进去，要汇报前告诉 Claude 更新。

---

## Claude 这边同时在做的（你不用管，知道就行）

- 服务器在自动跑能力地图的测试，预计 12 月 7 日早上跑完。
- 核对课程第 04 到 08 章和第 11 章里涉及代码的内容。
- 测试跑完后汇总出"差距清单"，再和综述树放在一起，和你一起选创新点。

## 需要你拿主意的事

1. 要不要测"宇树出厂控制器"的表现？仿真里测不了，只能上真机。
2. 仓库是公开的，`02_learning/platform/vnc.md` 里有远程桌面密码和服务器地址。之前你决定保留，现在仓库里多了登录教程，要不要改主意？
