# "早终止导致难任务步数饥饿"及"按回合长度反比采样任务"查新（2026-12-08 检索）

本文只列事实，不给建议。

## 查法

- 工具：网页搜索（standard 与 extended 两档），并用网页抓取打开 arXiv 摘要页、ar5iv 全文和 PMLR 页面。
- 关键词变体：early termination + sampling bias / data imbalance；episode length + task sampling；task starvation；survivorship bias；rich gets richer；inverse episode length；fault sampling + 足式机器人；generalist vs specialist + locomotion。
- 标注含义：
  - "已核"：本次打开过摘要或全文，并看到了表中所述内容。
  - "仅摘要"：只核到摘要，细节没核。
  - "未打开"：只凭搜索片段或已知文献信息，本次没有打开。

## 结论先行

找到了"现象 + 解法"完全对上的先例：**MetaMorph（Gupta, Fan, Ganguli, Fei-Fei，ICLR 2022，arXiv 2203.11931）第 4.3 节 "Dynamic Replay Buffer Balancing"（已核，读的是 ar5iv 全文）。**

- 现象：
  - 原文写，不能被动稳定的机器人在训练初期"will keep falling"，因此回合短、数据少。
  - 回合长的机器人拿到更多数据，学得更快，作者称之为 "rich gets richer"。
  - 设置：PPO，每个 worker 在每次迭代中按概率抽一个形态，跑一回合（Algorithm 1）。
- 解法：
  - 公式：P_k = E_k^β / Σ_i E_i^β。E_k 是平滑后的表现指标，平滑系数 α=0.1。
  - 实际用法：把 E_i 换成 1000/E_i（1000 是最大回合长度），β=1。
  - 效果：抽样概率与平均回合长度成反比，β=0 时退化为均匀抽样。
- 消融结果（图 5）：不做平衡时，平均有 10–15% 的形态学不出好策略，三个环境都如此。
- 与本课题的差异：
  - MetaMorph 的"任务"是形态（UNIMAL 数百个形态），不是执行器故障组合。
  - MetaMorph 的并行规模是 16 workers × 32 envs，不是上千个并行环境。
  - 引用来源：原文没有为此方案标注出处，作为自己的设计提出。

## 1. 明确指出"早终止 → 跨任务/情境数据不均"的文献

| 文献 | 出处 / ID | 内容 | 接近度 | 核对 |
|---|---|---|---|---|
| MetaMorph: Learning Universal Controllers with Transformers | ICLR 2022；arXiv 2203.11931 | 见上节：摔倒 → 回合短 → 数据少，"rich gets richer"；按 1000/回合长度 抽形态 | **完全对上（现象 + 解法）** | 已核（ar5iv 全文 4.3 节、附录 A.3、图 5） |
| Distributionally Robust MTRL via Adaptive Task Sampling (DRATS)，Corrado, Huang, Hanna | NeurIPS 2026；arXiv 2605.14350 | 原文："Standard MTRL allocates an equal number of environment interactions to each task"，导致难任务分到的数据不够；按归一化回报差距做 softmax 抽样 | 讲的是"等量交互仍不够"，不是早终止造成的不等量；不用回合长度 | 已核（HTML 前 10 万字符） |
| Staggered Environment Resets Improve Massively Parallel On-Policy RL，Bharthulwar, Tao, Su | NeurIPS 2025；arXiv 2511.21011 | 大规模并行 PPO 中同步重置造成批内非平稳；早终止只被当作"去同步"的来源 | 不涉及任务间数据不均 | 已核（HTML 前 10 万字符） |
| Time Limits in Reinforcement Learning，Pardo et al. | ICML 2018；arXiv 1712.00378 | 超时与真终止要区别对待（partial-episode bootstrapping） | 只讲值函数自举，不讲数据分配 | 未打开 |
| DeepMimic，Peng et al. | SIGGRAPH 2018；arXiv 1804.02717 | 早终止相当于一种数据筛选，把数据分布从"无用的倒地状态"上移开 | 讲的是早终止的好处，不涉及跨任务 | 未打开 |
| MT-Opt，Kalashnikov et al. | CoRL 2021；arXiv 2104.08212 | 数据采集让宽泛任务的数据远多于窄而难的任务；按任务重平衡批次 | 数据不均的原因是采集策略，不是早终止 | 未打开 |

