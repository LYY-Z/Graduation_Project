# 查新缺口补查（2026-11-30）

范围：补 Google Scholar / IEEE Xplore 风格检索、中文文献、引用链（Semantic Scholar）、两篇 RA-L 全文。已在 final_novelty_verdict、systematic_search_application/method、fullread_batch1/2 中核实的论文不重复。

## 0. 先说明工具限制（影响"前 20 条"的口径）

- WebSearch 返回的是每次约 9–10 条链接加一段检索摘要，**不是 Google Scholar / IEEE Xplore 的原始结果页**，也无法取得"前 20 条"。下表的"命中"指单次检索返回的链接数，"新相关"指不在既有笔记里的相关项。
- site: 限定只用 `allowed_domains` 参数近似（ieeexplore.ieee.org、sciencedirect.com、mdpi.com、springer.com、scholar.google.com）。scholar.google.com 没有返回任何结果页，Google Scholar 实质未覆盖。
- 知网、万方、维普、百度学术：均没有返回过一个页面，中文数据库实质未覆盖（见 §6）。
- 本次新增条目除特别标注外，只读了摘要或检索摘录。

## 1. 英文关键词检索记录

| # | 关键词（含限定） | 命中 | 新相关 | 说明 |
|---|---|---|---|---|
| E1 | fault-tolerant legged locomotion reinforcement learning | 10 | 0 | 全部已知（TOLEBI、MoE、Saving the Limping、RJM、AcL、Hou 2402.08996） |
| E1' | 同上，限 ieeexplore.ieee.org | 9 | 1 低 | Legs-as-Arms（六足多任务，IEEE 11421579，含"容错步态"一句话，非执行器故障研究）；Meta-RL Motor Stuck（TASE，已知） |
| E2 | actuator failure quadruped learning | 10 | 0 | 全部已知（ACDR、ADAPT、Hou、Gait Timing、MoE、Morphology Priors、AcL） |
| E3 | wheel-legged robot fault tolerant control | 10 | 0（相关） | 无轮足；出现 Mecanum 轮式机器人容错（2512.06444）、重型轮式机器人容错（2502.03278），均为纯轮式、非 RL |
| E3' | wheel-legged robot actuator fault tolerant，限 IEEE/SD/MDPI/Springer | 10 | 0（相关） | 同上；另有 Mecanum 完全轮执行器失效重配置（MDPI，仿真）、leg-wheel 六足设计（MDPI Robotics 2017，只称单执行器失效可继续运动）。无轮足 |
| E4 | wheeled-legged motor failure | 10 | 0 | 无；FLORES（2507.22345）只做轮腿控制，无故障 |
| E5 | legged robot payload estimation fault diagnosis discrimination | 10 | 低 | 2604.03397（已知）、FT-WBC（已知）、WB-DRC 2508.13531（观测器容错，未读）；负载估计类（卡尔曼 2506.13432 等）不涉及故障 |
| E6 | distinguish payload change from actuator fault legged | 10 | 低 | 无直接工作。2610.08637（负载交互下的柔顺步行，负载质量辅助头，非故障）；2610.10465 LLA-MPPI（模型基，未读） |
| E7 | uncertainty-aware fault-tolerant control robot learning | 10 | 0 | 命中为无人机 GP-FTC（2202.12736）、主动推断传感器故障（2109.05870）、机械臂 NN-FTC，与足式无关 |
| E8 | epistemic uncertainty fault detection reinforcement learning | 10 | 0 | OOD 检测类（UBOOD、2503.05238、SEVI 2610.31829），非执行器故障，非足式 |
| E9 | disentangled context adaptation locomotion uncertainty | 10 | 1 低 | DMCM（见 §3）；GRAM 与 DADP（2602.04037，扩散策略中的无监督解耦，未读） |
| E10 | legged policy actuator fault false positive heavy payload misidentified（extended） | 9 | 低 | 无论文做过。仅有：重型液压腿 ISA Trans 2024 服役故障诊断（模型基，建模"无故障扰动"以区分故障，见 §3），及一份 GitHub issue 提议了"故障+负载偏移"联合基准（非论文，未核实） |
| E11 | Go2-W wheeled quadruped RL joint/motor failure | 10 | 0 | 无；Go2-W 只出现在跌倒恢复（2506.05516） |
| E12 | wheel-legged robot joint motor failure RL 2026（extended） | 9 | 0 | 无；Boston Dynamics 轮式 Atlas（新闻稿转述，非论文）称其结果反馈到执行器失效处理，未核实 |

