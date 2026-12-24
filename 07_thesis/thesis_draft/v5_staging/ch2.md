# 相关技术与平台基础

## Go2-W 平台

Unitree Go2-W 是一款轮足机器人（wheel-legged robot）。全机有 4 条腿，每条腿包含髋（外展与内收）、大腿（俯仰）、小腿（屈伸）3 个关节电机和 1 个驱动轮，共 16 个电机。四条腿分别记为左前腿（FL）、右前腿（FR）、左后腿（RL）和右后腿（RR）。官方的统一机器人描述格式（unified robot description format, URDF）模型文件将 12 个腿关节定义为有限位的转动关节，4 个轮关节定义为无限位的连续关节[@unitree2026urdf]。@tbl:c2-specs 列出厂商与 URDF 的主要参数以及本文的仿真取值。

Table: Go2-W 主要参数 {#tbl:c2-specs}

| 项目 | 标称值 | 仿真取值 |
|---|---|---|
| 站立外形 | 约 700 mm × 430 mm × 500 mm | — |
| 含电池质量 | 约 18 kg | 随机化 |
| 髋 / 大腿 / 轮力矩上限 | 23.7 N·m | 统一 23.5 N·m |
| 小腿力矩上限 | 35.55 N·m | 统一 23.5 N·m |
| 髋 / 大腿 / 轮速度上限 | 30.1 rad/s | 沿用 |
| 小腿速度上限 | 20.07 rad/s | 沿用 |

注：力矩与速度上限取自宇树公开的 URDF[@unitree2026urdf]，站立外形与质量为厂商公布的标称值。

力矩上限沿用 GRAM 的 Go2 配置（23.5 N·m），机器人模型与轮电机设置取自 robot_lab[@robotlab]。

腿关节采用比例微分（proportional-derivative, PD）控制：

$$ \tau=K_p\,(q^{\mathrm{des}}-q)+K_d\,(\dot q^{\mathrm{des}}-\dot q)+\tau^{\mathrm{ff}} $$ {#eq:c2-pd}

其中 $K_p$ 和 $K_d$ 为比例和微分增益，$q$ 和 $\dot q$ 为关节角和角速度，$q^{\mathrm{des}}$ 和 $\dot q^{\mathrm{des}}$ 分别为目标关节角和目标角速度，$\tau^{\mathrm{ff}}$ 为前馈力矩。轮电机取 $K_p=0$，只作速度控制。

## 强化学习与近端策略优化

**马尔可夫决策过程。** 强化学习（reinforcement learning, RL）研究智能体通过与环境交互学习决策[@sutton2018]。环境用马尔可夫决策过程描述：每一时刻 $t$，智能体处于状态 $s_t$，按策略 $\pi_\theta(a\mid s)$ 选择动作 $a_t$，环境以转移概率 $p(s_{t+1}\mid s_t,a_t)$ 进入新状态并给出奖励 $r_t$。目标是最大化折扣回报的期望：

$$ J(\pi_\theta)=\mathbb E_{\pi_\theta}\!\left[\sum_{t=0}^{\infty}\gamma^{t}\,r_t\right] $$ {#eq:c2-return}

其中 $\gamma\in[0,1)$ 为折扣因子。机器人无法获得完整状态，只能得到观测 $o_t$，该问题属于部分可观测马尔可夫决策过程。价值函数 $V_\varphi(s_t)$ 估计从 $s_t$ 起可得的期望回报。优势函数表示在 $s_t$ 下采取 $a_t$ 所得回报相对于 $V_\varphi(s_t)$ 的增量，其估计记为 $\hat A_t$。

在连续动作空间中，策略参数化为高斯分布：策略网络输出均值 $\mu_\theta(o_t)$，动作按 $a_t\sim\mathcal N(\mu_\theta(o_t),\mathrm{diag}(\sigma^2))$ 采样，$\sigma$ 为可学习的标准差。各动作维度的标准差可以独立，也可以由结构相同的维度共用。下文称 $\sigma$ 中独立可训练的分量数为探索噪声参数个数。

**广义优势估计。** 广义优势估计（generalized advantage estimation, GAE）[@schulman2016gae]用参数 $\lambda\in[0,1]$ 对多步时序差分误差加权：

$$ \delta^{\mathrm{TD}}_t=r_t+\gamma V_\varphi(s_{t+1})-V_\varphi(s_t),\qquad \hat A_t=\sum_{l=0}^{\infty}(\gamma\lambda)^{l}\,\delta^{\mathrm{TD}}_{t+l} $$ {#eq:c2-gae}

$\lambda=0$ 时仅用一步误差，方差小但偏差大；$\lambda=1$ 时等于蒙特卡洛回报与价值基线之差。

**近端策略优化。** 策略梯度方法直接沿提高回报的方向更新 $\theta$，但更新幅度过大会导致策略性能骤降。PPO[@ppo]通过限制新旧策略的概率比来控制更新幅度：

$$ \rho_t(\theta)=\frac{\pi_\theta(a_t\mid o_t)}{\pi_{\theta_{\mathrm{old}}}(a_t\mid o_t)} $$ {#eq:c2-ratio}

$$ L^{\mathrm{CLIP}}(\theta)=\mathbb E_t\!\left[\min\!\big(\rho_t\hat A_t,\;\operatorname{clip}(\rho_t,1{-}\varepsilon,1{+}\varepsilon)\,\hat A_t\big)\right] $$ {#eq:c2-clip}

其中 $\varepsilon$ 为裁剪系数。实际训练最小化的总损失为：

$$ L(\theta,\varphi)=-L^{\mathrm{CLIP}}(\theta)+c_v\,L^{V}(\varphi)-c_e\,H[\pi_\theta] $$ {#eq:c2-total}

其中 $L^{V}$ 为价值函数均方回归损失，$H$ 为策略熵，$c_v$ 和 $c_e$ 分别为价值损失系数和熵系数。

PPO 每次迭代分为采集与更新两个阶段：采集阶段所有并行环境同步执行若干控制步并记录数据，用 GAE 计算优势估计；更新阶段将样本分为小批量，遍历若干个周期。学习率按新旧策略的 KL 散度（Kullback–Leibler divergence）自适应调整（见算法 4-1）。

## 仿真平台

仿真采用 Isaac Sim 及其 GPU 版 PhysX 物理引擎，机器人与场景以通用场景描述（Universal Scene Description, USD）格式表示。训练环境基于 Isaac Lab[@isaaclab]搭建，该框架将场景、动作、观测、奖励、终止和参数随机化组织成可配置的强化学习环境。强化学习算法由 rsl_rl[@rslrl]提供。

软件版本为 Isaac Sim 5.1.0、Isaac Lab 2.3.2、rsl_rl 2.0.0 和 PyTorch 2.7。Go2-W 的 URDF 采用 robot_lab[@robotlab]提供的版本（源自宇树模型），训练前转换为 USD 格式。Isaac Lab 在同一场景中同时仿真大量机器人实例，策略网络与仿真在同一 GPU 上运行。本文使用 4096 个并行环境，每次迭代中每个环境执行 24 个控制步后进行一次 PPO 更新。

## 特权信息与上下文编码

仿真中存在实机无法直接测得的量，如地面摩擦系数和电机强度，称为特权信息。价值网络可读取特权信息以提高回报估计的准确性，策略网络读取机载传感器可测得的量，这种非对称结构由 Pinto 等提出[@pinto2018asymmetric]。这种设计使训练时价值函数有更准确的回报估计，从而降低优势估计的方差；部署时不需要价值网络。本文的策略另读取失效标志（第 3 章）。

本文的训练框架基于 GRAM[@gram]。该方法将环境参数组成上下文向量 $c$，通过编码器编码为隐变量 $z=\mathrm{enc}(c)$，策略网络和价值网络均以 $z$ 为额外输入。GRAM 还包含历史编码器和基于认知不确定性的鲁棒模式，不确定性高时策略切换为保守行为。本文仅使用上下文编码器部分：整机网络和对称网络读取部署条件向量 $\hat c$（第 3 章定义）经编码器得到的 8 维隐变量，共享网络直接读取 30 维 $\hat c$；价值网络读取真实上下文 $c$ 经编码器得到的隐变量。GRAM 的策略含适应与鲁棒两个分支，本文只训练适应分支，不使用历史编码器和对抗推力。部署时质量、摩擦和零偏取标称值，策略由 $\hat c$ 得到的特权信息只有失效标志，因此不需要测量地面摩擦等难以获取的物理量。

## 形态对称性与参数共享

机器人的形态对称性指其结构在某种变换下保持不变。设 $g$ 为对称变换，若策略满足 @eq:c2-equiv，则称策略对 $g$ 等变[@ordonez2025symmetries]：

$$ \pi(g\cdot o)=g\cdot\pi(o) $$ {#eq:c2-equiv}

Go2-W 左右对称，前后不对称。利用对称性有三种方式：数据增广[@mittal2024symmetry]、对称损失项，以及在网络结构上保证等变[@chen2026relimb]。本文的对称网络属于第三种。

参数共享是让结构相同的部件共用权重。四足机器人四条腿的关节构成相同，可让一个腿网络依次为各腿计算动作，做法与 MASA[@yan2024masa]相近。参数共享与左右等变是两个独立的性质：本文的共享网络两者兼有，对称网络只有后者。
