# 2025｜Fault Joint Detection and Adaptive Fault-Tolerant Control of Legged Robots Under Joint Partial Failures（GRUFD-FTC）
- 作者与单位：Kaige Liu、Zhixiang Wang（共同一作）、Bolin Li、Lijun Zhu（通讯）、Han Ding；华中科技大学人工智能与自动化学院 / 智能制造装备与技术国家重点实验室；Liu 同时挂上海创新研究院（PDF p.1）。
- 出处与状态：IEEE Robotics and Automation Letters, Vol. 10, No. 10, October 2025（期刊页 10234–10241；PDF p.1 = 期刊页 10234）。2025-03-26 收稿，2025-08-04 录用，2025-08-13 在线（p.1）。正式发表的期刊版，不是预印本。
- 链接：https://doi.org/10.1109/LRA.2025.3598620 ；数据集：https://github.com/zhongrenjiexing/GRUFD-FTC.git（p.1 脚注）。
- 全文获取：已读全文（IEEE Xplore 期刊 PDF，共 8 页：p.1-2 引言，p.2-3 建模与框架，p.3-4 GRU 检测器，p.4-5 容错控制器，p.5-8 实验与结论，p.8 末为参考文献；页码对应关系：PDF p.n = 期刊页 10233+n）。
- 本卡读法：方法、公式、表 I-IV、图 3-5 的图注全部精读；公式与表格用页面图像核对过（p.4、5、6、7），文本提取里希腊字母丢失，引文避开这些位置。补充视频（作者提供）未看，作者称"所有案例的表现见补充视频"（p.5）。

## 1. 一句话做了什么（白话）
把"关节部分失效"当成"电机只出了指令力矩的一部分"：实际力矩 = 保留率 × 指令力矩，保留率在 [0,1] 内取连续值。先用一个 GRU 网络（门控循环单元，一种处理时间序列的小型神经网络）看机身和关节的本体感知数据，同时判断"哪几个关节坏了"并给一个粗略的保留率初值；再用一个基于关节位置/速度跟踪误差的自适应律把保留率逐步估准，并把估计值放进底层全身控制（WBC）的力矩约束里做补偿。上层 MPC（模型预测控制）+ 底层 WBC 的框架保持不变。仿真（Gazebo，A1 四足和一个人形）和 A1 实机都验证，但实机的"故障"是软件里把指令力矩乘一个系数模拟的，不是真的坏电机。

## 2. 故障模型
- 故障类型：**只有"部分力矩跟踪失效"**（actuator 只部分响应指令）。作者明确把它和锁死区分开："They also include partial torque tracking failures, where actuators only partially respond to control commands."（摘要，p.1）。模型是式 (2)：τ_real = η τ_cmd，η = diag{η_1…η_j}，η_j∈[0,1]（p.2）；"η = 1 corresponds to full torque output, and smaller values indicate degraded actuators"（§II-C，p.2）。
- 锁死、自由摆、传感器故障、轮子故障：**未测**。锁死只在相关工作里作为"别人做的"出现（p.1-2）；"sensor" 只出现 1 次，即假设关节传感器正常："we assume that the joint sensors still send the feedback of position and velocity precisely [17] in this situation."（p.2）。
- 估计的量：**逐关节的力矩保留率 η_j（连续，[0,1]）**；GRU 输出 12 维 η̂∈R^12（p.4，"GRUFD outputs the current joint torque retention rates"），FTC 对被判为故障的关节继续估计。
- 同时几个关节：作者说"单关节和双关节"（p.2 贡献 1："both single-joint and double-joint failures"）；数据集也只含单、双关节（p.2 贡献 3）。**最多 2 个**。训练数据里随机改变故障关节数和保留率（p.4："we randomly vary the joint torque retention rates and the number of faulty joints at regular intervals"）。
- 突发还是渐变、常数还是时变：**突发 + 常数（阶跃）**。摘要写 "abrupt partial failures"（p.1）；实验在 t=15 s 把指令力矩乘一个**预设的固定系数**（p.6，下文）。引言提到物理上部分失效来自过热或电磁饱和、"progressively degrades torque output"（p.2），但**实验没有做渐变或时变保留率**。
- 严重度范围：文中给出的仅四个案例（p.5）：Case 1 η_2=0.4（速度 0）；Case 2 η_11=0.45（vB,x=0.5 m/s）；Case 3 η_5=0.4、η_8=0.5（vB,x=0.2 m/s，ωB,z=0.1 rad/s）；Case 4 η_5=0.4、η_11=0.5（vB,x=0.5 m/s）。即保留率 0.4–0.5。训练数据覆盖的保留率范围文中**未写明**。检测阈值 0.7（p.5）。
- 关节编号（A1）：0–2 左前（髋、大腿、小腿），3–5 左后，6–8 右前，9–11 右后（p.5）。所以案例里坏的关节有小腿（2、5、8、11 都是小腿），**测试的全是小腿**（本卡据编号推出，非作者原话）。
- 注入时间：开局正常，t=15 s 注入（图 3-5 图注，p.6-7）；"The controller operated without awareness of the fault occurrence time."（p.6）。

