# 普查后的论文、实现与创新空间核查

日期：2026-11-25。对应本地仓库基线：`4a4fe0d`。研究平台：Go2-W；周期：3–4 个月。本轮只阅读论文、官方项目和源码，没有安装环境、启动训练、验证服务器兼容性或操作机器人。

本文保存历轮核查证据；§1–11 为 2026-11-25 的实现审查，§12 为 2026-11-26 的综合复审补充。当前综合取舍见[决策备忘](../decision_memo.CN.md)，用户已确认的决定见 [STATUS](../../../STATUS.CN.md)。旧“主复现首选”不自动覆盖新的研究取舍。

## 1. 结论先行

**如果现在必须选择一个主复现基础，推荐 MoE-CTS / RoboGauge。** 它的正式发表、训练、评估、权重和部署链相对完整，部署使用本体感觉；新版工程提供现代软件栈和可量化的训练成本。它仍然需要 Go2-W 适配，而且它的公开算法本身不是我们的创新。

**LoComposition 是最值得上调的另一篇基础论文。** 它的问题、消融和现代软件栈清楚，训练与 Go2 部署实现较全。但原实机高程图使用 Vicon 配准；解决现有雷达与里程计条件之前，不能把它当成不增加感知工程的方案。机械功率、接触惩罚、静态负载和真实电耗优化的简单扩展已经有大量先例。

**AugMPC 是学习与传统控制结合的强备选。** 代码、模型与轮足平台基础比早期记录完整，但把其 MPC 与硬件栈接入 Go2-W 的工作大于接入一个关节策略。

FPO++、PEGrad 均有研究价值，**不宜仅因方法新、论文级别高就升为主线**：前者的容易想到的扩展已被近邻覆盖，后者公开的 Go2 实验工程不完整。风险感知策略选择可作为适应方向备选。

**本轮没有确认一个可以诚实声称“已通过首创性审查、可以保证投稿”的最终创新点。** 查重已足以否决一批简单组合；保留的研究问题与立项条件见 §7。复现基础可以推荐，创新主张不能用换平台、换名称或没有搜到相同标题代替论证。

## 2. 核查范围与证据强度

输入为 Claude 的会议相关条目 385 篇、期刊条目 151 篇，以及轮足预印本登记 69 篇；这些集合重叠，不能相加作为独立论文总数。原始普查范围和访问限制见 [会议](../screening/venue_sweep_2025_2026.md)、[期刊](../screening/venue_sweep_journals.md)、[预印本](../screening/saturation_closure.md)。

本轮从清单中抽取直接影响选题的工作，对下表中的论文核查正文或对应专题、作者项目与公开实现，并追踪生成式控制、教师—学生、能耗、接触、热控制及策略评估的近邻。各条目的访问深度分别注明；**没有逐篇精读全部普查条目，也没有进行性能复现。**

复现条件按功能判断：

1. 有官方网页，不代表有训练代码。
2. 有优化器，不代表机器人任务与部署也公开。
3. 有权重播放，不代表能重新训练论文的方法。
4. 有新版本，不代表与原论文同配方、同结果。
5. 原平台可复现，不代表 Go2-W 可以直接使用。

## 3. 候选比较

“重点”表示值得保留为主复现候选；不等于延伸课题已经成立。

