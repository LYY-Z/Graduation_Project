# 单电机失效：实物上有哪些信号、多快、怎么安全地制造失效（事实汇总）

日期：2026-12-11　｜　性质：只收集事实，不做方向判断　｜　查法：网页检索 + 直接下载官方代码/IDL 文件核对

证据级别标签：**官方文档** / **官方代码** / **论文（发表或预印本）** / **社区帖子（可靠性低）**。"已亲自核对"＝我下载或打开了原文、看到了引用的那句话；"仅检索摘要"＝只看到搜索引擎给的摘要，没打开原文。

重要前提：宇树官方文档站 support.unitree.com 对自动抓取返回"请求已被站点的安全策略拦截"（腾讯云 EdgeOne 567），**Go2/Go2-W 官方开发文档一页都没读到**。下面凡是"官方"的内容都来自宇树 GitHub 上的代码和消息定义，不是文档站。

---

## A. 底层接口（字段、单位、含义）

### A1. 每个电机的状态消息 MotorState（Go2 与 Go2-W 共用 `unitree_go` 消息包）

来源：unitree_ros2 的消息定义（官方代码，已亲自核对）https://raw.githubusercontent.com/unitreerobotics/unitree_ros2/master/cyclonedds_ws/src/unitree/unitree_go/msg/MotorState.msg
原文全部字段：`uint8 mode / float32 q / float32 dq / float32 ddq / float32 tau_est / float32 q_raw / float32 dq_raw / float32 ddq_raw / int8 temperature / uint32 lost / uint32[2] reserve`

Go2 的消息文件**没有注释**。字段含义只能借用 Go1 老 SDK（unitree_legged_sdk，字段同名同结构）的注释（官方代码，Go1，已亲自核对）https://raw.githubusercontent.com/unitreerobotics/unitree_legged_sdk/go1/include/unitree_legged_sdk/comm.h

| 字段 | 类型 | Go1 注释原文 / 说明 | Go2 是否有官方解释 |
|---|---|---|---|
| mode | uint8 | "motor working mode. Servo : 0x0A, Damping : 0x00，Overheat ： 0x08." | 没查到（Go2 示例里用 0x01，见 A3） |
| q | float | "current angle (unit: radian)" | 同名，无注释 |
| dq | float | "current velocity (unit: radian/second)" | 同上 |
| ddq | float | "current acc (unit: radian/second*second)" | 同上 |
| tau_est | float | "current estimated output torque (unit: N.m)" | **怎么估计（电流×力矩常数？是否扣摩擦？）没查到；精度/噪声没查到** |
| q_raw / dq_raw / ddq_raw | float | "reserve" | 同上 |
| temperature | int8 | "current temperature (temperature conduction is slow that leads to lag)" | 同名；Go1 注释明说温度有滞后 |
| lost | uint32 | Go1 结构里**没有这个字段** | **含义没查到**（是丢包计数还是别的，无任何官方说明） |
| reserve | uint32[2] | 无注释 | 没查到 |
| 错误码字段 | — | MotorState 里**没有**单独的错误码字段 | 没查到 |

参考（不是 Go2）：宇树单独出售的 GO-M8010-6 电机协议（第三方转载的手册，社区级别，已打开）反馈包里有 "Motor Error Indicator"：0 正常 / 1 过热 / 2 过流 / 3 过压 / 4 编码器故障；"Temperature protection is triggered at 90°C, and the motor must be power-cycled"。https://wiki.aifitlab.com/unitree-motor-docs/unitree-go-m8010-6-motor-user-manual 。**该手册没有说这就是 Go2 关节电机**，Go2 的 SDK 消息里也没看到对应的错误码字段（可能被打包进 mode 或 reserve，没查到）。

### A2. 整机状态 LowState

来源：unitree_ros2 LowState.msg（官方代码，已核对）https://raw.githubusercontent.com/unitreerobotics/unitree_ros2/master/cyclonedds_ws/src/unitree/unitree_go/msg/LowState.msg
字段：head、level_flag、frame_reserve、sn、version、bandwidth、imu_state、**motor_state[20]**、bms_state、foot_force[4]、foot_force_est[4]、tick、wireless_remote[40]、bit_flag、adc_reel、temperature_ntc1/2、power_v、power_a、fan_frequency[4]、reserve、crc。