## 3. 机器人与实验
- 平台：Unitree A1 四足（仿真和实机）；另有一个人形机器人，**仅仿真**（p.5："deploy the scheme on both quadruped and humanoid robots"；型号文中未写）。**不是轮足**，全文 "wheel" 0 次。
- 控制器：NMPC + WBC，专家策略来自开源 `legged_control`（基于 OCS2；p.3："The expert policy for the normal operation of legged robots is derived from legged_control [19]. This open-source software package is based on NMPC and WBC."）。**不涉及强化学习策略**：RL 只出现在相关工作里（p.1-2）；GRU 只做检测和初值，不输出动作。
- 仿真器：Gazebo（p.3，"In Gazebo simulation, torque commands are directly sent to the motors under normal conditions."）。
- 数据集：在 Gazebo 里用 legged_control 采正常和故障数据；故障通过"把力矩指令乘保留率"仿真（p.3："Partial joint failure is simulated by scaling the torque commands with the torque retention rate, as in (2)."）；记录机身角度/角速度、η、关节位置/速度及期望值、速度指令（p.4）。GRU 超参（表 I，p.5）：输入 57、隐藏 256、输出 12、100 轮、批 32、学习率 1e-4。用 MSE 损失（p.4）。**只用仿真数据，实机不微调**（p.4）。
- 运行频率（算法 1，p.3）：GRUFD 50 Hz、FTC 100 Hz、力矩指令 500 Hz。选 GRU 而不是 Transformer 的原因：Transformer 推理低于 1 Hz（p.3）。
- 仿真对比（p.5）：三种策略 GRU-only、FTC-only、GRUFD-FTC；FTC 参数 μ=0.2、Γ_k=0.05（p.5）。
  - 保留率估计误差（表 II，p.5；稳态误差 η_ess / 均方误差 η_MSE，四足四个案例）：单故障 GRUFD-FTC 0.0420 / 0.0030，GRU-only 0.3007 / 0.0951，FTC-only 0.0579 / 0.0056；双故障 GRUFD-FTC 0.0321 / 0.0013，GRU-only 0.3172 / 0.1072，FTC-only 0.1298 / 0.0219。
  - 系统级（表 III，p.6，**故障后前 5 s**）：四足 MAE ω 0.1431 / 0.2359 / 0.3189（依次 GRUFD-FTC / GRU / FTC），最大姿态偏差 0.1063 / 0.1854 / 0.2704 rad，最大高度误差 0.0178 / 0.0243 / 0.0383 m；人形最大姿态偏差 0.0826 / 0.0915 / 1.0439 rad。人形有一项（MAE v̇）FTC-only 0.0347 略低于 GRUFD-FTC 0.0348（表 III，p.6），与正文"consistently outperforms"（p.6）略有出入。MAE 的具体定义（相对指令还是真值）文中未写。