| 论文 / 框架 | 问题与方法 | 已核实的公开范围 | 影响选择的主要问题 | 本轮位置 |
|---|---|---|---|---|
| MoE-CTS / RoboGauge，RSS 2026 | 多地形历史表征；用跨模拟器测试评估迁移表现 | 原论文分支、现代 Lab 分支、评估、ONNX、Go2 部署 | 分支配方不同；轮足需重训；“加 MoE”不新 | **主复现首选** |
| LoComposition，作者标注 CoRL 2026 录用 | 将任务、运行约束、能量与地形感知分工 | PPO、环境、消融、指标、traced 策略、ROS2 Go2 栈 | 高程图与位姿链；能耗扩展容易重复 | **重点备选** |
| AugMPC，RA-L 2026 | RL 学接触与导航参考，MPC 实现动力学控制 | 算法、环境、容器、B2-W/Centauro 模型等 | Go2-W MPC 与硬件桥接、多进程集成 | **学习+控制备选** |
| FPO++，作者标注 CoRL 2026 Oral | 不显式求动作似然的 flow 策略梯度 | Go2 等任务训练、播放、导出；操作微调 | Go2 实机链与权重未核到；强 PPO 并非全面较差 | 条件候选 |
| PEGrad，CoRL 2025 | 处理节能与任务梯度冲突 | SAC、优化器、标准基准 | 未见 AMP/PPO/Go2 训练部署工程 | 算法组件、对照 |
| 风险感知 RL + Bandit，ICRA 2026 | 不同风险策略与部署时在线选择 | CVaR-PPO/SAC、Bandit、Isaac Lab 任务 | 文档不完整；需可计算回报；选择有探索代价 | 适应方向备选 |
| LocoWM，2026 预印本 | 基础策略、预测模型与残差策略 | Go2-W 训练、主要仿真评价；同作者另有基础策略部署 | 无论文权重；三网络实机部署需补；方法增益需强消融 | 原生轮足工程参考 |
| PACE，IJRR 2026，沿用既有发表核验 | 悬空执行器辨识、物理建模与迁移 | 辨识代码和部分数据；运动训练未公开 | 轮足应用不新；接触辨识有可观测性要求 | 保留原方案，不默认首选 |
| SimDist，RSS 2026 | 仿真世界模型预训练，真实数据适应动力学 | 训练/规划框架、Go2 权重；数据需生成 | 数据、感知、JAX 与在线规划集成 | 高工作量备选 |
| FlashSAC，RSS 2026 | 稳定并加速大规模 off-policy RL | 多仿真器训练框架、现代依赖与 Blackwell 配置 | 速度收益不等于新的轮足科学问题 | 训练算法强对照 |
| DMO，CoRL 2025 | 仿真提供轨迹，学习模型提供动力学梯度 | DFlex、Go2 walking；部分算法仍 WIP | 旧 Gym 栈，模型梯度与训练移植工作 | 方法参考 |
| FDM，RSS 2025 | 感知前向模型预测闭环响应与失败，辅助 MPPI | 训练、评估、模型、ROS 集成 | 原低层策略不公开，默认替代策略结果不同 | 模型与规划参考 |
| OCR / One Filter，T-RO 2026 | 雷达条件可达性与扰动估计安全过滤 | 数据生成、训练、校准、仿真、硬件参考 | 旧依赖；Go1 底层与平面动力学需适配 | 安全方向备选 |
| SATA，RSS 2025 | 渐增力矩与频率课程，学习力矩控制 | Go2 torque 训练与播放 | Isaac Gym 旧栈；16 通道力矩部署风险较高 | 控制接口参考 |
| MUJICA，ICRA 2026 | 轮足统一移动、攀爬、恢复与技能选择 | 全文、网页、视频 | 官方 GitHub 实为网页，没有训练任务/权重 | 重要相关工作 |
| TIN，ICRA 2026 | 多模态模仿与教师可模仿性 | 官方摘要与 DOI | 公开全文和代码未定位，不能完整审核实验 | 重要相关工作 |
| 预测功率选步态，IROS 2025 | 功率预测选择名义步态，加残差 RL | 部分 PMTG sim2sim、actor/adaptation 权重 | 未见功率预测与选择器的训练链 | 能效直接近邻 |
| AWARE，RA-L 2026 | 轮足动态障碍闪避 | 全文和视频 | 未定位训练代码；原实验依赖动捕障碍与机器人 | 暂不主复现 |
| VRA，RSS 2026 | 电压约束下的关节加速度可实现性 | 电机固件、CAN、Simulink 与试验工具 | 自定义驱动硬件，非 Unitree SDK 即可等价实现 | 执行器物理参考 |
| TERRA，作者项目标注 CoRL 2026 | 任务相关模型误差引导主动探索与适应 | 世界模型训练、适应与 MPPI 示例 | README 明说 RL 管线不在仓库；示例是 dummy 权重 | 关键查重、部分实现 |
| ROGER，RSS 2025 | 训练中自适应调整奖励/约束增益 | 自定义环境、PPO、优化器 | 旧依赖，不是 Go2-W 完整工程 | 约束训练对照 |
| CaT，IROS 2024 | 用违反约束的程度改变终止/折扣 | 原框架及现代 Lab 发布 | 是组件；加一种约束不是自动创新 | 工程组件、对照 |
| ConsMimic，CoRL 2025 | 在任务最优性约束下学习风格 | 论文和作者项目 | 本轮未核到独立官方源码入口 | 目标分离查重 |

## 4. 最值得保留的复现基础

### 4.1 MoE-CTS / RoboGauge