- 电机槽位：**20 个**。Go1 注释："tick: reference real-time from motion controller (unit: ms)"（Go1 官方代码）。
- `bit_flag`：Go2 无注释，含义没查到。
- 整机级错误：`SportModeState_` 里有 `error_code`（uint32），`Error_` 消息有 `source`、`state` 两个字段（官方代码 unitree_sdk2 `include/unitree/idl/go2/`，已核对文件里有这些 setter）。**这些码的取值含义没查到**；而且 SportModeState 来自运动服务，低层控制时该服务要先关掉（见下），所以低层控制时是否还有它不确定。

### A3. 命令 MotorCmd 与 mode 的取值

MotorCmd.msg（官方代码，已核对）：`uint8 mode / float32 q / float32 dq / float32 tau / float32 kp / float32 kd / uint32[3] reserve`
https://raw.githubusercontent.com/unitreerobotics/unitree_ros2/master/cyclonedds_ws/src/unitree/unitree_go/msg/MotorCmd.msg

| mode 值 | 依据 | 含义 |
|---|---|---|
| 0x01 | Go2-W 官方示例 `go2w_stand_example.cpp` 注释："motor switch to servo (PMSM) mode" | 伺服（正常力控/位控） |
| 0x0A | Go1 comm.h | Go1 的 Servo |
| 0x00 | Go1 comm.h："Damping : 0x00" | Go1 上是阻尼 |
| 0 | GO-M8010-6 手册（社区转载）表 1 写 "0: Locked (Default)"，第 7 节写 "0: Stop" | 手册自身前后不一致 |

**Go2/Go2-W 上 mode=0 到底是自由转、刹车还是阻尼：没查到任何官方说明。**

控制律：GO-M8010-6 手册给出 "τ = τff + kp × (pdes − p) + kd × (ωdes − ω)"（社区转载）；Go1 注释 kp 单位 "N.m/rad"、kd 单位 "N.m/(rad/s)"。论坛帖说 Go2 底层驱动闭源、该公式无法完全证实（社区帖子，仅检索摘要）https://forum.mybotshop.de/t/unitree-go2-low-level-control/950

"不控制"常数：示例里 `PosStopF = 2.146E+9`、`VelStopF = 16000.0`，初始化时所有 20 个槽位 `mode=0x01, q=PosStopF, kp=0, dq=VelStopF, kd=0, tau=0`（官方代码）。

### A4. Go2-W 的电机编号（官方代码，已核对）

unitree_sdk2_python `example/go2w/low_level/unitree_legged_const.py`：
https://raw.githubusercontent.com/unitreerobotics/unitree_sdk2_python/master/example/go2w/low_level/unitree_legged_const.py

| 槽位 | 0–2 | 3–5 | 6–8 | 9–11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|
| 电机 | FR 髋/大腿/小腿 | FL | RR | RL | FR_w 前右轮 | FL_w 前左轮 | RR_w 后右轮 | RL_w 后左轮 |

轮子控制方式（官方示例 go2w_stand_example.cpp）：`kp=0, dq=±3 或 0, kd=Kd(=5.0), tau=0`——即用 kd 做速度跟踪。16–19 号槽位 Go2-W 未使用（示例只写 0–15）。

### A5. 发布/控制频率

- 官方示例写命令线程周期 2000 µs（`CreateRecurrentThreadEx(..., 2000, ...)`）＝ 500 Hz（官方代码）。
- **rt/lowstate 的官方发布频率：没查到**（文档站读不到）。一篇中文实测帖称 Go2 Air 上 "≈496 Hz · LowState 平均接收频率"，且说明是改过的 DDS 设置（社区帖子，仅检索摘要）https://damodev.csdn.net/6b0c76f240858c2d881ec6cd.html
- 低层控制前要关运动服务：示例中用 `MotionSwitcherClient::ReleaseMode()`；Go2-W 的服务名为 "wheeled_sport(go2W)"（官方代码）。有用户报告 "ReleaseMode() causes all joint torques to drop momentarily"（社区帖子，仅检索摘要）。

---

## B. 各种"失效"情况下会发生什么

