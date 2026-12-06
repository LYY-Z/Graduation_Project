# 1985｜Robustness of continuous-time adaptive control algorithms in the presence of unmodeled dynamics
- 作者与单位：Charles E. Rohrs（Univ. of Notre Dame 电气工程系；Tellabs Research Lab）；Lena Valavani、Michael Athans、Gunter Stein（MIT，Laboratory for Information and Decision Systems；Stein 的单位见首页脚注，OCR 与图像一致）。单位来自 p.881 脚注。
- 出处与状态：正式发表，IEEE Trans. Automatic Control 30(9):881–889，1985-09（"Technical Notes and Correspondence"栏目）。DOI 10.1109/TAC.1985.1104070。PDF 首页脚注：收稿 1983-05-10，修回 1984-12-10。同一 PDF 还含：编辑 Ray DeCarlo 的"Note to the Reader"（p.881）和 Karl Johan Åström 的短评"A Commentary on the C. E. Rohrs et al. Paper"（p.889，收稿 1985-04-25）。PDF 第 9 页下半是另一篇文章（Altay，MRAS 稳定性），与本卡无关，未读。
- 领域 id：NC 自适应 / 切换控制理论（新增邻域）。
- 链接：https://doi.org/10.1109/TAC.1985.1104070
- 全文获取：已读全文（PDF 共 9 页 = 期刊 881–889，PDF 页 = 期刊页 − 880）。OCR 文本很差，所有引文均已对照页面图像逐字转录（OCR 与图像不一致处在第 8 节列出）。
- 本卡读法：精读 p.881–887（含全部仿真图 Fig.6–11 的曲线与图题）、p.888 结论、p.889 Åström 短评；参考文献表只用来核对被点名的文献。第 3 节的数学机理按作者的"启发式论证"复述，不重新推导；不含任何关于学生项目的结论，只在第 7 节做明确标注为"判断"的对照。

## 1. 一句话（白话）
这篇论文说：当时文献里那些"一边运行一边自己调参数"的自适应控制器（有稳定性证明），只要被控对象里存在一点没建模的高频动态，就会被一个**不大的正弦参考输入或正弦扰动**慢慢把参数"推"到很大，最后整个闭环失稳；一个参数固定的普通线性控制器却不会这样。作者的结论是：这些算法"在实际设计中不能放心使用"。

## 2. 问题设定
**被控对象与参考模型（用最简单的例子说明，p.882 方程 (1)(4)）**
- 被控对象 plant：y = (g_p B(s)/A(s)) u；参考模型：y_M = (g_M B_M(s)/A_M(s)) r。目标：让 y 跟上 y_M。
- 控制律 (5)：u = k(t)ᵀ w(t)，w 由参考输入 r、以及 u 和 y 经过滤波器得到的辅助信号组成。k(t) 是**随时间在线调整的参数向量**。
- 参数调整律 (7)：k̇ = Γ w(t) e(t)，Γ 为正定增益；e = y − y_M 是输出误差。白话：参数的变化 = 步长 × (信号 w 与误差 e 的乘积)，这是一种梯度型规则。
- 算法类：作者把文献里的连续时间算法归为 CA1–CA4，离散时间算法归为 DA1–DA3（p.883 Fig.3 与正文）；主要分析 CA1（Narendra–Valavani、Feuer–Morse 的算法，p.882）。CA2–CA4 包括 Morse、Egardt、Landau–Silveira、Kreisselmeier 等（p.881 引言），结论"mutatis mutandis"同样成立（p.884）。

**"未建模动态"指什么**
- 指真实对象里存在、但设计模型里没有的**高频动态**（寄生极点、传感器/执行器滞后等）。
- 作者的立场（p.882）："there are always unmodeled dynamics at sufficiently high frequencies (and it is futile to try to model those dynamics)"。

**文献里的稳定性证明所依赖的假设（p.881）**
- 对象的**相对阶**（极点数减零点数）已知；
- 对象极点数有已知上界；
- 离散时间要求纯延迟的整数个采样周期已知；
- 全局参数收敛要求输入"sufficiently rich"。
- 作者指出这些假设的核心后果：相对阶已知等价于误差传递函数"正实"（相位不超过 ±90°），而真实模型在高频恰恰不准（p.881）。