- 实机（§V-B，p.6-8）：
  - 物理上如何模拟故障：**软件里改指令，不是改硬件**："we introduced simulated faults by scaling the desired motor torque by a predefined torque retention rate after a specific time t = 15s, thereby emulating partial joint failures."（p.6）。
  - 次数："A total of 48 real-world experiments were conducted, covering 4 control strategies (including a "No Failure" condition), 4 types of faults, and 3 locomotion speeds."（p.6）。4×4×3=48，推测每格 1 次，文中**未写重复次数、种子数**；表 IV 的数字是否为平均、是否多次，**未说明**。
  - 机器人老化："The robot used in the experiments has been in operation for several years."，持续向右偏（vB,y<0），作者称这使任务更难（p.6）。
  - 表 IV（p.6，实机，GRUFD-FTC / GRU-only / FTC-only）：MAE ω 0.2263 / 0.2875 / 0.2799；MAE v 0.1984 / 0.3758 / 0.3804；最大高度误差 0.0187 / 0.0265 / 0.0265；最大姿态偏差 0.1536 / 0.1784 / 0.1809。正文称"consumes the least power"（p.8），但**表 IV 的页面图像里没有功率这一行**（核对 p.6），无法核实。
  - 保留率估计图（图 5，p.7）：FTC 估计值"remains close to the predefined torque retention rates"（图 5 图注，p.7），**没有给实机的数字误差**；目测案例 4 里 η̂5、η̂11 与真值有一点稳态偏差（读图，非作者数字）。
- 检测精度/延迟的数字：**没有检测准确率、召回率、误报率这类数字**（"accuracy" 全文 1 次，在讲 FTC 估准，p.4）。延迟只有描述：实机 GRU-only 在注入后约 1 s 内找到正确故障关节且无误报（图 4 图注，p.7："within approximately 1 second after fault injection--without false positives"）；人形仿真"a sharp downward spike at the moment of fault t ≈ 15.5"（图 3 图注，p.6，即约 0.5 s）。**FTC 收敛时间：没有数字**，只有曲线（图 3d、图 5b）。
- 统计：没有种子数、置信区间、显著性检验。

## 4. 故障如何被检测/表示
- 有估计器，且**整套方法就是估计器**。两级：
  1. GRUFD（学习型）：输入关节状态、用户指令、躯干状态（图 2 图注，p.3：" using as input the joint states, user commands, and torso state"），输出 12 维 η̂，经低通滤波，低于阈值（0.7）的关节判为故障（算法 1，p.3；p.5）。训练标签是仿真里的真 η（监督）。
  2. FTC（自适应律）：只对被 GRUFD 判为故障的关节运行。初值取 GRU 的输出 η̂_{j,0}（式 3d），然后按式 (3c) 更新：η̂̇ = Γ ξ(q̃, q̃̇)，Γ 正定对角，ξ = q̃ + μ q̃̇（q̃ 为关节位置误差，q̃̇ 为速度误差，p.4）。作者的解释："Physically, this equation implies that the torque retention rate is adjusted based on joint position and velocity errors. As these errors persist, the estimated torque retention rate gradually decreases until it converges to the actual torque retention rate."（p.4）。
- **估计量到底是什么、怎么精化（问题 1 的回答）**：
  - 量：逐关节力矩保留率 η_j∈[0,1]，连续；不是二值。GRU 给"初值"，FTC 给"精化值"（摘要 p.1："output initial joint torque retention rates … a fault-tolerant controller based on joint states is proposed to accurately estimate the joint torque retention rates."）。
  - 模型假设：实际力矩 = 保留率 × 指令力矩（式 2，p.2）；关节位置/速度反馈准确（p.2）。
  - 精化方式：积分型自适应律，由跟踪误差驱动（式 3c，p.4）；只对被 GRU 标记的关节运行，"leaving the other normal joints unchanged"（p.4）。文中**没有收敛性或稳定性证明**（"Lyapunov"、"proof"、"theorem" 全文 0 次；"converge" 1 次，即上面那句描述）。
  - 为什么要两级（p.4）："under the MPC-WBC framework, both position and velocity errors are inevitable, even for normal joints."，所以 FTC 单独估计会让正常关节的估计值也抖动；作者的说法是两级"improves the accuracy of torque retention rate recognition"（p.4）。
  - 是否在线更新：是，连续在线；每个关节一个；同时 1–2 个关节；常数故障，突发。