| 情况 | 查到的内容 | 证据 |
|---|---|---|
| (1) kp=kd=0、tau=0 | 按控制律输出≈0 力矩，但驱动器内部是否还做摩擦补偿等**没查到 Go2 说明**。GO-M8010-6 手册的"零力矩模式"："the motor is not stopped; rather, it actively generates torque to counteract its own friction torque"，并说转动阻力明显小于断电时。若 Go2 也如此，则"kp=kd=tau=0"比断电更"软"。 | 社区转载手册（非 Go2 确认） |
| (2) mode=0 | Go1：阻尼；GO-M8010-6 手册：Locked / Stop（自相矛盾）。**Go2/Go2-W：没查到** | 见 A3 |
| (3) 掉电/断通信 | ReLimb（预印本，已打开 HTML 核对）："When a part is lost or loses power, its motor's packets stop"；"A silent motor holds its last reading, and its online flag goes offline only after a delay"；"the motor's online flag goes offline only 0.2 s later"；"The bus often keeps the last packet from a missing part"。实验："The calf, steering, and wheel motors went silent and their flags went offline 0.2 s later"。**注意：论文没写机器人型号，正文没有 "Go2-W"**；它说每条腿 4 个电机 "chained from thigh to wheel on one power-and-CAN cable"，并提到 "steering" 电机——与 Go2-W 每腿 3 关节+1 轮的描述不完全对得上，能否直接套用到 Go2-W 未知。"online flag" 对应 Go2 消息里哪个字段（lost？reserve？），论文没说。GO-M8010-6 手册："If no command is sent to the motor, the motor will not return any status."（社区转载） | 论文（预印本）https://arxiv.org/html/2612.08960 |
| (3b) 电机"软掉"但编码器仍在报 | ReLimb："A motor can also go *limp*, producing no torque while its encoder still reports"；"A limp joint, whose encoder keeps reporting and whose flag stays online, gives no fault signal at all." | 同上 |
| (4) 过热 | Go1 注释 mode 0x08＝Overheat。GO-M8010-6：90 °C 保护，需重新上电。A1 论文："triggers overheat protection and stops"，7 分钟内前左膝过热（论文，已打开）https://arxiv.org/html/2603.01631v1 。DreamFLEX 在 Go1 实测中："the FR motors of the robot were heated up and became disabled"（论文）。Go1 用户：热关机后 "couldn't stand up anymore"，需断电冷却 15–30 分钟（社区帖子）https://forum.mybotshop.de/t/unitree-go1-thermal-shutdown/683 。**Go2 的过热阈值、过热后电机是自由/阻尼/锁死、以及 mode 字段会不会变：没查到** | 混合 |

---

## C. 断电/零力矩时的被动机械特性

| 项 | 数值 | 来源 |
|---|---|---|
| Go2 关节电机减速比 | 拆解测得行星级 1+47/9 ≈ **6.22:1**；Kt_q ≈ 0.26 N·m/A（电机侧） | 社区（工程公司拆解博客，已打开）https://www.simplexitypd.com/blog/unitree-go2-motor-teardown/ |
| GO-M8010-6 减速比 | 6.33 | 社区转载手册 |
| Go2 力矩/速度上限（仿真配置） | 髋、大腿 23.7 N·m / 30.1 rad/s；小腿 45.43 N·m / 15.70 rad/s；Isaac Lab 用 DCMotorCfg，stiffness 25、damping 0.5、**friction=0.0** | 官方代码（Isaac Lab）https://raw.githubusercontent.com/isaac-sim/IsaacLab/main/source/isaaclab_assets/isaaclab_assets/robots/unitree.py 。（我的算术：小腿力矩约为髋的 1.92 倍、速度约为 0.52 倍，提示小腿多一级约 1.9 的传动——这是推算，不是来源原话） |
| 官网 | "About 45N.m"，脚注说是最大关节电机的力矩 | 官方网页 https://www.unitree.com/go2 （仅检索摘要） |
| unitree_rl_lab 的 Go2 执行器 | `UnitreeActuatorCfg_Go2HV`：X1=13.5, X2=30, Y1=20.2, Y2=23.4；摩擦 Fs、Fd 默认 0 | 官方代码（仅 WebFetch 摘要）https://raw.githubusercontent.com/unitreerobotics/unitree_rl_lab/main/source/unitree_rl_lab/unitree_rl_lab/assets/robots/unitree_actuators.py |
| 反驱性、库仑/粘滞摩擦数值、断电阻尼 | **Go2 没查到任何数值**。有一篇框架论文在 Go2 上做了含库仑+粘滞摩擦的辨识，但只在 ResearchGate 摘要里，系数没看到。B1（不是 Go2）的辨识论文说用官方 URDF "failed to explain the measured torques"，膝关节差最大 | 论文（仅检索摘要） |
| Go2-W 轮电机 | 减速比、力矩、摩擦：**全部没查到** | — |
| 参考：ANYmal 执行器网络 | 学到的模型平均误差 0.740 N·m，理想模型 3.55 N·m，力矩传感器分辨率 0.2 N·m | 论文 Hwangbo 2019 https://arxiv.org/abs/1901.08652 （仅检索摘要） |
| 参考：Go1 执行器网络 | Isaac Lab 的 Go1 用 ActuatorNetMLP，"taken from: https://github.com/Improbable-AI/walk-these-ways" | 官方代码 |

