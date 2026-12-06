# 2003｜Overcoming the limitations of adaptive control by means of logic-based switching
- 作者与单位：João P. Hespanha（UC Santa Barbara 电气与计算机工程系）、Daniel Liberzon（UIUC 协调科学实验室）、A. Stephen Morse（Yale 电气工程系）。来自首页。
- 出处与状态：正式发表。Systems & Control Letters 49(1):49–65，2003。DOI 10.1016/S0167-6911(02)00342-0（首页印有）。性质：作者自称"tutorial, non-technical"的教程式文章（摘要，p.49），没有定理证明。
- 链接：全文取自 https://www.eng.yale.edu/controls/2003/overcoming.pdf （Yale 工程学院 controls 组网站）；DOI 页 https://doi.org/10.1016/S0167-6911(02)00342-0 为 Elsevier（OpenAlex 标记非开放获取）。UC eScholarship 另有一份 https://escholarship.org/uc/item/7vh7t5n7 （Semantic Scholar 标记 GREEN），本机 curl 被 403 拦截，未取到，不依赖。
- 全文获取：已读全文。版本 = 期刊版式的 PDF（Elsevier 页眉页脚，页码 49–65，共 17 页，本地 PDF 页 = 期刊页 − 48），由作者所在机构站点提供。与 2003 SCL 原文的权威性关系：版式与页码与正式发表版一致，可视为同一文章；版权/授权条款网页上未写明，本卡只引用不再分发。本地文件：C:/Users/RJ903/AppData/Local/Temp/claude/3539a96fb9884e79/0bbc2a4c-0f01-4670-a802-983c2a0caf69/scratchpad/hespanha/yale.pdf 与 y_R.txt（pdftotext 原始顺序；希腊字母、下标、"–"在提取中丢失，下文引文避开了这些位置）。
- 本卡读法：全文 17 页精读，参考文献只用来核对被点名论文。Safonov 的 unfalsified control（未证伪控制）没有读原文，只记录本文对它的一句指向（见 §4）。
- 字段 id：NC 自适应 / 切换控制理论（新增邻域）

## 0. 先给初学者的三个词
- 自适应控制：被控对象（机器人、电机等）的参数不确定，控制器一边"边运行边估计参数"，一边按估计值调整自己。
- 确定性等价（certainty equivalence）：把"估出来的模型"当作真模型，直接用针对这个模型设计好的控制器。
- 监督式控制（supervisory control）：不连续地微调参数，而是准备一组候选控制器，由上层"监督者"根据数据在它们之间切换。

## 1. 作者指出的经典（估计器 + 确定性等价）自适应控制的局限
作者开头先说明经典做法："a suitable controller is selected on the basis of the current estimate for the uncertain process"（§1，p.49）。然后给出的局限，按原文列：

| # | 局限 | 原文位置 | 白话 |
|---|---|---|---|
| a | 难以构造连续参数化的控制器族 | §1, p.49–50 | 未知参数以复杂方式进入模型时，很难写出"随参数连续变化的候选控制器"。 |
| b | 在连续区域上估计本身就难 | §1, p.50 | 在连续的参数范围里估计，本身可能很难；要鲁棒、高性能时更严重。 |
| c | 对模型类的限制很苛刻（线性参数化、凸集） | §4.1, p.59–60 | 梯度下降式在线估计只在"模型对参数是线性的、参数集合是凸的"时才有可证明的下降。 |
| d | 稳定化性丧失 loss of stabilizability | §4.2, p.62 | 为了凑成线性/凸，常把参数"过参数化"，结果估计模型里混进了无法被控的模型。 |
| e | 不方便使用现成的非自适应控制器 | §1, p.50；结论 p.63 | 传统自适应要为连续调参专门设计控制律；监督式可直接用现成控制器（模块化）。 |

关于你关心的另外几点，如实说明：
- "瞬态慢/无界、对未建模动态与噪声脆弱"：本文**没有**把它们列为经典自适应的局限来论证。唯一相关的是结论里的信念陈述，且明说没有对比证据（引文见下）。
- 未建模动态与噪声在本文只作为框架的"扰动输入"出现（§2, p.51：过程"possibly perturbed by a bounded disturbance input d and a bounded output noise n"），鲁棒性细节全部转引 Morse 1996/1997 等（[35,36]）。