- 估计值进入控制器的位置（问题 2）：
  - 上层 MPC：状态 x_mpc = [p_B, θ_B, v_B, ω_B, q_j]，控制量 u_mpc = (q̇_j, λ_i)；作者强调"the commanded torque τ_cmd is not included in the equations above"（p.5，据文本提取，τ 符号丢失），即**η̂ 不直接出现在 MPC 的约束里**，力矩由 WBC 算。
  - 底层 WBC：把 η̂ 放进动力学等式：式 (6)：M_a q̈ + n_a = η̂ τ_cmd + J_a^T λ（p.4 图像），决策变量含 τ_cmd（p.5）。作者："Importantly, the estimated torque retention rate … directly scales the commanded torques, thereby modifying the torque-related coefficients in the full-body dynamics equations"（§IV-C，p.5）；算法 1 第 12 行"Update dynamic model M(η̂) with fault parameters"（p.3）。
  - 所以补偿 = 在 WBC 的二次规划里让 η̂τ_cmd 满足所需力矩，等价于 τ_cmd 放大约 1/η̂（本卡推论；文中没写"除以 η̂"）。**没有"重新分配给别的关节/执行器"**：全文 allocation、redundan* 为 0。
- 有无错误/延迟/噪声估计的注入实验（T17，问题 4）：**没有**（没有误诊注入、没有对阈值 0.7 的敏感性、没有延迟扫描、没有 η̂ 误差与闭环性能的扫描）。但有三处**设计层面的间接证据**，必须分开说：
  1. 估计不准会让闭环变差，在**对照策略**里观察到：FTC-only 会估出多个正常关节也有故障、在注入前就开始补偿（图 3a，p.6："the controller begins compensating non-faulty joint 2 and 8 even before the fault occurs"）；实机"FTC tends to estimate multiple joints as faulty, even though only a subset are truly affected"（图 4 图注，p.7，作者称 overcompensation）。
  2. GRU-only 的 η̂ 抖动导致补偿不一致、系统振荡："This instability in estimation leads to inconsistent compensation, as the detected torque retention rates decrease after compensation is applied, triggering an oscillatory behavior in the system."（图 4 图注，p.7）。
  3. 漏检案例（p.8）：在没有注入故障、只有 IMU 漂移的原地踏步里，"the GRU-based detector failed to identify any faulty joints because the degradation was too subtle to fall below the detection threshold."（p.8）。这是一次**未设计的漏检**，只有一个数字：7 s 内无 FTC 漂移 0.28 m，FTC-only 0.20 m（约 28%）；GRUFD-FTC 的数据没给（作者只说"less effective"）。
  - 另有图 5 图注（p.7）说实机老化（电机老化、IMU 漂移）影响了 GRUFD 的检测，原始输出噪声很大，靠低通滤波 + 阈值挡住。
- 算法 1 里没有"解除故障标记/回退"的逻辑：一个关节一旦被标记，F.Init 之后只有更新，没写如何取消（本卡读算法 1 的判断，p.3）。