## 2. 不按"每回合均匀"分配任务的多任务 / 课程方法

"用步数或回合长度?"一列中，"否"表示该方法的平衡量与步数、回合长度无关。

| 方法 | 出处 / ID | 平衡依据 | 用步数或回合长度? | 核对 |
|---|---|---|---|---|
| PopArt 多任务，Hessel et al. | AAAI 2019；arXiv 1809.04474 | 按任务归一化回报尺度 | 否 | 未打开 |
| Soft Modularization，Yang et al. | NeurIPS 2020；arXiv 2003.13661 | 网络路由；按任务难度给损失加权 | 否 | 未打开 |
| PCGrad，Yu et al. | NeurIPS 2020；arXiv 2001.06782 | 投影掉相互冲突的梯度 | 否 | 未打开 |
| CARE，Sodhani et al. | ICML 2021；arXiv 2102.06177 | 用上下文（元数据）组合编码器 | 否 | 未打开 |
| PaCo，Sun et al. | NeurIPS 2022；arXiv 2210.11653 | 参数组合；对异常任务做重置 | 否 | 未打开 |
| Learning to Multi-Task by Active Sampling，Sharma et al. | ICLR 2018；arXiv 1702.06053 | 按"离目标分还差多少"多抽难任务（Atari） | 否 | 未打开 |
| Hard Tasks First (SMT)，Cho et al. | ICML 2024；PMLR v235 | 按难度指标先排难任务，并周期性重置网络 | 页面未提回合长度 | 仅摘要 |
| STARS，arXiv 2406.00761 | 2024 预印本 | 按任务当前表现，调整从各任务回放池取样的数量 | 否 | 未打开 |
| T3S，arXiv 2608.30765 | 2026 预印本 | 抽样概率与任务进度（成功率）和学习速度成反比 | 否 | 未打开 |
| TOPPO，Li et al. | NeurIPS 2026；arXiv 2605.11473 | 多任务 PPO 的 critic 梯度病态，导致尾部任务停滞；用 Critic Balancing 处理 | 摘要未提 | 仅摘要 |
| DRATS | 见第 1 节 | 回报差距的 softmax | 否 | 已核 |
| MetaMorph | 见第 1 节 | 回合长度的倒数 | **是** | 已核 |
| Prioritized Level Replay，Jiang et al. | ICML 2021；arXiv 2010.03934 | 按 TD 误差（学习潜力）打分，加上陈旧度 | 否 | 未打开 |
| Robust PLR / Replay-Guided UED，Jiang et al. | NeurIPS 2021；arXiv 2110.02439 | 按遗憾近似（正值 GAE）打分 | 否 | 未打开 |
| ALP-GMM，Portelas et al. | CoRL 2019；arXiv 1910.07224 | 按绝对学习进度抽参数 | 否 | 未打开 |
| TSCL，Matiisen et al. | IEEE TNNLS 2019；arXiv 1707.00183 | 按学习曲线斜率抽任务 | 否 | 未打开 |
| Self-paced deep RL，Klink et al. | NeurIPS 2020；arXiv 2004.11812 | 情境分布从易向目标分布逐步移动 | 否 | 未打开 |
| Active Domain Randomization，Mehta et al. | CoRL 2019；arXiv 1904.04762 | 用判别器挑出信息量大的随机化参数 | 否 | 未打开 |
| GMT / AMS / BeyondMimic 等人形动作跟踪的自适应抽样 | arXiv 2506.14770、2511.17373、2508.08241 | 按失败率多抽难动作或难片段 | 否（用失败率，不用步数） | 未打开 |

## 3. 足式机器人相关