> "it is actually our belief that one of the most important ones is the high performance of this type of adaptation algorithms in terms of both transient and steady-state behavior. A precise comparison of the performance of supervisory and traditional adaptive control methods is beyond the scope of this paper." —— §5, p.63

白话：作者"相信"监督式在瞬态和稳态上性能好，但本文没有做精确对比，所以这是信念不是结论（判断：不能当作"已证明瞬态更好"来引用）。

关于 d（稳定化性丧失）的具体例子（Example 5，p.61–62）：对一个参数为 p∈[-1,1] 的三阶传递函数，若为了线性化引入虚拟参数 q=p²，凸化后的参数集合里出现"unstable pole-zero cancellation"（不稳定的零极点对消）的模型，无法用线性输出反馈镇定。作者原句：

> "This is known as the loss of stabilizability problem." —— §4.2, p.62

## 2. 监督式（logic-based switching）怎么工作
（§2, p.51–54；图 1 在 p.52）三个部件加一族候选控制器：
1. 多估计器 multi-estimator E：输入过程的输入 u 与输出 y，输出一组"各候选模型 p 预测的输出" y_p。
2. 监测信号生成器 M：输入"估计误差 e_p = y_p − y"（原文公式，p.51），输出"suitably defined integral norms of the estimation errors, called monitoring signals"（p.51）。直白说：对每个候选模型，累计它过去预测误差的大小（例如误差平方的积分，式 (4) 前后，p.53；带遗忘因子的版本见式 (17)，p.61）。
3. 切换逻辑 S：输入这些监测信号，输出一个分段常值的"切换信号"，决定当前用哪个候选控制器。

候选控制器族 {C_q}：每个可能的对象模型至少有一个候选控制器能"解决问题"（§2, p.51）。可以有限个并联实现，或用 state-sharing（状态共享）让维度不随候选数增长（p.51）。

切换规则与防抖（hysteresis / dwell-time）：

> "In this way, supervisory control selects the candidate controller that corresponds to an estimator error that has been small for some time (in an integral sense). To prevent chattering, one approximates this mechanism by introducing a dwell-time [35] or hysteresis" —— §2, p.53

白话：谁的预测误差在一段时间内持续小，就选谁对应的控制器；为了避免来回乱切，加"驻留时间"（切完至少停一会儿）或"滞回"（新的要明显好于旧的才切）。文中用的是 scale-independent hysteresis（与信号幅度无关的滞回，p.53，引 [11,12]）。

分析逻辑靠四个性质（§2, p.52–54）：
- Detectability（可检测性，属于候选控制器）：每个固定的 q，闭环对相应估计误差是"可检测"的，简单说"估计误差小，状态就不会失控"。
- Matching（匹配性，属于估计器）：真实模型落在第 p* 个模型的邻域里时，对应的估计误差 e_{p*} 要小（例如指数收敛到 0）。
- Small Error Gain（小误差增益，属于切换逻辑+监测信号）：被选中控制器对应的误差不比最小的误差大太多。有限情形下式 (4)：积分误差 ≤ C × 最小那个模型的积分误差（C 与候选数、滞回参数有关，p.53）。
- Non-Destabilization（不失稳，属于切换逻辑）：切换本身不破坏可检测性（切换足够慢、或有限时间后不再切）。
作者点明矛盾（p.53）："there is a conflict between the desire to switch to the smallest estimation error to satisfy the Small Error Gain Property and the concern that too much switching may violate the Non-Destabilization Property"。

模块化：这四个性质分别由控制器、估计器、切换逻辑单独保证，互不依赖具体实现（§1, p.50）。