**本文考察的对象**：把相对阶已知的算法放到"实际带有未建模高频动态 + 输出端有持续扰动"的环境里，看会发生什么。

## 3. 主要结论与机理
### 3.1 作者给出的结论
- 摘要（p.881）："there exist two infinite-gain operators in the nonlinear dynamic system which determines the time-evolution of output and parameter errors."
- 摘要（p.881）："The pragmatic implication of the existence of such infinite-gain operators is that 1) sinusoidal reference inputs at specific frequencies and/or 2) sinusoidal output disturbances at any frequency (including dc), can cause the loop gain to increase without bound, thereby exciting the unmodeled high-frequency dynamics, and yielding an unstable control system."
- 引言（p.882）：本文主要贡献 "is in showing that two operators inherently present in all algorithms considered (as part of the adaptation mechanism) have infinite gain."
- 结论（p.888）列出自适应机制里的无穷增益算子会造成：参考输入是高频正弦时失稳；**任意频率的正弦输出扰动（包括直流）**时失稳。

### 3.2 回答 A：自适应控制器为什么会比固定控制器更差（白话 + 论文机理）
**类比（本卡的类比，非原文）**：想象扩音器的"自动音量"。它的规则是：如果听到输出里有持续的、没被压下去的杂音，就把音量旋钮往一个方向越拧越大。现实里扩音器与话筒之间有一个"某个频率上正好反相"的回路（相当于未建模的高频动态）。一个持续的小嗡嗡声让旋钮一直被拧大，直到回路增益在那个频率上超过 1，于是爆出尖叫（失稳）。固定音量的扩音器，旋钮停在设计时选好的安全位置，嗡嗡声再长也不会把它拧大，所以不会尖叫。

**论文的机理（p.882–885，作者自称"heuristic"，由仿真验证，p.884）**
1. 自适应闭环是**非线性时变系统**，稳定性取决于外部输入（引言 p.881："whose stability does depend upon the external inputs (reference input and disturbance inputs)"），而普通固定线性控制器不是这样（p.881："In nonadaptive linear designs the presence of disturbances does not impact upon the closed-loop stability."）。
2. 参数律 k̇ = Γ w e 里有两个"乘法—积分"算子，作者证明它们对正弦输入有**无穷增益**（p.883–884，Theorem 1、2）：只要 w(t) 里有一个频率为 ω0 的正弦分量，而误差 e(t) 里也有同频分量，则 w·e 在时间上的平均不为零，其积分使参数偏差 k̃(t) **随时间线性增长**（p.884 方程 (18)），进而 ũ(t)=k̃ᵀw 的幅值随 t 线性增长（方程 (19)，"an amplitude increasing with time"）。
3. 为什么两个信号会同频：参考输入含频率 ω0 的正弦，或输出端有同频的正弦扰动 d(t)，都会同时进入 w 与 e（p.884–885，Case 1 / Case 2）。
4. **机制一：相位机制（p.885，III-B-1）**。无穷增益算子本身只放大"与输入同频"的分量，把它放在反馈回路里。如果在 ω0 处，名义被控回路 g*B*/k_n*A* 因未建模动态而相位滞后到 ±180°，则符号反转 + 相位反转合成**正反馈**，同频正弦的幅值随时间线性增大，直到合成增益超过 1，闭环失稳。作者强调：对相对阶 ≥2 的一大类对象，总会在某个频率上有 ±180° 相位，所以只要输入或扰动恰好在那个频率附近，就有可能失稳（p.885："hinges on the assumption that g*B*/k*A* is strictly positive real"）。
5. **机制二：增益增加机制（p.885，III-B-2）**。这里关键不是相位，而是**误差里存在持续的稳态偏差**（例如输出端有任意频率的正弦扰动，或直流扰动）。w 与 e 的相关里含直流分量，于是参数发生**漂移（drift）**，k̃(t) 无界增长。参数不断增大，名义反馈增益也随之无界增大，闭环迟早在某个高频处增益超过 1 而失稳。作者的原话（p.885）："the parameters of the controller, defined in (10), i.e., k(t) = k* + k̃(t), will increase without bound."；还指出相对阶 ≥3 时，即使没有未建模动态，这种增益增长也会导致失稳。
6. **注意"参数看起来还正常"**：p.886 描述 Fig.6："At this point in time, even though the parameter values are well within the region of stability for the linearized system, highly unstable behavior results."（参数在"线性化后稳定"的范围内，仍然不稳）——失稳来自"参数在变化"这件事本身与未建模动态的相互作用，而不是某个参数值本身。
7. **为什么同样名义参数的固定控制器不会这样**：固定控制器（k 取常数）是线性时不变闭环，稳定与否只取决于极点，与输入幅值、扰动无关（p.881）。论文仿真的初始参数选在使线性化稳定的区域（p.885 方程 (35)，"a stable linearization of the associated error equations"），所以固定住这组参数，闭环是稳定的；自适应版本则被扰动和参考推离该区域。（"固定控制器在 Fig.6–11 同样例子里稳定"是我根据 p.881 与 p.885 的叙述所作的推断，论文没有单独画固定控制器的对照曲线，我在 Fig.6–11 里没有看到。）
8. **参考输入与扰动的不对称（p.888）**：作者说参考输入的限制可由设计者掌握，但"the designer has no control over the additive output disturbances"，而正弦扰动在实际中极常见（引言 p.882 举例 60 Hz 嗡嗡声）。

