# 实验平台与服务器资料

平台说明独立于具体论文维护，供调研、实验设计和部署共同引用。

| 内容 | 入口 | 适合什么时候看 |
|---|---|---|
| **服务器操作入门**：登录、看进度、看显卡、启动和停止训练 | [server_guide.CN.md](server_guide.CN.md) | 第一次用服务器前 |
| Go2-W 机械结构、电机、关节、传感器及 SDK | [go2w.CN.md](go2w.CN.md) | 准备实机实验、迁移 Go2-W 时 |
| Go2-W（及历史上 UR7e）的观测、控制接口与迁移约束（11-22 双平台阶段，历史） | [interfaces.CN.md](interfaces.CN.md) | 设计观测和动作时 |
| 服务器图形界面连接 | [vnc.md](vnc.md) | 需要看仿真画面时 |
| **可视化仿真上手**：自己看、手动关电机/加扰动 | [visual_sim_guide.CN.md](visual_sim_guide.CN.md) | 想自己动手测试时 |
| 自学课程（仿真器到 GRAM 到评估） | [../course/00_overview.CN.md](../course/00_overview.CN.md) | 系统学习时 |

`assets/` 保存 Go2-W 原始图片与关节示意图。

服务器硬件与已有环境的盘点见 [05_experiments/server/inventory.CN.md](../../05_experiments/server/inventory.CN.md)。硬件说明中的公开参数需与当前设备的实测配置区分；接口审查不代表已完成实机验证。