| 文献 | 出处 / ID | 内容 | 是否涉及回合长度不均 | 核对 |
|---|---|---|---|---|
| Learning to Walk in Minutes (legged_gym)，Rudin et al. | CoRL 2021；arXiv 2109.11978 | 地形课程：走出地块边界就升级；走不到目标距离一半就降级；最高级解出后随机放回某一级。超时时 critic 用自身预测自举，回报提升约 10–20% | 否。只提到并行数太多时每台机器人的时间跨度变短 | 已核（ar5iv 全文） |
| Rapid Locomotion，Margolis et al. | RSS 2022；arXiv 2205.02824 | 速度指令自适应课程（网格式） | 本次未核到细节 | 仅摘要 |
| ACDR，Okamoto, Kera, Kawamoto | arXiv 2111.10005（投 IEEE） | 四足在随机执行器故障下训练单一策略；hard2easy 课程优于 easy2hard | 摘要未提；PDF 无法解析 | 仅摘要 |
| Multi-Task Learning of Active Fault-Tolerant Controller for Leg Failures | arXiv 2402.08996 | 健康、失电、锁死三种情况的策略并行训练；正文称单一模型难以覆盖相距较远的分布 | 摘要未提任务平衡 | 仅摘要（正文那句来自搜索片段） |
| AcL，Action Learner for Fault-Tolerant Quadruped | arXiv 2503.21401 | 多个故障教师策略蒸馏成一个学生，在 Go2 上验证单关节和双关节故障 | 片段未提 | 未打开 |
| Saving the Limping | arXiv 2210.00474 | 用关节锁死故障做师生训练，零样本迁移到实机 | 片段未提 | 未打开 |
| TOLEBI | arXiv 2602.05596 | 双足；在电机失效课程中训练关节状态估计器 | 片段未提 | 未打开 |

本次没找到讨论"超时与终止区别对待"会影响跨任务数据量的 IsaacGym / IsaacLab 文档或 issue。

## 4. 通才策略在部分已训练任务上完全失败

| 文献 | 内容 | 给出的解释 | 核对 |
|---|---|---|---|
| MetaMorph (2203.11931) | 不做平衡时，10–15% 的形态学不出好策略 | 早终止造成数据"rich gets richer"（与本课题机制相同） | 已核 |
| Hard Tasks First (ICML 2024) | 简单任务压制难任务，产生负迁移 | 简单性偏置 / 负迁移 | 仅摘要 |
| TOPPO (2605.11473) | 多任务 PPO 中尾部任务停滞 | critic 梯度病态，简单任务主导 | 仅摘要 |
| 形态协同设计（2026，搜索片段，题名未核） | 带形态随机化的单一策略收敛到单一步态模式 | 梯度冲突 | 未打开 |
| 2402.08996 | 单一模型难以覆盖相距较远的故障分布 | 分布距离 | 仅搜索片段 |
| XHugWBC（2602.05791） | 通才达到专才约 85% 的水平，不是完全失败 | — | 未打开 |

## 未能检索或未核的部分

- OpenReview 的 PDF 被人机验证页挡住；MetaMorph 改读 ar5iv 版，ICLR 2022 这一出处来自搜索片段和 OpenReview 链接，正文中未写会议名。
- ACDR 的 PDF 无法解析，课程细节和是否提到回合长度都没核。
- DRATS 与 Staggered Resets 只读了 HTML 的前 10 万字符，后约 4 万字符未读。
- 以下论文未打开，内容来自搜索片段或已知文献信息，均标为"未打开"：PopArt、Soft Modularization、PCGrad、CARE、PaCo、PLR、Robust PLR、ALP-GMM、TSCL、SPDL、ADR、Sharma 等。
- 没有逐篇检查 MetaMorph 的后续工作是否沿用或分析了该平衡方案（ModuMorph、HyperDistill、Embodiment Scaling Laws、URMA 等）。一次搜索没发现提及。
- IEEE Xplore（ICRA/IROS/RA-L/T-RO）付费全文、JMLR 全文，以及 IsaacGym / IsaacLab 论坛和 GitHub issue 都没有系统检索。
- 没有检索 Google Scholar 的被引列表（即谁引用了 MetaMorph 4.3 节）。