## 5. 作者声称的贡献与主要结果（原文引用）
- 贡献（p.2）："Real-time localization of multiple faulty joints."；"Adaptive torque retention rate estimation under partial joint failure."；"Open-source dataset of Unitree A1 robot under joint partial failures."；"Experimental validation on a real robot."
- 区别于 FT-Net 的定位（p.2）："Unlike [12], which focuses on enabling basic locomotion under reduced torque, our method aims to actively compensate for the torque loss due to partial motor failures, while fully utilizing the available torque capacity."
- 与"学习型容错"的区别（p.3）："this approach requires retraining the whole-body motion strategy under joint failure conditions. Thus cannot simply applied to the MPC-WBC frameworks."（原文如此，语法有误）——即作者的动机是**不重训策略，只在现有 MPC-WBC 上加检测器 + 估计器**。
- 主要结果：表 II/III/IV（见第 3 节）；"The proposed GRUFD-FTC achieves the lowest average steady-state error and mean squared error in both single-joint and double-joint fault scenarios."（p.5）。
- 方法分类（作者自己的章节）：§II 背景与框架（A 机器人定义、B 系统建模、C 关节部分失效、D 框架概览）；§III GRU 检测器（数据收集、训练、部署）；§IV 容错控制器（A 控制器设计、B 高层控制、C 底层控制）；§V 结果（A 数值仿真、B 实机）；§VI 结论。相关工作按"轨迹规划类 vs 学习类"分（p.1-2），没有单独的相关工作章节。

## 6. 作者承认的局限与未来方向（原文引用）
- 作者自己说的：
  - 唯一明确的局限（结论，p.8）："We further observe that when IMU drift causes the A1 robot to gradually deviate during in-place stepping, the FTC-only strategy can mitigate part of the drift, while our proposed method, due to the use of threshold-based detection, is less effective in this scenario--highlighting a current limitation of our approach."
  - 真实保留率难以得知（p.6）："in real-world conditions the true torque retention rate may never be precisely known, ensuring stable robot operation under partial joint failures is of greater practical significance."
  - 机器人老化影响检测（图 5 图注，p.7）。
  - 数据只来自仿真："Although we rely solely on simulation data without incorporating physical measurements"（p.4）。
- 未来方向：**未见**专门段落。检查位置：结论（p.8）只有总结与上述局限；"future" 全文 1 次，只出现在基金名称 "Future Technology" 里（p.1），没有未来工作；"limitation" 1 次（就是上面那句）。
- 我们的判断（非作者原话）：
  - 没做、也没提的：学习型（RL）策略；训练里没见过的故障类型；渐变/时变保留率；锁死/自由摆/传感器/通信类故障；故障 + 外力扰动/地形同时存在；轮足；三个及以上关节同时失效；GRU 的泛化（不同步态、地形、负载）；阈值和滤波的敏感性。
  - 实机故障是软件模拟，因此"实机验证"只验证了"检测+补偿在存在真实机器老化和模型误差时仍工作"，没有验证真实电机退化。
  - 表 IV 缺功率行、表 III 的一项与"consistently"冲突、重复次数不明，是读者需要留意的地方。

## 6b. 专项检索（R_liu.txt，含参考文献；p. = PDF 页）
| 关键词组 | 命中数 | 文本里怎么说 |
|---|---|---|
| redundan* / over-actuat* | 0 | 未提及 |
| control allocation / allocation / effectiveness matrix | 0（"effectiveness" 5 次，都是"方法有效"的泛指） | 未提及分配层；补偿靠 WBC 里 η̂ 缩放力矩（p.5），没有把负载转给其他执行器 |
| actuator fault / failure / lock / stuck / passive | fault 130，failure 45，lock 7，stuck 1，passive 1，"actuator fault" 0 | 失效模型见第 2 节；lock、stuck、passive 全部出现在相关工作或参考文献里（p.1-2、p.8），不是本文故障 |
| wheel* / wheeled-legged / rover | 0 | 未提及 |
| legged / quadruped / hexapod / humanoid / locomotion / walking | legged 24，quadruped 22，hexapod 2（参考文献），humanoid 6，locomotion 14，walking 0 | 四足 A1 + 仿真人形 |
| diagnosab* / isolab* / detectab* / identifiab* / observab* | 0 | 未提及，没有可诊断性分析 |
| false alarm / false positive / misdiagnos* / missed detection / delay | false alarm 0，false positive 1，misdiagnos 0，missed 0，delay 0 | 唯一的 "false positive"：图 4 图注，GRU-only "without false positives"（p.7）；没有误诊代价研究 |
| latency / threshold | latency 1，threshold 7 | latency：Transformer 太慢（p.3）；threshold 0.7（p.5、7），没有敏感性分析 |
| learning-based / reinforcement | learning-based 4，reinforcement 1（参考文献"Meta reinforcement learning"），独立词 "RL" 4 次（p.2 相关工作） | 学习型方法只在相关工作里；本文的学习成分只有 GRU 检测器 |
| adaptive | 11 | "adaptive fault tolerant controller / adaptive optimal control scheme"（p.2、4），指自适应律；其余在参考文献 |
| uncertain* | 0 | 未提及 |
| robust* | 8 | 多为"robustness"泛指，如"This filtering step significantly enhances the fault detector's robustness"（p.4）；没有鲁棒性分析 |
| stability / proof | stability 约 9（泛指）；Lyapunov、proof、theorem 0 | 无稳定性/收敛证明 |
| disturbance / noise | disturbance 2（p.1 引言泛指；p.8 参考文献），noise 0 | 没有外部扰动实验 |