## 3. 作者声称的保证与前提
- 总体论证链（§2, p.53）：匹配性 ⇒ 至少一个估计误差小；小误差增益 ⇒ 被选误差也小；可检测性 + 不失稳 ⇒ 状态有界/小。作者说由此可对"quite general classes of uncertain systems"分析稳定性与鲁棒性，但具体证明引用 [35,36,17,15]，本文没有给出。
- 有限候选集：Example 2（非完整约束小车泊车，p.55–56）：
> "If the set P is finite, all signals in the resulting supervisory control system remain bounded, the switching stops in finite time, and the state converges to zero. If P is infinite, the analysis breaks down because the switching can no longer be guaranteed to stop" —— §3 Example 2, p.56
- 无限参数集：上面一句已说明——分析失效，只有仿真表现好；结论里把"nonlinear systems with infinite parametric uncertainty and/or unmodeled dynamics"的稳定性证明列为开放问题（§5, p.63）。
- 有限控制器族能覆盖连续不确定性：引 [1]（Anderson 等 2000），"under appropriate conditions, this can always be achieved with a finite controller family"（§1, p.50，本文只转述不证明）。
- 对未建模动态/噪声的鲁棒性：框架允许每个 p 对应一个"以标称模型为中心的族 F_p"来容纳未建模动态（p.51），噪声与扰动有界；具体鲁棒界不在本文。
- 前提小结：对象属于已知的模型族；线性情形有"确定性等价镇定定理"可保证可检测性（p.52），非线性有扩展；估计器能写成状态共享形式才可避免维度爆炸，否则会得到高维控制器（Example 4，p.59；§5, p.63）。
- 结论里还有一个"别滥用"的忠告：

> "one should certainly think twice before using supervisory control and only take this route if a simpler robust controller with acceptable performance cannot be found." —— §5, p.63

- 作者列出的开放问题（§5, p.63）：闭环性能的紧界；无限不确定+未建模动态的稳定性；状态共享不可行时如何"gridding"网格化参数空间；避免切换到可能不稳定的候选控制器，哪怕只短暂接入（"Promising results on the last two topics"见 [1,2]）。

## 4. 对我们的关键点：切换由"性能/预测误差"决定，还是由"参数估计的不确定度"决定？
结论（事实）：由**闭环中实测的、各候选模型对输出的预测误差的累积范数**决定，不是由参数估计的方差/置信区间决定。证据：
- 监测信号就是 e_p = y_p − y 的积分范数（§2, p.51）；切换选"最小监测信号"（p.53，引文见 §2）。
- 参数估计本身也被定义为"最小化监测信号的那个 p"，而不是单独的估计器输出：

> "we are no longer forced to continuously tune this variable and can instead directly choose for p̂, e.g., the value that minimizes some integral norm of e_p̂ := y − F(p̂, z)" —— §4.1, p.60

- 文中没有出现"协方差、置信区间、认知不确定性"一类的概念（全文检索，仅作"没有提到"的事实陈述）。

要分清的两层（判断，注意本文的措辞）：
1. 本文主线是"基于估计器的确定性等价"版本，信号是"模型预测误差"，不是"被选控制器自己的闭环性能"。
2. 作者在引言把监督算法分成两类（§1, p.50）：

> "those based on process estimation, using either certainty equivalence ... or model validation [22,8,47]; and those based on direct performance evaluation of each candidate controller [45,44,23,38]."

后一类里 [45,44] 是 Safonov 等的未证伪控制（unfalsified control），[23] 是 Kosut 的迭代未证伪自适应控制：它们直接用数据评估"若当初用候选控制器 C_q，闭环性能会不会达标"，不需要被控对象模型。作者说两类"share key structures and exhibit important common properties"，本文"mostly address estimator-based"（p.50）。**本卡没有读 Safonov 原文**，对未证伪控制只能说到这里；如果要把它作为"性能信号"依据，需要另读 Safonov & Tsao 1997。

另一个可用的事实：本文不同意"估计越准越好"。作者让估计只服务于"选谁"，并允许估计在大范围内跳变（式 (13) 的注释："can produce very rapidly varying and possibly discontinuous estimates"，§4.1, p.60），用滞回或驻留时间压住抖动。

## 5. 与上一篇（Rohrs 1985，卡 `NC_1985_rohrs_adaptive`）相比（主编者补，判断）
- Rohrs 1985 指出问题：连续参数自适应在未建模动态下，参数会漂到让闭环更差甚至失稳的位置，而"参数还在名义稳定区内"并不能提前报警（Rohrs p.886）；作者建议在不能保证稳定时"switching to known stable backup controllers"（Rohrs p.888）。
- 本文（2003）给出一条系统的出路：不再连续调参数，而是在一族候选控制器之间切换，**切换依据是每个候选模型在闭环里的输出预测误差的积分（监控信号），而不是参数估计的不确定性**（p.51、p.53）。
- 两篇合起来构成本课题候选 gap #1 的控制理论谱系："自适应可能比固定设计更差"（Rohrs）→"用闭环里测到的误差来决定用哪个控制器"（Hespanha 等）。但两篇都是线性（或特定非线性）对象、有候选模型族和估计器，学习型足式策略没有这些结构，所以只能借思想，不能借定理。

