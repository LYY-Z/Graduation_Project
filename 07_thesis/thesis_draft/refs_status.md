> 2026-12-19 第二版注：本表“引用章”列已过时（ch5 已改用 gram/ppo/isaaclab，mittal2023orbit 不再被任何章引用；v2 另新增 verhaegen2010、sun2026damage、unitree2026go2w、unitree2026urdf，cully2015 已被 ch1 引用）。以 build/out/build_report.md 的构建日志为准：当前未被引用的是 mittal2023orbit、osband2023epinet、liu2022limping、guo2023demos。

# refs_status：参考文献核验状态

核验日期 2026-12-19。状态含义见 `refs.md` 文首（A=出版社 PDF 首末页核对；B=Crossref/PMLR 元数据；C=arXiv/DataCite 记录，预印本或出处未核到；D=教材未在线核对）。"引用章"列含已写章节；ch5 为同事所写，其使用的旧键名 queeney2026gram、schulman2017ppo 在 refs.md 中已不存在（见 LEAD_REPORT）。

本次新做的核对：

- Crossref 重核：gram、cully2015、su2024symmetry、guo2023demos、yang2020faultaware、sartoretti2019；
- DataCite：isaaclab（arXiv 2511.04831）、rslrl（arXiv 2509.10771）；
- PMLR 页面元数据：ceirl；
- 三篇中文文献（wu2021biped、zhu2023gait、chen2025codesign）：打开仓库里的出版社 PDF 首页，中文题名、作者、卷期与 refs.md 一致；页码取自仓库核实表；
- 改正：su2024symmetry 由 C 升 B（会议名与页码经 Crossref 核到）；yang2020faultaware 原按预印本著录，实为 CYBER 2021 会议论文；guo2023demos 实为 RA-L 2023；rudin2022 去掉未核到的届次。