## 7. 与"轮足机器人上利用轮-腿冗余的执行器故障容错"的重叠
| 项目 | 论文事实（页码） | 判断（主编者可改） |
|---|---|---|
| 平台是否轮足 | 否：A1 四足实机；人形仅仿真（p.5-6）；"wheel" 0 次 | 与轮足无直接重叠 |
| 是否利用异类执行器冗余 | 否；补偿 = WBC 里 η̂ 缩放故障关节力矩（p.5）；无分配、无冗余（redundan* 0） | 属于"修正模型 + 增大指令"，不是"换一个执行器来补" |
| 故障类型重叠 | 部分力矩跟踪失效，保留率 0.4–0.5，单/双关节，突发常数（p.2、5、6）；无锁死、无传感器 | 与"力矩上限/增益下降"同类，但只有阶跃；对轮足的"轮电机退化"可类比 |
| 检测/表示方式 | 逐关节连续 η∈[0,1]：GRU 初值 + 自适应律精化；阈值 0.7 触发（p.3-4）；连续估计但"是否故障"是二值闸门 | 连续表示 + 二值触发混合；无不确定度输出（无方差）；真实比例难知 |
| 降级或命令改写 | 不改指令；只改力矩分配的系数（p.5）；无降级 | 与 T6 不同；故障过重时无退路 |
| 评测指标 | η_ess、η_MSE（表 II）；速度/姿态/高度 MAE（表 III、IV）；故障后前 5 s（p.6）；实机 48 次，次数细节不明；无种子、无存活率 | 指标与我们的轮足评测不同；没有"存活/摔倒"口径 |
| 开源代码与权重 | 只给数据集 URL（p.1）；基底控制器 legged_control 开源（p.3 引用 [19]）；本文代码与 GRU 权重**未见声明** | 复现需要自己重做检测器与 FTC |
| 对"GRAM 式学习型运动策略 + 潜变量适应模块"的关系：有没有"信不信估计值"的概念 | 没有：估计值直接进入 WBC 约束，无置信度、无方差；唯一的"信任"机制是低通滤波 + 阈值 0.7（p.3、5）；算法 1 初始化 η̂=1，漏检时按健康运行（p.3）；无回退策略；无"估计与观测不一致"的判据 | 作为"模型基显式估计 + 补偿"的对照：好处是可解释、不需重训策略；风险是估错会被"当真"，作者只在对照策略里看到了后果（p.6-7）而未作为实验 |
| 相对 GRAM 式隐式适应 | 本文是显式估计 η̂ 再改动力学模型（p.3-5），GRAM 式是隐式潜变量（不显式估 η） | 两者可作为"显式估计 vs 隐式适应"的两端；本文没有评估估计错误对闭环的影响，GRAM 式潜变量对错误的容忍度也需要另测 |
| 是否有回退/保守模式 | 未见 | 若要做可信度，需要补回退 |