## 6. 可信度标注
- 版本：期刊版式 PDF（作者所在机构站点），pdftotext 提取，希腊字母和下标有缺失；所有引文均取自无符号的英文句子，已对照 y_R.txt 核对；页码 = 页眉印的期刊页码。
- 这是教程性概述：保证部分全是"转述 + 引用别文"，没有定理编号，不能当作"本文证明了 X"。凡标"大意"的句子是本卡意译，没有加引号。
- 仿真（Example 1、3、4）：参数设定见各例，参数"time-varying"且偏离网格 1%（Example 1，p.54），只是示例，没有与经典自适应控制的对照实验。
- 未读：Safonov 未证伪控制原文；Hespanha 的 CDC 2001 教程；Hysteresis-based switching（Automatica 2003）；这些未取回。

## 7. 映射到学习型运动控制（判断，非本文内容）
设定：一个学习得到的足式运动策略，有"自适应分支"（学习得到，推断环境/故障）和"鲁棒回退分支"，目前用估计器的认知方差（epistemic variance）来决定用谁。

可借鉴的对应关系（判断）：
| 本文概念 | 学习型运动控制中的类比 |
|---|---|
| 候选控制器族 | 自适应策略、鲁棒回退策略（候选很少，2 个到几个） |
| 多估计器 y_p | 动力学预测模型（学习得到的前向模型 / 状态估计器）对下一时刻本体感知的预测 |
| 监测信号 ∫e_p² | 预测误差的滑动窗口（带遗忘因子，对应式 (17)）累积量；也可以是跟踪误差累积量、或价值函数相对预期的下降 |
| 滞回/驻留时间 | 门控的迟滞阈值（进入回退和退出回退用不同阈值）、最短驻留步数，防止在两个策略之间来回抖动 |
| 选"最小监测信号" | 谁的预测误差近期持续更小就用谁（而不是谁的参数方差更小） |

本文给我们的明确论据：用"闭环实测的预测/性能误差"而不是"参数估计的确定度"来做切换决策，有成熟的理论框架可参考；方差门控是"对估计的自信度"，监测信号是"对已经发生的事的核对"，二者回答的是不同问题（判断）。

会失效的假设（判断，逐条对照本文前提）：
1. 本文需要"一族候选模型 + 每个模型有对应估计器"，匹配性要求"真实模型落在某个候选里时，对应估计误差指数衰减"。学习型足式没有这样的候选模型族，也没有这种误差衰减保证。
2. 可检测性（"估计误差小 ⇒ 状态小"）在线性系统有定理（p.52），接触切换的非线性、非光滑足式动力学没有。
3. 不失稳性质要求切换"足够慢"或有限次后停止（p.53）；学习策略间的切换没有这样的分析，更没有稳定性证明。
4. 本文保证只针对有限候选集；足式的"故障/环境"是连续的、未标注的、多维的，接近"无限集"情形，作者自己承认此时"the analysis breaks down"（p.56）。
5. 监测信号需要可测输出 y；足式里要选的输出（本体感知预测、速度跟踪）本身受接触噪声和延迟影响，累积范数的阈值需要重新标定。
6. 本文没有研究"监测信号本身被未建模动态污染"之外的失效，如传感器漂移、故障被误判；这些要靠我们自己的实验去查。

实际可操作的启发（判断，仅为候选，不是实验结论）：
- 把门控信号从"认知方差"改成或补充"预测误差累积 + 滞回"，在 A/B 对比里作为一个独立的门控方案。
- 加一个"最短驻留步数"，避免策略间抖动。
- 风险提示：作者结论里的劝告（p.63）也适用——若一个更简单的鲁棒策略已经够用，就不要上监督式切换。
- 未证伪控制（Safonov）的想法——用实际测得的闭环数据反推"某个候选策略此前会不会表现达标"——与"价值下降/跟踪误差"类信号更接近，但本卡未读原文，不对其细节下结论。