---

## D. 已发表的"从机载信号检测执行器失效"方法

| 工作 | 平台 | 信号 | 规则/模型 | 延迟 / 误报 | 证据 |
|---|---|---|---|---|---|
| ReLimb (2612.08960) | 未写型号的轮腿机器人 | 电机总线每电机 online flag（只用这个当故障输入） | 无单独检测器，flag 直接进策略 | flag 在掉包后 **0.2 s** 才变 offline；"limp" 电机 flag 一直 online → 无信号；训练中也随机丢 flag，"a dropped flag alone does not mean a part is missing" | 论文，已核对原句 https://arxiv.org/html/2612.08960 |
| De Luca & Mattone, ICRA 2003 | 2R 机械臂 | 关节力矩指令 + q、dq | 广义动量观测器残差，做执行器故障检测与隔离（FDI），不需加速度、不需求逆惯量 | 摘要无数值 | 论文（仅检索元数据）DOI 10.1109/ROBOT.2003.1241665；讲义 https://www.diag.uniroma1.it/~deluca/rob2_en/18_ActuationFaults.pdf |
| Haddadin, De Luca, Albu-Schäffer, T-RO 2017 综述 | 机械臂 | 本体感知 | 碰撞检测/隔离/辨识（动量观测器为主），检测＝二值判断 | — | 论文 https://iris.uniroma1.it/bitstream/11573/1071580/5/Haddadin_Postprint_Robot-Collisions_2017.pdf （仅检索摘要） |
| Grimminger et al.（Solo 开源平台）arXiv 1910.00093 | Solo 单腿台架 | **由电机电流估计的关节力矩** | 阈值判接触 | "the threshold that ensures no false positives results in delays of 31 ms"；"Setting a lower threshold would lead to recurring false positive errors when changing leg length or impedance"；对比专用接触传感器最大延迟 3 ms | 论文，已下载 PDF 核对原句 https://arxiv.org/abs/1910.00093 |
| DreamFLEX (2502.05817) | Go1 | 5 步观测历史（角速度、重力、指令、q、dq、上一动作）——**不用力矩** | 网络输出关节故障向量（BCE 损失） | 无定量延迟/准确率，实测只说 "quickly detected" | 论文，已打开 https://arxiv.org/html/2502.05817 |
| AcL (2503.21401) | **Go2** | 10 步本体观测（不含力矩） | 编码器输出四位二进制故障标签 | 无实机延迟数据；实机故障 "manually set to zero" | 论文，已打开 https://arxiv.org/html/2503.21401 |
| Hou et al. ICRA 2024 (2402.08996) | SOLO8 | 关节状态经 GRU 编码 | MLP 故障判别器（健康/锁死/无力），50 Hz | 无延迟数据 | 论文，已打开 |
| Liu et al., RA-L 10(10) 2025 "Fault Joint Detection and Adaptive Fault-Tolerant Control of Legged Robots Under Joint Partial Failures" | — | — | — | **方法与数值没查到**（只找到书目） | https://researchr.org/publication/LiuWLZD25 |
| HERA（仿真四足） | 仿真 | 力矩差（effort discrepancy）持续告警 | 持续时间门限 | 平均延迟约 161/156 ms；2400 仿真机器人秒无误报（作者说不能推出实机零误报） | 论文（PMC，仅检索摘要） |
| 用 Go1/Go2 tau_est 做接触 | Go2 EDU | IMU + q、dq、**估计力矩** | 关节力矩算足端力选支撑 | 阈值未在摘要中 | 论文 2602.17393（仅检索摘要）；代码 github.com/ShineMinxing/Ros2Go2Estimator |

