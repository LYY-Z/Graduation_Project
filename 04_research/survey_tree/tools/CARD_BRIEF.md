# Reading-card brief (shared by all card agents)

Context: an undergraduate (no research background) is learning to map a research field by reading surveys year by year and growing a tree. Field: learning-based locomotion control of legged and wheeled-legged robots, focus on ADAPTATION, ROBUSTNESS, FAILURE RECOVERY (sim-to-real gap, unseen dynamics, payload/friction/terrain change, pushes, actuator faults/damage, fall recovery, uncertainty/OOD). Your job: write ONE reading card per survey assigned to you, in plain Chinese (keep English paper titles and English quotes as-is).

Full text of each survey has been extracted to a .txt (pdftotext -layout) in
C:/Users/RJ903/AppData/Local/Temp/claude/3539a96fb9884e79/0bbc2a4c-0f01-4670-a802-983c2a0caf69/scratchpad/survey_txt/
Page breaks are form-feed characters (\f); count them to get the PDF page number. Use Grep/Read on the txt (read in chunks). Do NOT use web search to replace reading the text. You may WebFetch arXiv abs pages only to confirm a representative paper's arXiv ID/venue.

## HARD RULES
1. Quotes must be copied VERBATIM from the txt (you may join lines broken by layout and drop hyphenation at line ends; mark omitted words with "..."). Each quote gets section number + PDF page. Never paraphrase inside quote marks. Never invent a quote. A separate script will check every quote against the txt; failing quotes will be deleted.
2. Keep each quote <= 60 words. Prefer 4-10 quotes total for limitations + future directions, chosen for relevance to our field.
3. For representative papers: give title (English), year, venue if the survey's reference list says it, and an arXiv/DOI link ONLY if you are sure (from the reference list or a quick check); otherwise write "链接未核". Mark each as [综述引用] (taken from the survey's text) — do not add papers the survey does not cite.
4. Write in plain Chinese a first-year student can follow; explain each technical term once in brackets.
5. Map every method family and every limitation to the fixed node IDs below. If something important for our field fits none, create a NEW id like "NEW-xxx" and say why. If the survey says nothing about a node relevant to our field, say so explicitly in section 6 (silence is also information).
6. Do not write anything about the student's own project. Do not edit any file other than your card(s).

## Fixed node vocabulary (use these IDs)
Method families:
M1 域随机化 domain randomization (dynamics/visual)
M2 系统辨识/执行器建模/real-to-sim (actuator net, SysID, sim calibration)
M3 鲁棒/对抗 RL (min-max, adversarial disturbance, RARL)
M4 隐式适应：特权学习/教师-学生/历史编码 (RMA-style latent)
M5 元学习与快速在线适应 (meta-RL, MAML, in-context/recurrent adaptation)
M6 显式状态/参数估计网络 (concurrent estimator, explicit dynamics params)
M7 真机训练/微调/持续学习 (real-world RL, fine-tuning, lifelong)
M8 学习+模型基控制 (MPC/WBC hybrids, residual RL, model-guided)
M9 安全与约束 (safe RL, constraints, safety filters, recovery/fallback policies, reset-free)
M10 不确定性与 OOD 检测 (epistemic uncertainty, ensembles, OOD detection)
M11 跌倒恢复与恢复技能 (fall recovery, stand-up, push recovery skills)
M12 执行器故障/损伤容错 (actuator failure, damage adaptation)
M13 运动先验/模仿学习 (motion priors, AMP, reference motions)
M14 世界模型/基于模型的 RL (learned dynamics models)
M15 基础模型/大模型 (foundation models, LLM/VLM/VLA, large pretrained policies)
M16 轮足混合运动 (hybrid wheeled-legged locomotion)
M17 感知运动 (perceptive locomotion, terrain perception, exteroception)
Limitations:
L1 sim-to-real 差距未闭合（尤其执行器、接触、延迟）
L2 域随机化过于保守或范围靠人工
L3 分布外 OOD 泛化差/不能外推到没见过的情况
L4 样本效率低/真机数据贵
L5 缺乏安全或稳定性保证
L6 评测与基准不统一，难以比较
L7 奖励/课程设计靠人工
L8 部署中的在线适应、非平稳变化、持续学习不成熟
L9 真机试错风险：硬件损坏、故障、需要人复位
L10 不知道自己的估计/适应是否可信（不确定性量化）
L11 多技能整合（含恢复技能接回正常运动）
L12 轮足混合运动研究不足
L13 可解释性/黑箱
L14 仿真本身的局限（接触、软地形、计算）

## Card template (write to D:/LYY/Graduation_Project/04_research/survey_tree/cards/<year>_<shortname>.CN.md)

# <year>｜<English title>
- 作者与单位：
- 出处与状态：（正式发表 / 录用 / 预印本；卷期页或 DOI）
- 链接：arXiv + 正式版
- 全文获取：已读全文（arXiv PDF vN，共 X 页） / 仅摘要
- 覆盖范围：（一两句话：覆盖什么，不覆盖什么；是否专门讲足式）
- 本卡读法：（哪些章节精读，哪些略读）

## 1. 这篇综述怎么给方法分类
（用它自己的分类，列出章节号；再说明这些类别对应我们的哪些 M 节点）

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（2–4 篇，[综述引用]） | 综述对它的评价（优点/缺点） |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |

## 5. 与上一篇综述相比（如果你知道上一篇是谁就写；不知道就写"由主编者补"）

## 6. 对我们领域的空白说明
（这篇综述对 M10/M11/M12/M16、L9/L10 等节点完全没提或只一笔带过的，逐条写"未提及"或"只提一句：…"并给位置）

## 7. 可信度标注
（哪些内容来自全文，哪些来自摘要/他处；有没有拿不准的地方）

When finished, reply with: card path(s), and a compact list of every node ID you used with one-line evidence each (this list will be used to build the tree), plus any NEW ids.
