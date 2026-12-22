# 中文摘要

轮足机器人电机数量多，行驶中个别电机突然失去输出力矩时，整机受力随即改变，机器人可能失稳。本文以具有 16 个电机的 Unitree Go2-W 轮足机器人为对象，研究在失效位置已知的条件下，如何用单一控制策略使机器人在任意 1 至 4 个电机突然失效后保持直立并继续行驶。首先，在 Isaac Lab 仿真平台上建立电机失效模型，将 2516 种失效组合按左右镜像归并为 1276 类，并建立按失效电机数分层的评价指标。其次，利用四条腿结构相同的特点，设计腿间参数共享的策略网络，通过观测对齐使同一网络依次计算各腿的控制指令，并采用近端策略优化算法训练。最后，与整机全连接网络和左右对称全连接网络进行对比。<!--F:H.abs.main-->【待填:H.abs.main】<!--/F--><!--F:H.abs.k4-->第 10000 次迭代时，同时失效 4 个电机的行驶成功率不超过 0.256。<!--/F--><!--F:H.abs.long-->【待填:H.abs.long】<!--/F-->全部结果来自仿真，未做实机实验。本文给出的失效组合划分与分层评测方法可用于比较轮足机器人的容错控制策略。

关键词：轮足机器人；强化学习；电机失效；参数共享

# Abstract

A wheel-legged robot with many motors may lose stability when individual motors suddenly lose output torque during locomotion. This thesis studies how a single control policy can keep the 16-motor Unitree Go2-W wheel-legged robot upright and moving when one to four motors, whose identities are known, suddenly fail. First, a motor failure model is established on the Isaac Lab simulation platform, the 2516 failure combinations are grouped into 1276 classes under left-right mirroring, and an evaluation metric stratified by the number of failed motors is defined. Second, because the four legs share the same structure, a policy network with parameters shared across legs (the shared network) is designed: through observation alignment, the same network computes control commands for each leg in turn. The policies are trained with proximal policy optimization. Third, the shared network is compared with a whole-body fully connected network and a left-right symmetric fully connected network. <!--F:H.abs_en.main-->【待填:H.abs_en.main】<!--/F--><!--F:H.abs_en.k4-->At 10000 iterations, the locomotion success rate when four motors fail simultaneously does not exceed 0.256. <!--/F--><!--F:H.abs_en.long-->【待填:H.abs_en.long】<!--/F-->All results are from simulation; no real-robot experiments have been conducted. The evaluation protocol can be used to compare fault-tolerant controllers for wheel-legged robots.

Key words: wheel-legged robot; reinforcement learning; motor failure; parameter sharing