### 3.3 与持续激励（persistent excitation，PE）的关系（作者自己的说明，p.882）
作者在 1985 年版本里加了一段说明：先前版本发表后，有人认为"充分激励"可以克服这里的问题。他们承认，若输入充分激励，名义自适应系统指数稳定，于是在**足够小**的建模误差和扰动下稳定会保持；但（p.882）"the amount of modeling error or the amount of disturbance for which the adaptive system can maintain stability may be extremely small."。并说："sufficient excitation should not be viewed as a panacea which creates robust adaptive controllers but as a stabilizing effect in a delicate engineering tradeoff."

## 4. 仿真 / 例子（p.885–888，Fig.6–11）
**经典例子（p.885，方程 (33)–(37)）**
- 真实对象 = 名义一阶对象 + 一对"阻尼较大但没建模的复极点"：y = 2/(s+1) · 229/(s²+30s+229) · u。
- 参考模型：y_M = 3/(s+3) · r。控制器只有两个可调参数：前馈增益 k_r(t) 与输出反馈增益 k_y(t)。
- 初值：k_y(0) = −0.65，k_r(0) = 1.14（该组值使相关误差方程的线性化渐近稳定）；自适应增益全取 1。
- 理想名义被控回路（p.885 方程 (36)）：g*B*/A* = 527/(s³+31s²+259s+527)，在 16.1 rad/s 处相位滞后 180°（正文说明）。

**仿真结果（图中数字均来自页面图像；"失稳时刻"为从图上读出的大致值）**

| 图 | 参考输入 r | 输出扰动 d | 结果 | 对应机制 |
|---|---|---|---|---|
| Fig.6（p.886） | 0.3 + 1.85 sin 16.1t | 无 | 约 20 s 内失稳；k_r 增大，k_y 减小，参数一直漂移 | 相位机制：16.1 rad/s 恰是 180° 相位处（p.885 说明为使失稳在合理时间内出现，选 1.85 的较大幅值） |
| Fig.7（p.886） | 0.3 + 2.0 sin 8.0t | 无 | **未失稳**；参数先动后停 | 8 rad/s 处名义回路相位滞后不大，作者说 "the algorithm may stabilize despite the high gain operator" |
| Fig.8（p.886） | 2.0（常数） | 0.5 sin 16.1t | 约 75 s 内失稳 | 相位机制，扰动在"错误频率" |
| Fig.9（p.887） | 2.0 | 0.5 sin 8t | 约 560 s 才失稳；输出先长时间平稳，k_y 缓慢漂移，最后骤然失稳 | 增益增加机制：低频正弦扰动、没有相位问题，仍然失稳 |
| Fig.10（p.887） | 0.0 | **常数** 3.0 | 约 1040 s 失稳；输出长时间有非零稳态误差，k_y 幅值一直增大 | 增益增加机制：直流扰动，"no ability to act even as a regulator" |
| Fig.11（p.888） | 2.0 | 0.1 sin 8t | 约 550 s 失稳；对象换为 2/(s+1) · 100/(s²+8s+100)（未建模动态阻尼更小、频率更低），参数漂移更慢但仍失稳 | 同上 |