## 8. 对迁移核查表 `_neighbor_transfer_check.CN.md` 相关格子的回答
- **T1 主动容错：显式 FDI + 重构/切换**：原表未列本文。全文：有显式 FDI（GRUFD 逐关节估计 + 阈值），重构 = 把 η̂ 放入 WBC 动力学（p.3-5）；不是切换策略；不是 RL 策略。属于模型基 FDI + 自适应重构，是 T1 在足式里的一个**模型基实例**。
- **T3 控制分配分层**：原表未列。全文：没有"分配层"，WBC 里 η̂ 缩放力矩（p.5）；allocation 0 次。不算 T3。
- **T4 执行器效率的显式在线估计**：原表（来源是 Pillai 2026 综述转述，原文未读）写"把部分失效表示为连续的力矩保留率并在线估计、自适应补偿（GRU 检测 + 自适应控制，A1 四足；不是 RL 策略）"。**全文核实：属实**，且补充：保留率是逐关节连续 η_j∈[0,1]（p.2）；两级（GRU 初值 + 积分型自适应律，p.3-4）；只对被判为故障的关节估计（p.4）；单/双关节；阶跃常数；故障 = 软件模拟（p.6）；估计误差数字见表 II（p.5）；实机只有曲线（p.7）。T4 的"已发表的只有二值版本"只对学习型成立（原表 12-06 更正已写）；本文是已发表的模型基连续估计实例，**原表该格可改为"已核全文"**。
- **T6 降级与优先级**：全文：不改指令、无降级（p.5）。
- **T8 多模型/控制器库切换**：全文：无切换；单一 MPC-WBC + 一个 GRU 检测器（p.3）。
- **T10 可诊断性**：全文：无可诊断性分析；只有对"小腿保留率 0.4–0.5"检测成功的经验结果；漏检案例出现在轻微漂移上（p.8）。
- **T17 对 FDI 延迟或误诊鲁棒**：原表未列本文。全文：**没有**注入误诊/延迟/噪声的实验（p.5-8）。间接证据只有三处：FTC-only 估多个关节导致过补偿（p.6-7）；GRU-only 估计抖动导致振荡（p.7）；原地踏步里漏检（p.8）。建议 T17 的本文单元记为"无（有对照策略层面的观察，p.7-8）"。
- **T18 容错评测指标**：本文指标是保留率估计误差 + 速度/姿态/高度 MAE + 故障后 5 s 窗口（p.5-6）；无存活率、无种子数、实机次数不详。
- 其它：L15 多故障：只到双关节（p.2）；L10a 自信地估错：未测。

## 9. 可信度标注
- 版本：IEEE Xplore 期刊 PDF（2025 年 10 月，期刊页 10234-10241），非预印本；PDF 页脚有下载水印（深圳技术大学）。
- 逐页精读：p.1-8 全部；公式 (3)-(7)、表 I-IV、图 3-5 用页面图像核对（p.4-7）；p.1-3、p.8 来自文本提取（希腊字母丢失）。
- 未能核实或存疑：
  1. 表 IV 在页面上没有"功率"行，但 p.8 正文称"consumes the least power"。
  2. 实机四个案例的保留率：图 4-5 图注只说"predefined torque retention rates"；正文给出的是仿真案例 1-4（p.5），实机是否与之相同（图形读数相符）文中没有明说。
  3. 实机每格重复次数、表 IV 是否为平均、MAE 的参照量，文中未写。
  4. 人形机器人型号、人形案例的保留率数值（图 3 读图约 0.4）、人形关节命名（正文把 joint 0 称 hip pitch "rotation around the x-axis"、joint 2 称 hip roll "y-axis"，与 p.5 的"Hip X/Y/Z"编号列表对不上，含义不清）文中不清楚。
  5. 训练数据中保留率的范围、数据量、训练/测试划分，文中未写。
  6. 补充视频未看。
- 数字取自正文和表 II-IV；"约 0.5 s"（人形）与"约 1 s"（实机）来自图注。