| key | 语种 | 状态 | 发表状态 | 引用章 | 核验说明 |
|---|---|---|---|---|---|
| hwangbo2019 | 外 | B | 正式 | ch1 | B：DOI 10.1126/scirobotics.aau5872。 |
| lee2020 | 外 | A | 正式 | ch1,ch2 | A（开题 [1]）。 |
| rudin2022 | 外 | B | 正式 | ch1,ch2 | B：PMLR 第 164 卷网页（首页 91，末页 100，2022-01-11 出版）。已去掉未核到的届次"5th"，按仓库核实表 B1 写作 CoRL 2021。 |
| kumar2021rma | 外 | B | 正式 | ch1,ch2 | B：Crossref。RSS 论文集无页码。 |
| lee2024 | 外 | A | 正式 | ch1 | A（开题 [2]）。 |
| matsuzawa2026 | 外 | A | 正式 | ch1 | A（开题 [3]）。 |
| li2026scaling | 外 | A | 正式 | ch1 | A（开题 [17]）。 |
| liu2025locoformer | 外 | A | 正式 | ch1 | A（开题 [13]；页码按 PMLR 第 305 卷网页）。 |
| wu2021biped | 中 | A | 正式 | ch1 | A（开题 [4]；中文题名未逐字比对，定稿前打开 PDF 看一眼）。 |
| zhu2023gait | 中 | A | 正式 | ch1 | A（开题 [5]；中文题名未逐字比对）。 |
| chen2025codesign | 中 | A | 正式 | ch1 | A（开题 [6]）。 |
| sutton2018 | 外 | D | 正式 | ch2 | D。 |
| ppo | 外 | C | 预印本 | ch2,ch4 | C：预印本，无正式出版出处。 |
| schulman2016gae | 外 | C | 预印本 | ch2 | C：通常记为 ICLR 2016 论文，会议出处未核到，按 arXiv 著录。 |
| mittal2023orbit | 外 | B | 正式 | ch5 | B：DOI 10.1109/LRA.2023.3270034。Isaac Lab 的前身框架。 |
| isaaclab | 外 | C | 预印本 | ch2,ch3 | C：DataCite 记录（arXiv DOI 10.48550/arXiv.2511.04831）核到题名、团体作者 NVIDIA 加 106 位个人作者（首位 Mittal）、2025-11；仓库核实表 C 同。预印本。 |
| rslrl | 外 | C | 预印本 | ch2 | C：DataCite 记录核到题名、5 位作者、2025-09。预印本；本文使用的库版本为 rsl_rl 2.0.0，与该文描述的版本关系未核对。 |
| pinto2018asymmetric | 外 | B | 正式 | ch2 | B：Crossref。 |
| gram | 外 | B | 正式 | ch1,ch2,ch3,ch4 | B：DOI 10.1109/LRA.2025.3641155。作者为 Queeney、Cai、Schperberg、Corcodel、Benosman、How（仓库 `02_learning/course/07_gram.CN.md` 开头写的作者名单有误，以此为准）。 |
| osband2023epinet | 外 | C | 预印本 | （备用，未引） | C：通常记为 NeurIPS 2023 论文，会议出处未核到，按 arXiv 著录。 |
| cully2015 | 外 | B | 正式 | （备用，未引） | B：Crossref 记录（DOI 10.1038/nature14422，2026-12-19 重核）；仓库核实表 A5。 |
| ceirl | 外 | B | 正式 | ch1 | B：PMLR 第 305 卷页面元数据（题名、作者、起止页 3285-3303，2025-10-07 出版；2026-12-19 在线核对）。该文内容（故障个数、平台）只见于仓库 2026-12-09 调研记录，未经 12-18 重开原文，正文已标【待核对】。 |
| luo2023ftnet | 外 | B | 正式 | ch1 | B：DOI 10.1109/LRA.2023.3329766。 |
| wux2023degradation | 外 | A | 正式 | ch1 | A（开题 [8]）。 |
| kim2024masking | 外 | A | 正式 | ch1 | A（开题 [9]）。 |
| matsuura2026 | 外 | A | 正式 | ch1 | A（开题 [7]）。 |
| liuk2025fault | 外 | A | 正式 | ch1 | A（开题 [12]）。 |
| zhang2025ftcpg | 外 | A | 正式 | ch1 | A（开题 [11]）。 |
| wul2026meta | 外 | A | 正式 | ch1 | A（开题 [10]）。 |
| li2026jat | 外 | B | 正式 | ch1 | B：DOI 10.1109/IJCNN69854.2026.11729603。 |
| xu2025acl | 外 | C | 预印本 | ch1 | C：预印本。 |
| qiu2025umc | 外 | C | 预印本 | ch1 | C：预印本。 |
| yang2020faultaware | 外 | B | 正式 | ch1 | B：Crossref 记录（DOI 10.1109/CYBER53097.2021.9588329，2026-12-19 重核）；arXiv 2011.08728 为其预印本。原稿按预印本著录，已改为正式会议。 |
| liu2022limping | 外 | C | 预印本 | （备用，未引） | C：预印本（备注栏写已投 IEEE RA-L）。 |
| turrisi2026moeft | 外 | C | 预印本 | ch1 | C：预印本。 |
| chen2026relimb | 外 | C | 预印本 | ch1,ch2,ch5 | C：预印本 v1，2026-12-05；备注栏写"Preliminary version"。 |
| you2026higher | 外 | C | 预印本 | ch1 | C：预印本；arXiv 备注栏写"Accepted to IROS Workshop BLPC 2026"（研讨会稿，不是正式会议论文）。仓库资料库里这一项标的是"出处未核实"，本次核到了备注栏。 |
| zhang2024composer | 外 | B | 正式 | ch1 | B：DOI 10.1109/ICRA57147.2024.10611040。 |
| ordonez2025symmetries | 外 | A | 正式 | ch1,ch2 | A（开题 [14]）。 |
| mittal2024symmetry | 外 | A | 正式 | ch1,ch2 | A（开题 [15]）。 |
| su2024symmetry | 外 | B | 正式 | ch1,ch2 | B：Crossref 记录（DOI 10.1109/IROS58592.2024.10802439）核到会议名与页码 6899-6906（2026-12-19 本次重核，同仓库核实表 B20）。 |
| abdolhosseini2019 | 外 | B | 正式 | ch1,ch2 | B：DOI 10.1145/3359566.3360070（Crossref 的会议名为"Motion, Interaction and Games"，"12th ACM SIGGRAPH Conference on"是惯用全称，定稿前确认）。 |
| hakoda2026symmetry | 外 | A | 正式 | ch1 | A（开题 [16]）。 |
| wei2025msppo | 外 | C | 预印本 | ch1 | C：预印本。 |
| sartoretti2019 | 外 | B | 正式 | ch1 | B：DOI 10.1109/TRO.2019.2922493。 |
| yan2024masa | 外 | B | 正式 | ch1,ch2,ch4,ch5 | B：DOI 10.1109/ICRA57147.2024.10610949。 |
| liu2024masq | 外 | C | 预印本 | ch1 | C：预印本。 |
| liu2025mash | 外 | C | 预印本 | ch1 | C：预印本。 |
| guo2025rolt | 外 | B | 正式 | ch1 | B：DOI 10.1109/IROS60139.2025.11247492。 |
| guo2023demos | 外 | B | 正式 | （备用，未引） | B：Crossref 记录（DOI 10.1109/LRA.2023.3301274，2026-12-19 重核）。原稿按预印本著录，已改为正式发表。 |

## 仍未核实或需注意

- sutton2018：教材，D，未在线核对（Crossref 查不到该书）。
- abdolhosseini2019：会议全称写法待确认。
- schulman2016gae、osband2023epinet：通常记为 ICLR 2016、NeurIPS 2023 论文，会议出处未核到，按 arXiv 著录。
- ceirl：条目著录已核，正文对其内容的转述来自 2026-12-09 调研记录，已在 ch1 标【待核对】。
- Damage-Aware（OpenReview JwpvRd730L）：作者全名与出版状态未核实，未放入 refs，正文未引。
- 知网、万方检索未做，中文文献只有 3 条，均为开题报告原有。