**没查到**：任何在 Go1/Go2/A1 实机上用 tau_est（或命令力矩 − tau_est 残差）做**电机失效检测**并报告延迟和误报率的工作。

---

## E. 仿真侧（Isaac Lab）：computed_torque / applied_torque 的含义

| 来源 | 原文 |
|---|---|
| Isaac Lab v2.1.0 `articulation_data.py`（官方代码，已核对） | computed_torque："Joint torques computed from the actuator model (before clipping)." applied_torque："Joint torques applied from the actuator model (after clipping). These torques are set into the simulation, after clipping the computed_torque" |
| Isaac Lab main `actuator_pd.py` 隐式执行器（官方代码） | "This model also computes approximate effort telemetry from the current state because the solver does not expose the applied joint effort on every backend." compute() 内注释 "store approximate torques for reward computation"，即 computed = kp·(q*−q)+kd·(dq*−dq)+τff，applied = 按上限裁剪后的 computed |
| 显式（IdealPD / DCMotor） | applied_effort 就是真正写入仿真的力矩（`control_action.joint_efforts = self.applied_effort`）；DCMotor 再按力矩-速度曲线裁剪 |
| 官方概念文档 https://isaac-sim.github.io/IsaacLab/main/source/concepts/actuators.html | "For implicit actuators, these are approximate efforts recorded for rewards and telemetry." "computed_effort is the model output before clipping." |
| Isaac Lab 3.0 起 | `ArticulationData.computed_torque` 标为 deprecated，改用 `articulation.actuators.computed_effort`（官方代码 base_articulation_data.py） |
| 取隐式驱动真实力矩 | GitHub issue #4136 维护者答复："there is still no API that returns the “pure ImplicitDrive PD torque” separate from other constraint terms"；可用 `enable_dof_force_sensors=True` + `get_measured_joint_forces()` 拿到**净**关节力/力矩（含其他约束项）。https://github.com/isaac-sim/IsaacLab/issues/4136 （官方仓库 issue，维护者回答） |

结论性事实：**用隐式执行器时 applied_torque 不是物理引擎真正施加的力矩，只是用同一 PD 公式按当前状态算的近似值**；用显式执行器（IdealPD/DCMotor，Go2 官方配置就是 DCMotor）时 applied_torque 就是写入仿真的力矩。若在仿真里把某关节"断掉"（力矩置 0），"指令力矩 − applied" 是否反映失效取决于在哪一步置 0——这一点是实现细节，文档没讲。

---

## F. 实物上制造单电机失效的做法（已发表实验）

| 工作 | 平台 | 做法 | 安全措施 |
|---|---|---|---|
| ReLimb | 轮腿机器人（未写型号） | 行驶中由操作者"pulled one leg's cable below its thigh motor"（8 次中途拔线）；站立时拆前轮或前小腿；砂轮切断后左腿两次 | 正文**没提安全绳** |
| AcL | Go2 | "motor output torque of the affected joints is manually set to zero"（具体怎么置零没写） | 没提 |
| Hou et al. | SOLO8 | 锁死 "we simulate with larger PD"；电气故障怎么做没写 | 没提 |
| DreamFLEX | Go1 | 故障参数固定施加、计算后的力矩发给电机（软件注入）；另有一次真实过热失能 | 没提 |
| Saving the Limping | A1 | 关节锁死；实机怎么锁摘要没写（PDF 超过 10 MB 未能读取） | 没查到 |
| 官方示例 | Go2/Go2-W | — | 启动时打印 "WARNING: Make sure the robot is hung up or lying on the ground."（官方代码）；某 ROS2 仓库要求低层控制前 "ensure that the dog is safely raised off the ground in the harness"（社区） |

---

## 每种候选信号：实物上是否存在、失效时预期怎么变、延迟、已知问题