关键数字与说法：
- p.887："none of the systems analyzed with constant set point reference inputs have been able to counter this parameter drift for a sinusoidal disturbance at any frequency tried!"（作者称之为 "most disconcerting part"）
- p.887：失稳所需时间"is inversely proportional to the square of the magnitude of the part of the disturbance still present at the output of the closed-loop controlled system"；对直流扰动，必须取更大的扰动幅值才能在同样量级时间内失稳，因为名义控制器在直流增益更大、抑扰更好。
- p.887（作者对 Fig.11 的归纳）：扰动再被滤得很小，参数漂移只是变慢："it will indeed become unstable if the disturbance persists long enough."
- 作者未给出"参数漂移速度的公式"，也未量化多大扰动才触发失稳（p.887 称这需要进一步研究）。

## 5. 作者给的含义与建议（原文引用）
**含义**
- 结论（p.888）："unless something is done to eliminate the adverse reaction to disturbances at any frequency in the presence of unmodeled dynamics, the existing adaptive algorithms should only be considered as alternatives to other methods of control in situations where stable control can be guaranteed by possibly switching to known stable backup controllers or by implementing other "safety nets.""（页面图像核对。）
- 摘要（p.881）：要求进一步理解"how the currently implemented adaptive systems differ from the theoretical systems studied here and how further theoretical development can improve the robustness of adaptive controllers"。

**C. 文中给出或暗示的补救措施（只列文中确有的）**

| 措施 | 文中怎么说 | 位置 |
|---|---|---|
| 限制参考输入类 | 可缓解高频参考输入问题，但管不了输出扰动 | p.888 |
| 对输出或误差信号做低通滤波 | "will not work either"；文献 [15] 表明在输出端加滤波器"does nothing to change the basic stability problem" | p.888 |
| 加探测性（probing）参考输入压过扰动 | "the only way to counteract the drift cause by sinusoidal disturbance is to swamp out the effects of the disturbance with probing reference inputs. These inputs must be more than sufficiently exciting." 并说需要进一步研究其影响与实用准则 | p.887 |
| 充分激励 | 可使名义系统指数稳定从而在"一些"建模误差/扰动下保持稳定，但裕度可能极小，不是万灵药；Krause 等 [26] 指出输入还须"dominantly rich" | p.882 |
| 切换到已知稳定的备份控制器 / 其他"安全网" | 作者建议的使用条件（见上引文） | p.888 |

文中**未出现**：死区（dead zone，OCR 中只有 "dead-beat"）、σ-修正、泄漏（leakage）、归一化（normalization）、降低自适应带宽、参数投影。这些是后来发展的措施（见 5b）。作者也未提供经过证明的修复方案；摘要只说"Further understanding is required"。

### 5b. 背景知识，非本文（后来的补救方向，只作定位，不是本文内容）
- σ-modification / 泄漏项（Ioannou & Kokotovic 一类工作）、死区修正：让参数律在误差小时停止或衰减，抑制漂移；
- 归一化与鲁棒自适应控制（Ioannou & Sun 等专著）：把"未建模动态与有界扰动"写进设计与证明；
- 监督切换 / 多模型自适应（Morse、Hespanha 等）：用监督器在候选控制器间切换，并保留保证稳定的候选；
- 这些内容均不在这篇 1985 论文里，本卡也未逐篇核对。

## 6. Åström 的短评（p.889，PDF 第 9 页，已读页面图像）
**他认可的事实**
- 他说，早期版本在 CDC 上"inspired a lot of work on robustness of adaptive systems"，并总结（p.889）："If the reference signal is a step, then the system can be driven unstable by adding a small sinusoid with proper frequency to the reference or by adding measurement noise of any frequency."（Rohrs 的结果：一个有两个参数的简单 MRAS 在有高频未建模动态时的表现，p.889。）

**他不同意的地方：作者的"无穷增益"解释不够完整**
- "It is my opinion that this argument does not capture all the aspects of the problem."
- 他的替代解释（p.889）："The key elements of the argument are that parameters cannot be determined reliably unless the input signal is persistently exciting of the appropriate order [1]."
- 例子的解释：参考信号是阶跃，只"persistently exciting of order one"，于是只能唯一确定**一个**参数；两个参数被调整时可沿参数空间的一条曲线任意漂移，被扰动推着走；在有未建模动态时，漂移到某处后系统变得不稳定。
- 解决条件："The difficulties can be overcome if the input is a sinusoid which is persistently exciting of order two."
- 他的结论："Unmodeled dynamics will not cause any difficulties if the frequency of the reference signal is sufficiently low and sufficiently large in magnitude to overcome destabilizing effects from high-frequency inputs or noise."