结论：英文检索没有找到任何轮足执行器故障 + RL 的工作，也没有找到任何论文直接测"重负载被误判为故障"。

## 2. 中文检索记录

| # | 关键词 | 命中 | 新相关 |
|---|---|---|---|
| C1 | 轮足机器人 故障 容错 | 9 | 0。出现《轮足机器人切换机构设计与切换策略》（杨光等，Sirius，robot.sia.cn，已读摘要）：只讲轮/足模态切换与 MPC+WBC，**不涉及故障** |
| C2 | 足式机器人 电机故障 强化学习 | 9 | 0（全为已知 arXiv 论文） |
| C3 | 四足机器人 关节故障 容错控制 | 9 | 0。新出现：Springer《Complex & Intelligent Systems》2022 的关节锁死几何重构运动规划（s40747-022-00652-6，非 RL，未读全文，低） |
| C4 | 轮腿机器人 故障 切换 容错 | 9 | 0。出现《一种多模式轮腿移动机器人的设计与分析》（天津大学学报 2025，58(1)，cjournal.hep.com.cn），PDF 跳转未能打开，按标题判断为结构设计，**未核实**；《机器人》期刊相关项为轮足机构与多模态控制，不涉故障 |
| C5 | 负载辨识 故障诊断 区分 足式机器人 | 9 | 0。出现《足式机器人触地检测方法的研究综述》（浙江大学学报 2024，背景性）；RAPT（已知） |
| C6 | 轮足机器人 电机失效 容错 轮腿 论文 机器人 学报 | 9 | 0 |
| C7 | 足式机器人 执行器故障 容错 深度强化学习 知网 万方 | 9 | 0（工具返回的全是英文 arXiv，无 CNKI/万方页面） |
| C8 | 百度学术 轮腿机器人 关节电机 故障 容错 控制 | 9 | 0。出现《哈尔滨工业大学学报》2011 空间机器人关节故障检测（机械臂，无关） |

结论：能检索到的中文页面中，没有"轮足/轮腿机器人电机故障容错"工作，也没有"负载辨识与故障诊断区分"工作。但检索没有进入知网/万方/维普（工具未返回其页面），**不能据此断言中文库中不存在**。

## 3. 本次新发现的相关工作

| 论文 | 作者 / venue 年份 / 链接 | 要素对照 ①②③④⑤ | 威胁 |
|---|---|---|---|
| Meta RL for Robust Quadruped Locomotion under Joint Failures（ARER-MetaRL） | Wu, Chow, Wong, Chuah, Kanesan, Zhang；PLoS One 21(10): e0361099，2026-10-16（取自 PMC 页面）；pmc.ncbi.nlm.nih.gov/articles/PMC13674748 | ① 是（仅关节锁死，6 个以内）；② 无（不评估负载，故障隐含在任务嵌入，地形也进入任务变量）；③ 无；④ 有"任务条件 softmax 路由"但无不确定性，只是按推断任务路由；⑤ 无。仅仿真 | 低（与既有笔记中"PLoS One 元 RL"可能是同一篇；若是则只是补全书目） |
| Disentangled Multi-Context Meta-Learning (DMCM) | Kim, Kang, Kim, Hong；arXiv 2509.01297（2025-09），页面标注 CoRL 2025；arxiv.org/abs/2509.01297 | ① 无；② 无；③ 每个任务因素一个上下文向量（机器人属性 vs 地形），**无不确定性**；④ 无；⑤ 无 | 低（"按因素分块上下文"的先例，与 PA-LOCO 同类） |
| Disturbance-Aware Adaptive Compensation in Hybrid Force-Position Locomotion Policy | 作者未核；ICRA 2025，arXiv 2506.00472；GRAM 被引之一 | ① 无；② 无（处理负载与外扰，不涉故障）；③ 无；④ 无；⑤ 无 | 低 |
| Proprioceptive Force Estimation for Quadruped Locomotion and HRI | Wang, Yang, Tuerxun, Mo；arXiv 2609.34222（2026-09-28，预印本）；REA 的被引之一 | ① 无；② 无（外力估计，8.5 kg 负载超出 70 N 训练力上限仍能走，摘要层面；未讨论故障）；③④⑤ 无 | 低（可作"重负载超出训练范围"的旁证） |
| Servo torque fault diagnosis for heavy-legged robots using insufficient information | 作者未核；ISA Transactions 2024（ScienceDirect S0019057824000570，仅检索摘录） | ① 是（液压重型腿伺服）；② 建模"无故障扰动"以区分故障（模型基，属控制类先例，同 UIO 思路）；③④⑤ 无；非 RL | 低 |
| Fault-Tolerant Control of Mecanum Wheeled Mobile Robots | 作者未核；arXiv 2512.06444（2025-12） | ① 轮式执行器故障（完全与部分），按实时后验概率混合预定义故障控制律；非 RL、非足；仿真 | 低（⑤的"轮子执行器故障"邻居，模型基） |
| Evolutionary Gait Reconfiguration in Damaged Legged Robots；Robust Embodied Self-Identification of Morphology in Damaged Multi-Legged Robots | Farghdani, Chhabra 等；arXiv 2506.19968 / 2506.19984（2025-06） | ① 肢体损伤（六足），无训练 / IMU 识别；②③④⑤ 无 | 低 |
| Legs-as-Arms（六足多任务 RL） | IEEE 11421579（仅检索摘录） | ① 称有容错步态；其余无 | 低 |