| 候选信号 | 实物上是否存在（证据级别） | 失效时预期怎么变 | 延迟 | 已知问题 |
|---|---|---|---|---|
| 包停止 / 某电机读数冻结 | 有（ReLimb 论文；Go2 上未独立证实） | 掉电/断线：读数停在最后一个值 | 冻结本身立即发生，但要靠"数值不变"判断需若干周期 | 静止时正常读数也可能几乎不变 |
| online flag / `lost` 字段 | ReLimb 说总线有 online flag；Go2 消息有 `lost`，**含义没查到** | 掉电后变 offline | ReLimb：**0.2 s** | "limp" 电机（编码器还在报）flag 不变 → 无信号 |
| tau_est | 有（字段存在：官方代码） | 软件零力矩/驱动失效时应趋近 0，而命令力矩不为 0 | 理论上 1 个控制周期；实际要过阈值 | 怎么估的、精度、噪声**没查到**；掉电时会冻结在旧值（若 ReLimb 结论适用）；Solo 上电流估力矩为零误报需 31 ms |
| 命令力矩 − tau_est 残差 | 两个量都能拿到（官方代码） | 失效时残差 ≈ 命令力矩 | 同上 | 正常时残差受摩擦、饱和、驱动带宽影响，大小未知 |
| 动量观测器残差（需 q、dq、命令力矩、模型） | 输入都有 | 失效关节残差跳变 | 取决于观测器增益（无 Go2 数据） | 需要准确动力学模型；B1 上官方 URDF 解释不了实测力矩 |
| 电机 mode 字段 | 有 | Go1：过热 0x08；Go2 未知 | 未知 | Go2 取值含义没查到 |
| 温度 | 有 | 过热前上升 | 慢（Go1 注释："temperature conduction is slow that leads to lag"） | 只能提示过热，不能检测瞬间断电 |
| SportModeState.error_code / Error_ | 有字段（官方代码） | 未知 | 未知 | 码表没查到；低层模式下是否发布未知 |
| 学习式估计器（只用 q、dq、IMU 历史） | 可实现（DreamFLEX、AcL） | 输出故障概率/标签 | 论文均无实机延迟数据 | — |
| 仿真里的 applied_torque | 显式执行器：真；隐式：近似 | — | — | 隐式驱动没有 API 给纯 PD 力矩 |

---

## 网上确认不了、必须上机实测的事项（每条一句话的做法）

1. **lowstate 实际频率**：订阅 rt/lowstate 记录 60 s 的到达时间戳，算平均频率和间隔抖动。
2. **`lost` 字段含义**：正常运行时记录各电机 `lost` 的变化，再人为造成通信负载/断开某电机，看它是否计数增加、多快增加。
3. **断电/拔线时的信号**（吊起状态）：拔掉某条腿的线，记录该电机 q、dq、tau_est、temperature、lost、mode 是冻结、归零还是跳变，以及多少毫秒后哪个字段先变。
4. **tau_est 的来源和噪声**：电机空载静止、kp=kd=0、tau 从 0 阶梯增加到几 N·m，记录 tau_est 与命令 tau 的差、噪声标准差和响应延迟。
5. **kp=kd=tau=0 时的被动阻力**：吊起后用手或挂重物转动该关节，对比"kp=kd=tau=0"、"mode=0"和"断电"三种状态下的阻力（可用弹簧秤或测下落速度）。
6. **mode=0 的行为**：对单个关节发 mode=0，观察它是自由、阻尼还是锁死，并读回状态里的 mode 值。
7. **正常行走时"命令 − tau_est"残差的分布**：在每种步态/地面上记录残差，得到各关节的正常范围，用来定阈值和估计误报率。
8. **软件零力矩时的检测延迟**：行走（有安全绳）中把某关节 kp=kd=tau 置 0，记录从置零时刻到残差越过阈值的时间。
9. **过热保护行为**：查看温度上升到保护点时 mode、tau_est、error_code 的变化，以及电机是自由还是锁死（最好先问宇树技术支持阈值，避免损坏电机）。
10. **轮电机特性**：吊起后测轮电机在 kp=kd=0 时的自由转动衰减（转速随时间），估计摩擦；并确认 12–15 号槽位顺序 FR/FL/RR/RL 与实物对应。
11. **低层模式下 SportModeState/Error_ 是否还在发布**：ReleaseMode 后订阅这些话题看有无消息。