**作者问题与方法。** 作者关注复杂地形中的策略表征及昂贵、危险的实机筛选。MoE 用于历史表征的潜变量编码，RoboGauge 用多环境 sim2sim 指标评估策略。它不是“多个滚动/踏步动作专家直接加权”的现成轮足方法。[RSS 正式记录](https://roboticsproceedings.org/rss22/p156.html) · [正文及附录](https://arxiv.org/html/2602.00678v2)

**证据的边界。** 论文有 HIM、DreamWaQ、CTS 等基线及表征消融。迁移可预测性的证据仍不足以证明对任意新平台和任意策略族都可靠；选择最优检查点的结果也不能当作跨种子平均。它没有证明 MoE 本身优于任何同容量、更长历史或调优后的替代结构。

**公开工程。** [训练仓库](https://github.com/wty-yy/go2_rl_lab)、[RoboGauge](https://github.com/wty-yy/RoboGauge)、[部署分支](https://github.com/wty-yy/unitree_cpp_deploy/tree/go2)构成明确入口；部署权重使用 Git LFS。原 `gym` 分支保留论文及多个消融，现代 `lab3.0` 调整了历史长度、地形、增广及电机模型，不能混用为同配方对比。

**成本不能继续照搬旧记录。** 作者新[性能说明](https://github.com/wty-yy/go2_rl_lab/blob/lab3.0/docs/from_gym_to_lab.md)报告 RTX4090、8192 环境约 2.65 秒/迭代、9.13 GiB。按 82.5k 迭代外推约 61 小时，只是计算估算，不是服务器上的完整实测。公开 Lab 栈为 Sim6.2/Lab3.0，需独立环境；不应覆盖已有5.1。

**Go2-W 工作。** 保留历史编码和 PPO 框架，接入12腿位置+4轮速度动作、轮速观测、轮接触与地形奖励；修改 MuJoCo 模型及部署读写；重训对应非MoE同配方基线。已有12腿 Go2 权重不兼容16动作，不能直接“取出四个额外输出”。部署不要求额外高程图，是它相对感知路线的工程优势。

**评价仍需独立参考。** 原文的迁移指标验证与速度跟踪实验使用动捕。Actor只用本体感觉，不等于评价机体滑移和真实速度也不需要外部参考。本项目可评估外置相机+标记或独立里程计，但须核验其误差、时间同步与地面适用性，不能用依赖轮速的里程计自证轮子没有打滑。

**为何推荐。** 完整框架有利于较早获得可验证的复现成果，并为研究留出时间；历史、编码器、模型选择均可审计。它是**复现起点首选，不是已经成立的投稿课题首选**。LoComposition和AugMPC具有更直接的控制问题，但额外感知或MPC桥接使当前工程成本更高。MoE-CTS的接触变化评估问题具有潜在价值，必要性尚需证据，不能由代码完整度代替。

### 4.2 LoComposition

**作者问题。** 作者将任务要求、运行极限、步态偏好和地形适应分开：跟踪奖励、CaT约束、机械功率惩罚、高程图。能量项仍有权重及训练日程，不能称完全免调参。[正文、表2与附录H](https://arxiv.org/html/2606.15896v1) · [作者录用说明](https://www.loukaskordos.de/publications/)

**实验读法。** 仿真12种子中，LEP与复杂奖励RP的平地机械CoT为0.28与0.64、运行约束违反率为0.50%与13.3%；这是特定协议的机械功，不是电池续航提升。LP没有节能项，部分地形通过指标更好；盲策略失败也说明移除感知会改变方法能力。

**实现与实际输入。** [官方仓库](https://github.com/LouKordos/locomposition)含训练、评估、消融、导出策略和ROS2实机栈。Actor不直接读取机体线速度，但读取13×11高程图；[部署说明](https://github.com/LouKordos/locomposition/blob/main/docs/sim2real.md)要求地形地图和位姿。原实机用Vicon配准；提供替换里程计接口不等于已验证无动捕替代。策略50Hz、PD目标循环500Hz；现代依赖为Python3.11/Sim5.1一代，较接近现有服务器。

**Go2-W 工作。** 增加轮速动作和观测，移除错误的“轮子必须像脚一样静止”约束，建立滚动接触资产与评价；接入可靠的雷达里程计和高程图。删去感知只复现盲消融，不能声称完成了完整粗糙地形方法。

**为何没有直接排第一。** 它很适合学习研究设计和做强复现，但感知链增加工期；“CaT+能量+滚动约束”已不足立题。若实验室已有可靠高程图、希望重点研究感知与运动协调，其优先级可以超过MoE-CTS。

### 4.3 AugMPC

**问题与方法。** 固定接触时序限制运动，直接优化离散接触又昂贵。高层RL给机体参考和接触安排，低层MPC处理动力学与执行。论文主要定量任务是平地跟踪和非周期接触，不应扩写为已解决复杂地形通用运动。[全文，尤其§IV-E、V与VII](https://arxiv.org/html/2603.10878v1)

**公开工程。** [算法](https://github.com/AndrePatri/AugMPC)、[环境](https://github.com/AndrePatri/AugMPCEnvs)、[容器](https://github.com/AndrePatri/ibrido-containers)及[B2-W/Centauro模型](https://huggingface.co/AndrePatri/AugMPCModels)均有公开资源。新旧栈与文档存在不同步，不能把旧模型自动套到最新容器。

**实际工作。** 论文部分闭环只用IMU和关节编码器，不能因没有动捕而否决。Go2-W仍需机器人模型、动力学约束、控制器配置及Unitree接口。大规模训练还受并行CPU-MPC求解限制，两张GPU不是全部成本。它最适合研究RL与MPC明确分工的课题，不适合同时重写控制框架、感知和生成策略。

### 4.4 FPO++：保留，但撤回过早的优先推荐

**作者贡献。** 在原FPO基础上，用逐样本代理ratio和非对称信赖域，使不显式计算动作似然的flow策略梯度更适用于机器人任务。它首先是优化方法论文，不是轮足恢复或模式切换论文。[项目页](https://hongsukchoi.github.io/fpo-control/) · [2026-10-13 v2全文](https://arxiv.org/html/2602.02481v2)

**决定性限制。** Go2/Spot是仿真，实机是G1与T1；附录C.3中调好熵与学习率的高斯PPO在动作跟踪return更高；ASPO在部分任务被关闭。不能由表达能力推导全面优越，也不能把PPO误解为对多种专家动作做MSE平均。

**公开实现。** [官方训练代码](https://github.com/amazon-far/fpo-control)有Go2任务、flow网络、优化器、播放和含积分过程的ONNX导出。未在运动说明、权重文件和Releases中核到Go2 checkpoint与Go2 SDK部署；操作任务另有BC模型。官方安装脚本为Sim4.5/Torch2.5.1 cu121，Blackwell应迁移而非原样执行。原Go2 actor含线速度，Go2-W需要可靠估计或重新训练估计器。

它适合作为生成式RL研究底座；但“接上轮子+动作更顺”没有充分创新性。已公开代码不等于3–4个月的投稿方案已成立。

## 5. 容易误判的其他候选

### 5.1 PEGrad与风险感知策略选择

[PEGrad正式论文](https://proceedings.mlr.press/v305/peri25a.html)处理任务与节能梯度冲突。保护的是局部一阶优化方向，不是实机闭环成功或硬安全保证。标准基准用力矩绝对值代理；Go2实验证据也不能推导长期电池续航。[仓库](https://github.com/pvskand/PEGrad)递归树主要是SAC与优化器，未见完整Go2 AMP/PPO、示范、部署和权重。递归多目标优先级已经出现在作者未来工作中，不宜当作独立首创。

[风险感知论文](https://arxiv.org/abs/2510.14338)用CVaR训练不同风险程度的策略，再用Bandit依据实际表现选择。[官方实验室](https://practice-lab-ucla.github.io/publications/)列为ICRA2026，[代码](https://github.com/practice-lab-ucla/safe_locomotion)有训练和Bandit测试。README仍是模板，但源码并非空壳。需要处理实际回报测量、策略切换与探索代价；“已有一族策略后在线挑选”就是原贡献，不能重提为创新。

### 5.2 原生轮足不等于可以直接复现

- **MUJICA：**[全文](https://arxiv.org/html/2605.13058v1)与[官方网页仓库](https://github.com/HyzenthlayER/mujica)分别核查。动作接口匹配Go2-W，但仓库只有网页、图片、视频；被注释的模板Code链接不是训练实现。
- **TIN：**[ICRA官方摘要](https://ras.papercept.net/conferences/conferences/ICRA26/program/ICRA26_ContentListWeb_5.html)和[DOI](https://doi.org/10.1109/ICRA57385.2026.11696471)可核。MDN和可模仿性教师奖励很相关，但全文/代码未定位，不能仅凭摘要判定易复现。
- **预测功率选步态：**[论文](https://arxiv.org/html/2601.10723v1)研究预测能耗、选择步态及残差。[公开sim2sim](https://github.com/xu-yang16/wheeled-quadruped-sim2sim)有actor/adaptation `.jit`，未见预测网络与步态选择训练。应写“部分方法和模型公开”，不是“无权重”或“训练完整”。
- **LocoWM：**[论文仓库](https://github.com/zhaozijie2022/locowm)有主要训练；[同作者基础工程](https://github.com/zhaozijie2022/LocoWheeledLegged)有Go2-W部署、映射和配置。后者不是论文三网络部署，也没有使论文权重凭空公开。[论文](https://arxiv.org/html/2609.39179)是否真正需要未来预测，仍须与同容量历史/辅助监督模型比较。
- **AWARE：**[全文](https://arxiv.org/html/2604.23761)有动态闪避与传统控制比较；[项目](https://aware-ral-2026.github.io/)未核到训练实现，硬件依赖外部机器人及障碍物状态，工程范围明显较大。

### 5.3 好论文可以是查重或对照，而不是主工程

- **TERRA：**[论文](https://arxiv.org/html/2610.38657v1)已将任务相关模型误差用于探索；[仓库README](https://github.com/CLeARoboticsLab/terra)明确RL管线未包含，快速示例使用dummy checkpoint。它直接限制先前“任务相关主动试探”创新故事，但不满足整篇端到端复现条件。
- **VRA：**[论文](https://arxiv.org/html/2605.10696v2)研究电压限制下的加速度可实现性；[代码](https://github.com/ZLWSSS/VRA_Drivers)是自定义电机驱动、通信及Simulink。Unitree的力矩字段不等于开放其FOC与相电压控制。
- **FDM：**[官方代码](https://github.com/leggedrobotics/fdm)披露原低层运动策略不公开，默认换成标准IsaacLab策略，且报告过地面下沉问题。已有训练与模型，仍不能保证原论文数字对齐。
- **DMO：**[代码](https://github.com/machines-in-motion/DMO_code)声明DFlex及Go2 walking已支持，其他部分WIP。它研究梯度计算，不是直接提供可任意替换本体的世界模型控制器。
- **OCR安全过滤：**[论文项目](https://sia-lab-git.github.io/One_Filter_to_Deploy_Them_All/)与[代码](https://github.com/albertklin/observation-conditioned-reachability)覆盖训练、校准、模拟和硬件参考。观测是雷达/状态，输出是过滤后的速度指令。它约束平面避碰，不等于保证机器人不滑、不翻或关节不超限。
- **FlashSAC：**[RSS正式记录](https://roboticsproceedings.org/rss22/p099.html)和[代码](https://github.com/Holiday-Robot/FlashSAC)已核，有现代依赖与Blackwell安装说明；可作为训练算法对照。只把PPO换成FlashSAC尚无新的控制问题。
- **SATA：**[官方Go2力矩代码](https://github.com/marmotlab/SATA)存在，但旧Gym栈需迁移，轮腿全力矩策略的硬件验证难于常用位置/速度接口。

## 6. 查重结果：哪些不能直接作为创新

| 初看合理的提法 | 已有工作与来源 | 对本项目的判断 |
|---|---|---|
| flow比高斯更有表达力，迁到Go2-W | [FPO++](https://arxiv.org/html/2602.02481v2)、[GenPO](https://github.com/wadx2019/genpo)已有腿足任务 | 换本体和表达能力不是充分贡献，须有任务必要性与强高斯对照 |
| 用过去动作初始化flow、提高时间连贯性 | [Temporal Policy](https://arxiv.org/abs/2607.29482)、[WarmPrior](https://arxiv.org/abs/2605.13959)、[Streaming Flow Policy](https://siddancha.github.io/streaming-flow-policy/) | 已有直接技术先例 |
| 根据状态减少去噪次数 | [D3P](https://arxiv.org/abs/2508.06804) | 自适应推理步数已有；不能只靠实现轮足版立题 |
| 给flow加安全投影 | [CS-Pi](https://arxiv.org/abs/2611.08654) | 约束满足采样已拥挤，不自动给出闭环保证 |
| flow做动作白化或通道加权 | [Preconditioned Score and Flow Matching](https://arxiv.org/abs/2603.02337) | 固定尺度预处理已知，需超过调温度与归一化 |
| 研究位置/速度/力矩哪个动作空间更好 | [Action Space Design](https://proceedings.mlr.press/v270/esser25a.html)，CoRL2024、论文集2025 | 已有轮足实验；不是ICML2025，不能重复其问题定义 |
| 教师要考虑学生可模仿性 | [Student-Informed Teacher Training](https://rpg.ifi.uzh.ch/docs/ICLR25_Messikommer.pdf)、[Realizable Students](https://arxiv.org/abs/2505.09546)、TIN | 教师奖励加模仿误差/信息约束已有 |
| 节能、任务与安全分开优化 | [LoComposition](https://arxiv.org/html/2606.15896v1)、[PEGrad](https://proceedings.mlr.press/v305/peri25a.html)、[ConsMimic](https://proceedings.mlr.press/v305/wen25a.html) | 功能分离和递归目标不是空白 |
| 用机械功率与力矩平方共同代替简单reward | [SoloRL](https://www.nature.com/articles/s41598-023-38259-7)、[PACE新版](https://arxiv.org/html/2509.06342v2)、[FLORES配置](https://github.com/ZhichengSong6/FLORES/blob/main/code/HIM_FLORES/mdog_config.py) | 电与机械损耗、静态负载代价已有 |
| 真实电池数据学功率模型，再回仿真优化 | [Fine-Tuning Hard-to-Simulate Objectives](https://hard-to-sim.github.io/) | 已有ICRA2025直接先例，不宜再称首创 |
| 接触门控后分别惩罚纵向空转、横向滑动 | [SkateNav §5.6.1](https://arxiv.org/html/2610.25962v1)、[CTBC](https://ctbc-for-wheeled-bipedal-robots.github.io/static/pdfs/ICRA2026.pdf) | 关键设计已有，主动/被动轮差异不足自动构成新机制 |
| 用滚动约束解决轮足切换 | [Keep Rollin’](https://dbellicoso.github.io/assets/pdf/bjelonic2019keep.pdf)、[Rolling in the Deep](https://www.markobjelonic.com/publications/files/2020_ral_bjelonic.pdf) | 滚动非完整约束是既有控制基础，不是新发现 |
| 温度进策略、热残差、均载降温 | [温度约束](https://arxiv.org/abs/2603.01631)、[热残差](https://arxiv.org/html/2605.27046v3)、[Go2-W长距离](https://arxiv.org/html/2606.21387v1) | 简单热感知组合已有，部分还是近期未定发表的工作 |
| 任务导向主动采数据提升恢复 | [TERRA](https://terra-explore.github.io/) | 已有非常接近的问题与机制；不能忽略车辆/行星车先例 |
| 少量实机数据校准大规模仿真评价 | [SureSim](https://suresim-robot-eval.github.io/)、[Illy-Net](https://www.jkros.org/_common/do.php?a=full&aidx=46105&b=33&bidx=4174) | 校准、排序与减少实机试验本身均已有；须界定新的接触事件问题 |

传统控制也必须认真比较。[2026轮足地形自适应滚动控制](https://journals.sagepub.com/doi/10.1177/09544062261490615)已有模型控制的省能结果；[Go2-W主动载荷转移](https://arxiv.org/abs/2606.26313)已有MPC与低层RL组合。不能把“传统控制只能固定步态、不会自适应、计算总是更慢”当作选题前提。

## 7. 仍可研究什么：边界明确，不提前宣布首创

### 7.1 随主复现优先考察的问题

**首个验证假设：轮足滚动—踏步及接触变化时，跨仿真评价能否正确筛出可部署的策略？**

这是对MoE-CTS/RoboGauge适用范围的具体问题。轮子使“关节轨迹接近”和“车身运动正确”更容易分离：轮速可能正常，机体却侧滑；平均跟踪良好，也可能掩盖低台阶或滚动—踏步转换时的失败。它不是已经证实的事实，需用配对数据确认。

能形成方法研究的条件是：存在**重复出现、可归因、简单替代方法无法消除的模型选择错误**，再提出针对性的评估或筛选机制。仅把RoboGauge增加几个轮速指标、改加权系数、计算一次相关系数，不够。

必须检验：

- 同一候选策略池，旧RoboGauge、任务return、简单最差分组指标分别选出谁；真机后悔值和排序是否真的不同。
- 错误是否集中在有物理含义的接触事件，而不是由kp/kd不一致、观测错误或动作尺度造成。
- 训练/校准与测试按策略、地面和指令留出，避免用同一批真机结果既设计指标又证明指标。
- 与SureSim/简单回归校准比较；小样本闭环试验不自动具有统计覆盖保证。

最小对照必须先于新指标设计：

| 对照 | 回答的问题 |
|---|---|
| 训练return、原RoboGauge | 复杂筛选是否比现成分数更有用 |
| 事件分组后的最差组/尾部误差 | 是否只是平均分掩盖失败，用简单分组就能解决 |
| 线性或单调校准 | 是否只需要少量真机数据纠正偏置 |
| SureSim式配对推断，按其原目标实施 | 仿真能否减少真实表现估计的不确定性；它不是现成的策略排序算法 |

各组使用相同策略池和真机数据预算。独立位姿/速度测量是前置条件；若只有轮编码器推算的机体速度，不足以支持侧滑归因或可靠的部署排序。

如果问题成立，新增贡献应是**识别并修复轮足接触变化引起的筛选偏差**，而非“首次给轮足做benchmark”。若简单分组指标已经解决，则应把成果定位为复现与评估研究，不强行包装为新算法。

### 7.2 FPO执行作用尺度：有数学依据，但难度更高

严格等价地把动作坐标改成 `a'=Da`，并同步变换源噪声、flow与路径后，CFM平方误差由 `eᵀe`变成`eᵀDᵀDe`；FPO代理ratio一般改变。真实密度比的Jacobian则会相消。这是可分析的性质。

但固定动作归一化、白化和ratio温度就可能解决，且动作坐标若改变而探索分布没有同步改变，实验本身并不等价。因此，**把腿位置、轮速度分成两个权重不是一个已成立的新方法**。接触/饱和相关的执行度量更复杂，还需处理降秩、估计误差与代理目标解释；GenPO/GenPO++的精确ratio也是必要对照。对当前工期，不优先投入这一理论路线。

### 7.3 不建议立刻启动的方案

- **LoComposition+轮足能耗/滑移约束：**复现价值高，现有提法被§6多项先例覆盖。
- **多个策略+门控/在线选择：**已有MoE、Bandit、技能选择、教师学生及模式条件方法，需要新的具体问题。
- **PACE+低维轮地参数：**经典辨识和接触参数拟合不是天然算法创新；必须先证明可辨识性、收益及与调优域随机化的区别。旧备忘可以保留，不作为已获投稿保证的方案。
- **FLAIR/TAM/LocoFormer简单融合：**问题、控制层和公开条件并不相同，不以组合数量构成贡献。

## 8. 复现与研究怎样组织

本表是工期估算，不是已运行记录；选择主线后只执行一条，不同时重建三套系统。

| 阶段 | 目标与产出 | 判断标准 |
|---|---|---|
| 1：约1–2周 | 固定MoE-CTS分支与版本；复核原Go2权重、sim2sim，并重做一项关键表征对比/消融 | 原论文配方、新版工程各有记录；Lab版另做同配方非MoE对照，不能混用旧版权重冒充重训 |
| 2：约2–3周 | 接入Go2-W训练/部署；先稳定完成低速平地与有限低台阶任务 | 观测、混合动作、伺服、归一化、时序与评估状态来源一致 |
| 3：与前两阶段并行，第3周作工程判断 | 建立独立测量、候选策略池与接触变化测试；先查配置和模拟器内异常 | 测量链或策略池无法建立，不继续扩大“预测可靠性”课题；转用LoComposition复现路线，且须先具备地图/里程计条件 |
| 机制窗口：稳定Go2-W闭环后约1周 | 用少量配对实机测试核查§7.1及简单对照 | 异常不存在或简单校准已解决，不开发新筛选网络；保留复现结果，结束该创新假设 |
| 4：约3–4周 | 只针对已定位机制开发一种方法 | 明确继承、改动及新增贡献，不同时引入大量新模块 |
| 5：约3–4周 | 多种子、留出地面/指令、强基线、消融与Go2-W实机 | 报告任务结果、约束、延迟、样本和失败；不只比较最好视频 |
| 6：约2周 | 统一统计与论文论证，补关键实验 | 主张不超过证据；复现、适配和研究贡献分别陈述 |

复现范围应写成“**原论文Go2仿真核心结果复现+Go2-W适配与实机验证**”；若没有原Go2实机及原动捕条件，不称完整重做全部论文实验。部署可用性与研究机制前期并行核验，但不能在轮足闭环尚不存在时承诺已有轮足配对真机结论。表中阶段可交叠，总体仍需保留至少两周写作与补验余量；若备选路线条件也不满足，应重新决策，不能靠延长工程掩盖研究问题不成立。

## 9. 资源与输入输出：共同底线

- 服务器已有记录为2×RTX PRO5000 Blackwell、单卡约48GB、96线程、251GiB内存。两卡显存不是自动合并；优先独立种子/对照，分布式是否划算需实测。作者4090计时不等于本服务器计时。
- 关节策略的常用Go2-W动作是12腿位置目标+4轮速度目标；轮角是连续转动量，不能照搬腿的默认姿态和位置限制。Unitree SDK2提供底层指令基础，具体带宽、有效反馈与控制权限仍须现场验证。
- 本体关节、IMU可作为观测基础；机体线速度、高程图、接触力、真实滑移和电池功率分别核实来源。消息定义存在某字段，不代表当前机器人提供有效、足频、同步的数据。
- Actor、Critic、训练奖励和评估各自的信息权限应分开。评价可以使用外部参考，不等于部署Actor也依赖它；反过来，Actor不读线速度也不代表整个感知链不需位姿。
- 对于力矩层、加速度层或MPC层方法，必须保留其执行器与动力学假设。不能因SDK可发16个数字就认为方法完整迁移。

## 10. 可追溯版本

以下是本轮只读API及源码核查时的提交；未克隆到本地，也未执行。

| 官方仓库 / 分支 | 提交 |
|---|---|
| `wty-yy/go2_rl_lab` / `lab3.0` | `6c95d9feef4814c25eb6536e61bb38e1d1d718d4` |
| 同仓库 / `gym` | `24859ea57953624de8208ddc11b606ebfec5c99c` |
| `wty-yy/unitree_cpp_deploy` / `go2` | `4f71bf3d7133f3f20f1a4830730d30bb0d63c91e` |
| `wty-yy/RoboGauge` | `add2c7ee0185ea8fd93d242f86e1c8cac6e9913b` |
| `LouKordos/locomposition` / `main` | `b1149c8074f7df84450fe67649ee5e14dc971042` |
| `AndrePatri/AugMPC` / `ibrido` | `d695aeecd61bed5f19b333b41005d7edb72096b3` |
| `amazon-far/fpo-control` / `main` | `8f460e4415a2a6debfbeb689093f5e36140bd178` |
| `pvskand/PEGrad` / `main` | `444049363e9d1e01c7fa9bba8c71ca4c579da08b` |
| `practice-lab-ucla/safe_locomotion` / `main` | `47c3bbc1840aeca6d2bdeb9383650b0b9ce9a8a8` |
| `zhaozijie2022/locowm` / `main` | `c2a772f83ee02b61200261af79e458ee68633f84` |
| `zhaozijie2022/LocoWheeledLegged` / `main` | `015b8230b1a21331ab6d2b054a2ef8f1e435db84` |
| `HyzenthlayER/mujica` / `main` | `d0d4945b1a3ebeab3e82b93d3552faea97609fca` |
| `CLeARoboticsLab/terra` / `main` | `71956eccc6d71da37e11f69281e7069388589a7f` |
| `albertklin/observation-conditioned-reachability` / `main` | `92d14861fcb0bf9ca663738e93a7c156afa62b0a` |
| `Holiday-Robot/FlashSAC` / `main` | `87edc9061150ae9e962dd84e6544e27a1554b3ab` |

## 11. 尚未解决的事实与判断

1. TIN公开全文与实现未定位；部分IEEE页面受访问限制。不得据此断言作者没有任何代码。
2. LoComposition录用由作者记录支持；本轮未穿透OpenReview验证正式决定。FPO++ Oral由作者项目页支持；MoE-CTS、FlashSAC已核到RSS正式论文集。发表证据强度不混写。
3. 服务器兼容性、运行速度与实机链都未在本轮执行验证。
4. Go2-W现有雷达型号、可靠里程计/地图和有效低层反馈决定感知与辨识路线成本；不借用其他Unitree平台条件作已确认事实。
5. 多数简单延伸已被明确先例覆盖；§7保留的是研究问题，尚未取得足够数据支持方法必要性，更未确认录用潜力。当前可以决定先复现什么，不能把这个决定写成已证明首创。

## 12. 2026-11-26 综合复审补充

本次在 Claude 全部方向和本文件既有重点核查之上，独立审查策略/学习与控制、辨识/能效/世界模型、适应/容错三组，并回读关键原文和源码。所有方向已纳入综合取舍，但没有逐篇精读整个普查目录，不宣称全领域穷尽。未安装、启动训练或操作硬件。

### 12.1 主论文前置条件与当前结论

用户明确质疑 IIT 为预印本，主复现不能悄然放宽到“有代码即可”。IIT、LocoWM 等仍是需要纳入查重的前沿实现；RJM、DreamFLEX 等正式论文缺少已核实完整训练发布，同样不能按标题认定复现条件齐全。

**正式基础论文与后续研究联系综合最优的建议为 GRAM，而不是 IIT。** MoE-CTS 的代码链仍优于很多候选，但它的评价延伸缺少先验失效证据且需要较大实机策略池；不能直接沿用工程排名作为研究排名。完整选题与实验范围统一见[决策备忘](../decision_memo.CN.md)。

### 12.2 发表与公开条件的新增核查

| 工作 | 本轮核查 | 影响 |
|---|---|---|
| GRAM | [MERL 正式记录](https://www.merl.com/publications/TR2026-057)、[最终稿](https://www.merl.com/publications/docs/TR2026-057.pdf)、[官方仓](https://github.com/merlresearch/gram)；RA-L 2026，11(2):2218–2225，DOI 10.1109/LRA.2025.3641155 | 正式主复现首选，不写成 ICLR 2025 录用 |
| AugMPC | RA-L 11(5):5797–5804，2026，DOI [10.1109/LRA.2026.3675839](https://doi.org/10.1109/LRA.2026.3675839) | 有轮足基础，但 Go2-W MPC/执行接口集成不轻 |
| PACE | IJRR 2026，DOI [10.1177/02783649261459628](https://journals.sagepub.com/doi/10.1177/02783649261459628)；[作者 #30](https://github.com/leggedrobotics/pace-sim2real/issues/30)确认运动训练未完整发布，[#36](https://github.com/leggedrobotics/pace-sim2real/issues/36)明确悬空不覆盖滚阻/滑移 | 可复现辨识，不等于完整复现运动结果；不能构造“推翻悬空足够”的动机 |
| QOED | [RSS 2026 正式记录](https://www.roboticsproceedings.org/rss22/p137.html)、[作者代码](https://github.com/youwyu/QOED) | 已研究可辨识方向和 nuisance 抑制，主动辨识延伸不能忽略；Go1 online 示例用 MuJoCo 代真机 |
| SimDist | [RSS 2026 正式记录](https://roboticsproceedings.org/rss22/p017.html)、[作者代码](https://github.com/CLeARoboticsLab/simdist)含生成、训练、微调、MPPI 和 ROS2/LIO | 原始数据需生成；有 Go2 权重不等于 16 维 Go2-W 可直接使用；不以两卡/旧栈一票否决 |
| Risk-aware Bandit | [作者实验室](https://practice-lab-ucla.github.io/publications/)直接链接[官方仓](https://github.com/practice-lab-ucla/safe_locomotion)，版本 47c3bbc1840aeca6d2bdeb9383650b0b9ce9a8a8；核到 CVaRPPO/SAC、UCB、任务与训练 | 修正未定位官方仓的阶段说法；README 模板、未核到实机发布。原文 §IV 的 episodic stationary arms 限制仍成立 |
| Neural-IMC | [官方入口](https://github.com/thu-uav/NeuralIMC)链接[四足实现](https://github.com/UltronAI/NeuralIMC-Quadruped)；RA-L 10(7):6848–6855，2025 | 有四足训练参考，非仅无人机仓；原文四足主要仿真、实机载荷证据为无人机。需核对命令导数预测及状态来源 |
| LoComposition / FPO++ | 作者明确 CoRL 2026 accepted / Oral，定位 OpenReview sS9FjkKKsm / acslhrig33；决定页访问受限 | 保持“作者录用说明”证据等级，不写已经穿透决定页 |

### 12.3 GRAM 实际结构与可研究边界

固定官方版本 ea3f26ce898d7fdae4cc51497b22e8361a1c3f02。本轮直接读取固定版本原始文件，[gram_actor_critic.py L607–614](https://github.com/merlresearch/gram/blob/ea3f26ce898d7fdae4cc51497b22e8361a1c3f02/source/algs/gram/gram_actor_critic.py#L607)为各 latent 维方差求和、生成一个 α、整体缩放。不能把未对齐版本的旧行号作为精确引用。

作者最终稿 §VII 明确 Actor 使用关节状态、投影重力、机体角速度等本体感觉，输出 12 关节目标；机体真实线速度不是 Actor 必需输入。ID/near-OOD/far-OOD 有明确划分，Fig.4 还包含执行 10 秒后增加 9 kg；§VIII 包括地面转换实机。不能以“只测静态工况”作为新论文动机。

原作者 §IX 的局限是极端 OOD 表现仍依赖鲁棒训练覆盖，标准对抗不可能囊括全部动力学。**整体 α 是否在部分因素变化时过度丢弃可用信息，是我们的结构性假设，不是作者已承认的失败。** 单轮驱动变化会影响整机，物理因素没变也不证明估计可信；不能据局部故障就断言局部回退更好。

初步方法必须包含在可信因素条件下对未知因素的鲁棒训练，覆盖部分回退组合，控制网络仍共享全身动作。只分几个 head、分别乘 α，或对任意 latent 子块归零，不构成可信改进，也可能生成训练分布外的上下文组合。

### 12.4 新增近邻与被否决的创新表述

| 原设想或新近邻 | 事实 | 结论 |
|---|---|---|
| LoComposition + FlashSAC，处理 CaT 的 replay | [SoloParkour](https://proceedings.mlr.press/v270/chane-sane25a.html)已有 off-policy＋CaT；[SDH](https://arxiv.org/abs/2602.04599)已推导 AS-SAC/VT-MPO 与虚拟/吸收终止 | 直接组合和常规可变折扣 Bellman 不作为创新 |
| 因素解耦与保留上下文 | [DMCM，CoRL 2025](https://proceedings.mlr.press/v305/kim25e.html)已做；[原文 §6](https://arxiv.org/html/2509.01297)明确实时适应未完成 | 不能称首次多上下文；可比较运行中可信选择与条件鲁棒 |
| 可信历史与不确定性适应 | [CERTAIN，ICML 2025](https://proceedings.mlr.press/v267/zhou25ai.html)研究 context ambiguity、OOD 和 one-shot 数据采集 | 不能称首次抑制不可信经验；其 transition 加权不等于物理因素回退 |
| 只对部分系统鲁棒 | [Robust Situational RL，ICML 2023](https://proceedings.mlr.press/v202/zhang23bc.html)、[Robust Factored MDPs，AAAI 2026](https://www.cs.ox.ac.uk/people/david.parker/papers/aaai26rfmdp.pdf)已有结构化选择性鲁棒思想 | 不称全新鲁棒范式，不将离散/独立模型理论直接移用于耦合轮足 |
| 参数监督可自动解耦 | [因素辅助监督负结果，预印本](https://arxiv.org/abs/2603.21268)未得到可解码/功能可分离表示或独立鲁棒收益 | 要增加表示干预与功能对照，不能只看监督 loss |
| 轮足故障后改走 | [hexapod-drl](https://github.com/abdulkadrtr/hexapod-drl)有 limp/locked/weak、轮与腿组合故障和统一策略；非正式同行评审结果 | 轮足广义模式切换不是空白；仍不能推定四足 Go2-W 任意故障均可恢复 |
| 世界模型误差安全门控 | [When World Models Lie，预印本](https://arxiv.org/html/2609.34300v1)已有预测误差、共形不确定集、悲观过滤 | 简单门控不作为新贡献，不能借用其保证 |
| 接触辨识的置信度与数据拒绝 | [OFCI，RA-L 2025 对应全文](https://arxiv.org/html/2502.16843v1)已有无滑移信息不足、在线辨识与置信度处理 | 仅加轮地参数或拒绝无信息数据不新；需真正新的可辨识组合/干预 |

本轮推荐 GRAM 的理由是正式基础、可比较的原算法瓶颈和可控实机规模，并非以上查重证明没有人做过。最接近的方法思想已有先例；新增贡献只能围绕实时、因素可靠性与条件鲁棒控制的具体实现和证据论证。

### 12.5 MoE-CTS 局限能否导出创新（候选讲解阶段补充）

用户提出继续研究 MoE-CTS 的局限，不代表确认更换主线。区分作者未来工作、实验支持范围与我们的研究假设：作者提外感知和其他形态；跨策略池的可靠排序验证有限，是证据范围问题，不能据此断言算法必然筛错。

新增近邻 [Keeping Jerk in Check](https://arxiv.org/abs/2606.19633) 已研究 CTS-MoE、感知门控、任务 critic、连续地形组合和边界动作 jerk；本轮只据作者 arXiv 判断其内容，不将其写成正式 CoRL 主会发表。因此简单增加感知、MoE 平滑切换或地形边界指标不作为新贡献。

可继续保留的题目是假设性的“面向接触转换与扰动恢复的轮足策略部署筛选”：定位仿真与实机差异是否集中在有物理意义的过渡窗口，以及它是否造成策略选择错误。需要用同一策略池比较原 RoboGauge、简单最差组/CVaR、简单校准及 [SureSim](https://suresim-robot-eval.github.io/) 式配对估计；后者已研究少量真实数据纠正大规模仿真偏差，不能将校准本身称首创。

若简单事件分组已解决，只能定位为评估研究或工具改进；若要方法论文，需要发现跨留出策略和工况可重复的偏差，并提出超越简单分组/校准的筛选机制。此方向主要新增评价与部署选择，不直接提高原策略运动能力。仍需独立位姿测量和多个策略重复实机测试，不因使用现成权重就忽略工作量。