未核实的项：**TriAdapt**（GRAM 被引，ICEAR 2026，人形多来源动力学偏移的在线残差适应）——检索未找到任何摘要页或预印本，其与"按来源"的关系仍为"未核实"。与我们的③最近的新线索只有它，需另想办法读到全文（见 §6）。

## 4. 引用链补查（Semantic Scholar Graph API，/citations 与 /references，limit=200，429 后等待 10–12 s 重试，均在 3 次内成功）

| 种子 | 重试 | citations 条数 | references 条数 | 与主题相关的新发现 |
|---|---|---|---|---|
| GRAM 2412.04323 | 无 | 8 | 49 | 与 2026-11-30 上午记录一致。新增核对：**Disturbance-Aware Adaptive Compensation（ICRA 2025）**（外扰补偿，非故障，低）；TriAdapt（未核实）；2606.03521 Post-Hoc Robustness for MBRL（标题层面，未读，估计与足式故障无关）。**仍无任何 GRAM 引用工作涉及执行器故障** |
| Random Joint Masking 2403.00398 | 1 次 | 12 | 33 | 与既有记录一致，**无新增**（JHA、SG-CPG、Gait Timing、FT-WBC、TOLEBI、DEFT、AcL(Artificial Life)、FT-CPG、DreamFLEX 等均已知） |
| DreamFLEX 2502.05817 | 2 次 | 12 | 44 | 与既有记录一致，无新增（Morphology Priors、Physics-Informed Ensemble、Mole Cricket 等已知；HIP、P3 与故障无关） |
| PROOF 2611.18305 | 2 次 | **0**（发布仅约两周） | 33 | references 全是感知式跑酷 / RMA / ABS 等，**不含任何执行器故障或 GRAM 工作**，说明 PROOF 作者未把自己放进故障容错或 GRAM 的脉络 |
| Rapid Embodiment Adaptation 2608.01506 | 无 | 8 | 40 | 被引全部是多机体 / 人形 / 力估计等：STRIDE、Remember Where You Walk、Locomotion with Online Awareness of Dynamics for Precision Footholds（2610.17930，未读）、CrossBFM、Proprioceptive Force Estimation、GAUGE（2609.32154，四足速度接口标定，未读）、Intelligence Across Embodiments、Shape Your Body。**无故障容错或不确定性门控工作**。references 40 条中**无 RJM、DreamFLEX、GRAM**（REA 并未把自己与故障容错文献联系） |

引用链结果：五个种子的被引表中**没有出现新的高威胁工作**。

## 5. 两篇 RA-L 2025 全文

| 论文 | 取得全文？ | 过程 |
|---|---|---|
| Fault Joint Detection and Adaptive FTC …（Liu, Wang, Li, Zhu, Ding；RA-L 10(10):10234–10241；DOI 10.1109/LRA.2025.3598620） | **否** | Semantic Scholar openAccessPdf 状态 CLOSED；Unpaywall：is_oa=false，best_oa_location=null，无仓库副本；WebSearch 找不到 arXiv 版本；IEEE 页面抓取返回空。只读到 S2 提供的完整摘要 |
| FT-CPG（Zhang, Hua, Qiu, Ding；RA-L 10(7):6936–6943；DOI 10.1109/LRA.2025.3572772） | **否** | 同上（CLOSED、无开放副本、未找到 arXiv、AMiner 页面空） |

