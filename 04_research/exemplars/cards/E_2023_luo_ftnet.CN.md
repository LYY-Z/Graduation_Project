# E｜2023｜FT-Net: Learning Failure Recovery and Fault-Tolerant Locomotion for Quadruped Robots（**未获全文**）

- 作者与单位：Zeren Luo、Erdong Xiao、Peng Lu（Crossref 作者姓：Luo, Xiao, Lu；Crossref 基金字段含 General Research Fund 17204222 与 HKU-TCL 联合中心，推断单位为香港大学，**未从全文核实**）。
- 出处与状态：**已正式发表**——IEEE Robotics and Automation Letters 8(12): 8414–8421, 2023-12，DOI 10.1109/LRA.2023.3329766（Crossref 核到：题名、卷期页、作者、2023-12 出版；补充视频条目 10.1109/lra.2023.3329766/mm1 也在 Crossref）。
- 篇幅与格式：未能核实（RA-L 页码 8414–8421 即 8 页，是推断）。
- 全文获取与本卡读法：**未获全文，下面只根据题录与摘要，不含任何方法细节、实验设计或页码引文。**
- 已尝试的获取途径（均无合法开放全文）：
  1. Crossref API：只有题录与 IEEE 的 similarity-checking 链接（需订阅），无摘要字段；
  2. OpenAlex（open_access: is_oa=false，oa_status=closed，无 pdf_url，无任何仓储全文）；
  3. Semantic Scholar（openAccessPdf status=CLOSED）；
  4. Unpaywall（需个人邮箱，我没有使用，未查）；
  5. arXiv API 按标题检索：无该文预印本；
  6. 两次网页搜索（标题、作者+关键词）：只有图书馆目录 bib-bvb.de、Bohrium、AMiner 三个题录页，无作者主页、项目页、代码或视频链接；AMiner 页面抓取只得页面标题。
- 为什么选它：类 a——RA-L 上的"学习式容错/故障恢复"论文，用变高度倒立摆模型与支撑多边形引导，并实现"四足到三足"切换，是我们要对标的邻近工作。已改选 Liu 等的 "Saving the Limping" 作替代卡（见 `E_2023_liu_savinglimping.CN.md`）。

## 摘要能支持的信息（来自图书馆目录页检索结果，**不是 PDF 原文，措辞可能与出版版有出入**）
- 事实：方法是基于无模型强化学习的容错控制管线 FT-Net，由"variable-height inverted pendulum model"和支撑多边形引导；能应对部分与完全电机故障；用神经网络"适配器"隐式识别故障，不需要定位故障位置；单一策略在电机完全失效后由四足行走切换为三足行走；声称仿真与实机实验均验证恢复行为，并可在动态任务与不同地形上执行。
- 检索摘要中的一句："Unlike conventional FT control methods that need to pinpoint the failed location, our controller identifies the fault implicitly with a neural network-based adaptor."（来源：bib-bvb.de 目录记录经搜索工具返回，**无页码，未对照 PDF**）。

## 其余各节
- 1–12 节（gap 陈述、形式化、方程、理论、实验设计、图表、骨架、局限、写作）：**未读全文，不填**。
- 判断（仅基于题名与摘要）：题名里的 "Failure Recovery"（摔倒后恢复）+ "Fault-Tolerant Locomotion" 两件事合在一篇；创新点在"以物理模型（VHIP+支撑多边形）引导 RL"，与 Kim（掩码）和 Liu（锁关节）走不同路线。若要精读，需要通过学校 IEEE Xplore 订阅获取，或向作者索取。