**他给的补救（p.889）**
- 先判断信号性质；若无法保证，"the excitation of the input signal can be monitored. If the signal is not properly exciting, perturbations can be added, as suggested by dual control theory, or the adaptation to be switched off [4]."（图像转录；OCR 在此行乱码。）
- 他说这类方案已在若干实用自适应系统中使用，可视为常识"don't fit a model to bad data"的实现。
- 他还指出：Rohrs 等的启发式论证由平均化方程支持：参考为阶跃且有扰动时，参数沿一条平衡线漂移；平衡点及其局部稳定性取决于参考信号的频率（p.889）。

**对比**：Rohrs 等把原因放在算子的"无穷增益"上；Åström 把原因放在"输入不够激励，参数不可辨识，漂移"上。两者的共同点是：参数在不可靠的数据下漂移，而闭环对象含有未建模动态，所以漂移出去的参数会导致失稳。这是我（判断）对两种说法关系的概括，不是原文。

## 6b. 专项检索
对 OCR 文本（PDF 第 1–9 页，去掉 Altay 的文章，含参考文献表标题，所以只是约数）做关键词统计；括号里为出现的期刊页码。

| 关键词 | 命中（约） | 文本怎么说 |
|---|---|---|
| robust* | 13 | 题名与摘要的 "Robustness"、引言中的 "robustness properties"、p.889 Åström 的 "robustness of adaptive systems"；结论的"提高自适应控制器的鲁棒性"（p.881）。 |
| unmodeled | 32 | 全文主线（见第 2–4 节）。 |
| unstable / instabil* | 26 / 28 | 机理（p.885）与全部仿真（p.886–888）。 |
| bursting | 0 | 未提及（这篇没用"bursting"这个词；后来文献用它描述自适应系统的间歇性爆发式失稳，属背景知识）。 |
| persistent / excitation / exciting | 6 / 13 / 4 | p.882 的"充分激励"说明；p.887 的"探测输入"；p.889 Åström 的"persistently exciting of order one / two"。 |
| sinusoid* | 39 | 全文关键输入类型（p.885–888）。 |
| disturbance | 49 | 输出端持续扰动（含直流）；p.881、p.885、p.887–888。 |
| switch* | 2 | p.888 结论"possibly switching to known stable backup controllers"；p.889 Åström "switched off"。 |
| fixed | 0 | 字面没有出现；固定控制器在文中用 "nonadaptive" 表述。 |
| nonadaptive | 2 | p.881："In nonadaptive linear designs the presence of disturbances does not impact upon the closed-loop stability."（及同段前一句，"nonadaptive designs" 限制交叉频率、要求增益/相位裕度）。 |
| drift | 10 | p.885、p.887 "parameter drift"；p.889 Åström。 |
| dead zone / 归一化 / σ-modification | 0（dead 仅在 "dead-beat"） | 未提及。 |
| safety net | 2 | p.888 结论。 |

## 7. 映射：GRAM 部署模式比自己的鲁棒点 z=0 更差
本节**全部为判断**，不是论文原文；论文没有涉及学习型足式控制。

**背景（来自任务说明）**：GRAM 是学习得到的足式行走策略，隐变量 z 由历史在线估计；z=0 是用对抗扰动训练出的"鲁棒点"；部署时用信任权重 α = exp(−β·(‖σ̂‖²−δ)₊)（σ̂ 为隐变量估计的认知方差）在估计值与 z=0 之间插值；实验中在 107 个条件里有 21 个条件部署模式比强制 z=0 更差，而此时 α 仍在 0.6–0.96。

**直接可对照的现象**：Rohrs 的核心现象是"带适应机制的闭环，在模型类不对（缺了高频动态）时，比不适应的固定设计更差，而且适应机制自己的'不确定性/参数是否合理'指标没有报警"（参数仍在线性化稳定区内，p.886）。GRAM 的 21/107 与 α 仍高，现象上是同一类问题。但机理上不能字面套用，见下表。