依完整摘要能确认的（均为摘要层面）：

- Fault Joint Detection：Unitree A1，MPC+WBC，非 RL；GRU 检测多关节部分失效并输出初始力矩保留率，再用基于关节状态的控制器精估保留率；数据集开源；摘要未提负载或环境变化，未提不确定性、识别延迟。**是否测负载误判：未核实**（摘要无）。
- FT-CPG：model-free RL + CPG，分段训练，"网络策略推断故障"；单腿任意关节随机锁死或失力；Go1 零样本；摘要只写"unexpected situations"指故障组合，未提负载、不确定性、门控、延迟。**是否测负载误判：未核实**。

对既有结论的影响：二者在摘要层面都与②③④⑤无交集，威胁等级维持（中 / 中偏低）。这两项仍是"摘要级"，不能写成"已读全文"。

## 6. 仍无法覆盖的检索范围

1. **Google Scholar**：无法访问（scholar.google.com 限定检索无结果页）；被引追踪靠 Semantic Scholar 代替，二者收录不同。
2. **IEEE Xplore 全库**：只能通过搜索引擎间接命中少量页面，无法执行受控词或字段检索，也无法读 IEEE 全文（付费）；未覆盖 ICRA/IROS 2026 会议论文的正式版（只能靠 arXiv）。
3. **知网、万方、维普、百度学术**：WebSearch 一次都没有返回这些站点页面，原因是它们不被该检索工具索引或需要登录。**需要用户本人在校园网下用以下检索式人工查**：主题=（轮足 OR 轮腿 OR 轮式足式）AND（故障 OR 失效 OR 容错）；主题=（足式 OR 四足）AND（执行器 OR 关节 OR 电机）AND（故障 OR 失效）AND（强化学习）；主题=（负载 OR 质量）AND（辨识）AND（故障诊断）AND（足式 OR 腿）。
4. **两篇 RA-L 全文**：闭源且无开放副本，只能经校园 IEEE 订阅阅读。
5. **TriAdapt（ICEAR 2026）**：未检出摘要，作者未知。
6. 2026-12 之后的新预印本；PROOF 刚发布，被引为 0，后续引用需要在投稿前再查。
7. 专利、学位论文（硕博论文库）、会议论文集（中国自动化大会等）未覆盖。

## 7. 结论

**(a) 是否有新的高威胁工作：没有。** 本次所有新发现（§3）均为低；引用链（GRAM、RJM、DreamFLEX、PROOF、REA）没有新增故障容错或分来源不确定性门控工作。轮足执行器故障 + RL 在英文检索中仍然无先例；中文只在能检索到的页面范围内无先例，未覆盖知网等库。

**(b) 对 final_novelty_verdict 的修改建议（只改措辞，不改结论）：**

1. §3.1 第 3 条（⑤ 轮足）：补写"检索覆盖 WebSearch 对 IEEE/ScienceDirect/MDPI/Springer 的限定检索、arXiv、Semantic Scholar；中文库与 Google Scholar 未直接覆盖"。最接近的新增邻居是纯轮式（Mecanum、重型轮式）模型基容错，与轮足 RL 不同，应在相关工作中一句带过。
2. §3.1 第 2 条（② 误判）：保持。E5/E6/E10 再次没有找到任何论文测过"重负载被误判为故障"。控制类先例（重型腿伺服诊断建模无故障扰动）支持"区分故障与扰动是已有目标"的表述，与 §3.2 第 4 条一致。
3. 对比表：Fault Joint Detection 与 FT-CPG 的"处理"栏里"需补读全文"改为"全文闭源且无开放副本，已确认只能依摘要；是否测负载误判列为未核实，由用户经校园 IEEE 订阅补读"。
4. §3.5 检索局限：把"未检索 IEEE Xplore 全库、Google Scholar 与中文数据库"改成"已尝试，原因同本文 §6；仍未覆盖，需用户人工查中文库"。
5. 相关工作中可新增一行低威胁条目：ARER-MetaRL（PLoS One 2026，若与既有"PLoS One 元 RL"为同一篇则只补书目）、DMCM（分因素上下文，CoRL 2025，无不确定性）。

**(c) 不确定项**：TriAdapt 未核实；两篇 RA-L 的"是否测负载误判"未核实；中文库与 Google Scholar 未覆盖。投稿前一个月仍需增量检索，并让 PROOF 的被引在发布后几个月再查一次。