| Rohrs 的机理要素 | GRAM 是否有对应物 | 判断（能否字面套用） |
|---|---|---|
| 参数在闭环里**连续在线**调整，用梯度律 k̇=Γwe（p.882 式 (7)） | 部分没有：GRAM 的隐变量由前馈估计器（权重冻结）从历史算出，没有在线学习、没有积分器；但"估计值随时间变化并反馈进策略"这一点相当于一个**时变的、依赖历史的参数** | 不能字面套用。积分型"漂移"（k̃ 线性增长）没有对应物；只能类比为"估计值 z 被历史里的某类模式持续推向某个区域" |
| 失稳来自**参数漂移 + 未建模高频动态 + 激励不足**（p.885，Åström p.889 称"参数不可靠地被确定"） | 有类比：z 估计在遇到训练分布外的历史（相当于模型类缺了某种动态、历史信息又不够）时被推向一个值，这个值下闭环表现比 z=0 差 | 半字面。可作为"估计值的候选解释"，但需要实验证据（例如看那 21 个条件里估计值是否沿某方向偏离）；论文本身只在线性对象里给出机理 |
| Rohrs 与**同样名义设计的固定控制器**对比（p.881 "nonadaptive"；p.885 线性化稳定初值） | 有直接对应物：z=0 就是"不适应"的参照，是 GRAM 的鲁棒点 | 可以套用比较结构：评价"适应"必须与"不适应的同名义设计"对照，而不能只与别的适应方法比；这点与 21/107 的发现完全同构 |
| 不确定性/参数合理性指标**不能提示**危险（p.886：参数仍在稳定区） | 有对应：α 只看认知方差 σ̂，高 α 说明"估计有把握"，不说明"估计出的 z 在闭环里更好" | 可以字面借用的一般教训：**参数不确定性小 ≠ 闭环更好**（若模型类本身错了，估计可以自信地错）。这也是主树里 L10a "自信地估错" 的邻域证据，但不构成对 GRAM 具体原因的证明 |
| 失稳的**证明与判据**（正实性、±180° 相位、无穷增益算子；Theorem 1–2） | 无 | 不能套用：GRAM 是非线性、高维、有接触的系统，没有 LTI 回路可分析；此处不存在"失稳"，只有"成绩变差" |
| 线性对象、相对阶、正实误差传递函数 | 无 | 不能套用 |
| 持续激励（PE）阶数与参数可辨识 | 弱对应：估计器的输入是历史，若历史信息量不足会导致估计不可靠 | 只能当类比；GRAM 估计器是前馈映射，不存在"参数收敛需要 PE"的数学陈述 |
| 补救：探测输入、关闭适应、切换到备份控制器（p.887–889） | 有对应：α→0 回到 z=0 即相当于"关闭适应/退回鲁棒点" | 可借用的设计思路：把"退回 z=0"的触发条件建立在**闭环后果**的监控上，而不是参数不确定性上。是否有效需要实验 |

**能直接带走的一般教训（判断）**：模型类不对时，一个适应机制可以选出比不适应的鲁棒基线更差的控制，而参数不确定性度量不会提示。

**不能带走的**：失稳/稳定性的证明、线性对象假设、梯度律与参数漂移的具体动力学、持续激励的数学条件。

**对论文叙述的使用建议（判断）**：Rohrs 1985 适合放在相关工作里作"适应机制可能比固定设计更差"的历史先例；不要写成"GRAM 的 21/107 就是 Rohrs 机理"。

## 8. 可信度标注
- 版本：IEEE Xplore 正式版 PDF（印有 Shenzhen Technology University 的下载页脚）；全部引文都在页面图像上逐字核对，页码为期刊页（PDF 页 + 880）。
- OCR 问题：OCR 在多处乱码或粘连，例如 p.888 结论段（"referece"/"safety nets" 引号）、p.889 Åström 段（"dualc..."）、p.887 的 "disconcerting" 被识别成 "b"、p.882 "sufficientexcitationisneededby…"；引文均以页面图像为准。图中的失稳时刻是从曲线横轴读出的大致数字，非作者给出的表值。
- 未读/略读：参考文献表只核对了题名；Altay 的文章未读；方程 (17)–(25) 的证明细节只读了结构，没有逐步验算。
- "固定控制器在同样例子里稳定"：来自 p.881 与 p.885 叙述的推断，论文没有给出对应仿真曲线。
- 第 5b 节与第 7 节为背景知识 / 判断，不是论文内容。
