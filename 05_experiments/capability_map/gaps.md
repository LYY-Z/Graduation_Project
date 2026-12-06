# gap 清单（自动生成，事实）

主角 K1（GRAM 原版）与 K2（robot_lab），对照 M0（原生 DR）。崩溃点 = 部署模式主指标（存活率；D1 为 10 秒直立比例）的**种子平均**第一次低于 0.9 / 0.5 的剂量；'>x' = 到最重剂量 x 仍未低于；括号 = 种子数和各种子自己的 <0.9 剂量。练故障等其他模型见 gaps_appendix.md。

| 轴 | 序列 | GRAM 原版 <0.9 / <0.5 | 原生 DR 对照 <0.9 / <0.5 |
|---|---|---|---|
| A1_dead_k | k_all | 1 / 2（1：1） | 1 / 2（1：1） |
| A2_weak_all | all_strength | 0.5 / 0.4（1：0.5） | 0.5 / 0.4（1：0.5） |
| B2_friction | friction_all | >0.03 / >0.03（1：>0.03） | 0.06 / >0.03（1：0.06） |
| B2_friction | friction_left | >0.03 / >0.03（1：>0.03） | 0.03 / >0.03（1：0.03） |
| B1_payload | payload_kg | 12 / 15（1：12） | 9 / 15（1：9） |
| B1_payload | payload_front | 12 / 12（1：12） | 6 / 12（1：6） |
| B1_payload | payload_rear | 12 / >12（1：12） | 12 / 12（1：12） |
| B1_payload | payload_left | 12 / >12（1：12） | 12 / 12（1：12） |
| B1_payload | payload_high | 12 / >12（1：12） | 12 / >12（1：12） |
| C1_push | push_fore_mps | 4.0 / >4.0（1：4.0） | 3.0 / 4.0（1：3.0） |
| C1_push | push_aft_mps | 4.0 / >4.0（1：4.0） | 3.0 / 4.0（1：3.0） |
| C1_push | push_lat_mps | 3.0 / 4.0（1：3.0） | 2.0 / 3.0（1：2.0） |
| C1_push | push_yaw_radps | 6 / >10（1：6） | 6 / >10（1：6） |
| D1_recovery | roll_deg | 60 / 60（1：60） | 60 / 60（1：60） |
| D1_recovery | pitch_deg | 60 / 90（1：60） | 60 / 60（1：60） |
| D1_recovery | drop_m | >1.0 / >1.0（1：>1.0） | >1.0 / >1.0（1：>1.0） |
| D1_recovery | init_vx_mps | 4.0 / 4.0（1：4.0） | 4.0 / 4.0（1：4.0） |
| A1_dead_struct | k_wheels | 2 / >4（1：2） | 1 / 3（1：1） |
| A1_dead_struct | k_legs | 1 / 2（1：1） | 1 / 1（1：1） |
| A2_weak_one | one_strength | 0.2 / >0.05（1：0.2） | 0.2 / >0.05（1：0.2） |
| A1_dead_more | k_all_on300 | 1 / 2（1：1） | 1 / 2（1：1） |
| A3_hardlock | lock_all | 2 / >6（1：2） | 1 / >6（1：1） |
| A3_hardlock | lock_hip | 2 / >4（1：2） | 1 / 4（1：1） |
| A3_hardlock | lock_thigh | >4 / >4（1：>4） | 4 / >4（1：4） |
| A3_hardlock | lock_calf | 2 / >4（1：2） | 2 / >4（1：2） |
| A3_hardlock | lock_wheel | 1 / >4（1：1） | 1 / 4（1：1） |
| A4_control | delay_steps | 2 / 3（1：2） | 2 / 3（1：2） |
| A4_control | kp_low | 0.5 / 0.25（1：0.5） | 0.5 / 0.25（1：0.5） |
| A4_control | kp_high | >2.0 / >2.0（1：>2.0） | >2.0 / >2.0（1：>2.0） |
| A4_control | kd_low | >0.25 / >0.25（1：>0.25） | >0.25 / >0.25（1：>0.25） |
| A4_control | kd_high | >4.0 / >4.0（1：>4.0） | >4.0 / >4.0（1：>4.0） |
| A4_control | torque_limit | 0.5 / 0.35（1：0.5） | 0.5 / 0.5（1：0.5） |
| A4_control | action_noise | 2.0 / 2.0（1：2.0） | 2.0 / 2.0（1：2.0） |
| A4_control | obs_noise_x | 10 / 20（1：10） | 5 / 10（1：5） |
| A4_control | gbias_roll_deg | 20 / >30（1：20） | 20 / >30（1：20） |
| A4_control | gbias_pitch_deg | >20 / >20（1：>20） | >20 / >20（1：>20） |
| A4_control | encoder_rad | 0.5 / >0.5（1：0.5） | 0.5 / >0.5（1：0.5） |
| B3_terrain | rough_cm | 12 / >12（1：12） | 8 / 12（1：8） |
| B3_terrain | slope_up_deg | 20 / 30（1：20） | 20 / 20（1：20） |
| B3_terrain | slope_down_deg | 20 / 30（1：20） | 12 / 20（1：12） |
| B3_terrain | stairs_up_m | 0.1 / 0.1（1：0.1） | 0.05 / 0.1（1：0.05） |
| B3_terrain | stairs_down_m | 0.1 / 0.1（1：0.1） | 0.05 / 0.1（1：0.05） |
| B3_terrain | obstacle_m | 0.1 / 0.15（1：0.1） | 0.1 / 0.15（1：0.1） |
| C2_force | force_fore_N | 60 / >80（1：60） | 40 / 60（1：40） |
| C2_force | force_lat_N | 40 / 60（1：40） | 20 / 40（1：20） |
| C2_force | force_down_N | 100 / 150（1：100） | 100 / 150（1：100） |
| C2_force | force_up_N | 100 / 150（1：100） | 100 / 100（1：100） |
| C3_torque | torque_x_Nm | 20 / >20（1：20） | 10 / 20（1：10） |
| C3_torque | torque_y_Nm | >20 / >20（1：>20） | 20 / >20（1：20） |
| C3_torque | torque_z_Nm | 20 / >20（1：20） | 20 / >20（1：20） |
| E_command | cmd_vx | >2.0 / >2.0（1：>2.0） | >2.0 / >2.0（1：>2.0） |
| E_command | cmd_vy | >2.0 / >2.0（1：>2.0） | 2.0 / >2.0（1：2.0） |
| E_command | cmd_wz | 1.0 / 2.0（1：1.0） | 2.0 / 3.0（1：2.0） |
| F_combo | k_x_friction0.3 | 1 / 2（1：1） | 1 / 1（1：1） |
| F_combo | k_x_friction0.1 | 1 / 1（1：1） | 1 / 1（1：1） |
| F_combo | k1_x_payload_kg | 6 / 6（1：6） | 6 / 6（1：6） |
| F_combo | k1_x_push_lat_mps | 1.0 / 2.0（1：1.0） | 1.0 / 1.0（1：1.0） |
| F_combo | k1_x_push_fore_mps | 1.0 / >2.0（1：1.0） | 1.0 / 2.0（1：1.0） |
| G6_random_search | search | 1 / >4（1：1） | 1 / 1（1：1） |

## K1 在自己的崩溃点处：部署 → 教师（种子平均；只有教师信息真实的轴才算上限）

| 轴 | 序列 | 教师信息真实？ | @<0.9：剂量 部署 → 教师（差） | @<0.5：剂量 部署 → 教师（差） | 种子数 |
|---|---|---|---|---|---|
| A1_dead_k | k_all | 是 | 1: 0.64 → 0.63（-0.00） | 2: 0.31 → 0.30（-0.00） | 1 |
| A2_weak_all | all_strength | 是 | 0.5: 0.77 → 0.84（+0.07） | 0.4: 0.33 → 0.40（+0.07） | 1 |
| B1_payload | payload_kg | 是 | 12: 0.79 → 0.83（+0.04） | 15: 0.43 → 0.50（+0.07） | 1 |
| B1_payload | payload_front | 否 | 12: 0.19 → 0.24（+0.05） | 12: 0.19 → 0.24（+0.05） | 1 |
| B1_payload | payload_rear | 否 | 12: 0.65 → 0.67（+0.01） | — | 1 |
| B1_payload | payload_left | 否 | 12: 0.50 → 0.58（+0.08） | — | 1 |
| B1_payload | payload_high | 否 | 12: 0.77 → 0.80（+0.03） | — | 1 |
| C1_push | push_fore_mps | 否 | 4.0: 0.61 → 0.60（-0.01） | — | 1 |
| C1_push | push_aft_mps | 否 | 4.0: 0.71 → 0.66（-0.06） | — | 1 |
| C1_push | push_lat_mps | 否 | 3.0: 0.66 → 0.66（-0.00） | 4.0: 0.25 → 0.24（-0.00） | 1 |
| C1_push | push_yaw_radps | 否 | 6: 0.84 → 0.84（+0.00） | — | 1 |
| D1_recovery | roll_deg | 否 | 60: 0.49 → 0.49（+0.01） | 60: 0.49 → 0.49（+0.01） | 1 |
| D1_recovery | pitch_deg | 否 | 60: 0.68 → 0.54（-0.15） | 90: 0.04 → 0.09（+0.05） | 1 |
| D1_recovery | init_vx_mps | 否 | 4.0: 0.23 → 0.19（-0.04） | 4.0: 0.23 → 0.19（-0.04） | 1 |
| A1_dead_struct | k_wheels | 是 | 2: 0.77 → 0.69（-0.08） | — | 1 |
| A1_dead_struct | k_legs | 是 | 1: 0.54 → 0.56（+0.01） | 2: 0.19 → 0.22（+0.03） | 1 |
| A2_weak_one | one_strength | 是 | 0.2: 0.88 → 0.87（-0.01） | — | 1 |
| A1_dead_more | k_all_on300 | 是 | 1: 0.70 → 0.70（+0.00） | 2: 0.36 → 0.37（+0.01） | 1 |
| A3_hardlock | lock_all | 否 | 2: 0.84 → 0.84（-0.01） | — | 1 |
| A3_hardlock | lock_hip | 否 | 2: 0.76 → 0.78（+0.02） | — | 1 |
| A3_hardlock | lock_calf | 否 | 2: 0.88 → 0.83（-0.05） | — | 1 |
| A3_hardlock | lock_wheel | 否 | 1: 0.84 → 0.84（+0.00） | — | 1 |
| A4_control | delay_steps | 否 | 2: 0.86 → 0.87（+0.01） | 3: 0.26 → 0.30（+0.04） | 1 |
| A4_control | kp_low | 否 | 0.5: 0.71 → 0.54（-0.17） | 0.25: 0.03 → 0.04（+0.02） | 1 |
| A4_control | torque_limit | 否 | 0.5: 0.73 → 0.65（-0.08） | 0.35: 0.05 → 0.04（-0.01） | 1 |
| A4_control | action_noise | 否 | 2.0: 0.44 → 0.27（-0.17） | 2.0: 0.44 → 0.27（-0.17） | 1 |
| A4_control | obs_noise_x | 否 | 10: 0.56 → 0.36（-0.19） | 20: 0.00 → 0.00（+0.00） | 1 |
| A4_control | gbias_roll_deg | 否 | 20: 0.70 → 0.65（-0.05） | — | 1 |
| A4_control | encoder_rad | 否 | 0.5: 0.80 → 0.76（-0.04） | — | 1 |
| B3_terrain | rough_cm | 否 | 12: 0.64 → 0.51（-0.13） | — | 1 |
| B3_terrain | slope_up_deg | 否 | 20: 0.63 → 0.56（-0.07） | 30: 0.43 → 0.36（-0.06） | 1 |
| B3_terrain | slope_down_deg | 否 | 20: 0.78 → 0.76（-0.02） | 30: 0.02 → 0.04（+0.01） | 1 |
| B3_terrain | stairs_up_m | 否 | 0.1: 0.49 → 0.47（-0.02） | 0.1: 0.49 → 0.47（-0.02） | 1 |
| B3_terrain | stairs_down_m | 否 | 0.1: 0.37 → 0.32（-0.05） | 0.1: 0.37 → 0.32（-0.05） | 1 |
| B3_terrain | obstacle_m | 否 | 0.1: 0.67 → 0.62（-0.05） | 0.15: 0.40 → 0.38（-0.02） | 1 |
| C2_force | force_fore_N | 否 | 60: 0.89 → 0.85（-0.03） | — | 1 |
| C2_force | force_lat_N | 否 | 40: 0.89 → 0.90（+0.02） | 60: 0.24 → 0.21（-0.03） | 1 |
| C2_force | force_down_N | 否 | 100: 0.84 → 0.73（-0.11） | 150: 0.34 → 0.25（-0.09） | 1 |
| C2_force | force_up_N | 否 | 100: 0.89 → 0.80（-0.09） | 150: 0.07 → 0.04（-0.03） | 1 |
| C3_torque | torque_x_Nm | 否 | 20: 0.58 → 0.36（-0.22） | — | 1 |
| C3_torque | torque_z_Nm | 否 | 20: 0.82 → 0.82（-0.00） | — | 1 |
| E_command | cmd_wz | 否 | 1.0: 0.81 → 0.99（+0.18） | 2.0: 0.35 → 0.60（+0.25） | 1 |
| F_combo | k_x_friction0.3 | 否 | 1: 0.52 → 0.54（+0.02） | 2: 0.25 → 0.26（+0.01） | 1 |
| F_combo | k_x_friction0.1 | 否 | 1: 0.48 → 0.50（+0.02） | 1: 0.48 → 0.50（+0.02） | 1 |
| F_combo | k1_x_payload_kg | 否 | 6: 0.46 → 0.47（+0.00） | 6: 0.46 → 0.47（+0.00） | 1 |
| F_combo | k1_x_push_lat_mps | 否 | 1.0: 0.63 → 0.62（-0.01） | 2.0: 0.49 → 0.49（+0.01） | 1 |
| F_combo | k1_x_push_fore_mps | 否 | 1.0: 0.62 → 0.62（+0.00） | — | 1 |
| G6_random_search | search | 否 | 1: 0.63 → 0.63（+0.00） | — | 1 |

## 主角与对照的差别：在 K1 第一次低于 0.9 的剂量处（没有低于则取最重剂量；部署，种子平均）

| 轴 | 序列 | 剂量 | GRAM 原版 | 原生 DR 对照 | K1 − K2粗糙 | K1 − M0 | K2粗糙 − M0 |
|---|---|---|---|---|---|---|---|
| A1_dead_k | k_all | 1 | 0.64 | 0.53 | — | +0.11 | — |
| A2_weak_all | all_strength | 0.5 | 0.77 | 0.85 | — | -0.08 | — |
| B2_friction | friction_all | 0.03 | 0.99 | 0.82 | — | +0.17 | — |
| B2_friction | friction_left | 0.03 | 0.90 | 0.80 | — | +0.10 | — |
| B1_payload | payload_kg | 12 | 0.79 | 0.62 | — | +0.16 | — |
| B1_payload | payload_front | 12 | 0.19 | 0.02 | — | +0.17 | — |
| B1_payload | payload_rear | 12 | 0.65 | 0.50 | — | +0.16 | — |
| B1_payload | payload_left | 12 | 0.50 | 0.45 | — | +0.06 | — |
| B1_payload | payload_high | 12 | 0.77 | 0.55 | — | +0.22 | — |
| C1_push | push_fore_mps | 4.0 | 0.61 | 0.24 | — | +0.38 | — |
| C1_push | push_aft_mps | 4.0 | 0.71 | 0.22 | — | +0.50 | — |
| C1_push | push_lat_mps | 3.0 | 0.66 | 0.18 | — | +0.49 | — |
| C1_push | push_yaw_radps | 6 | 0.84 | 0.88 | — | -0.04 | — |
| D1_recovery | roll_deg | 60 | 0.49 | 0.01 | — | +0.47 | — |
| D1_recovery | pitch_deg | 60 | 0.68 | 0.49 | — | +0.19 | — |
| D1_recovery | drop_m | 1.0 | 0.99 | 0.97 | — | +0.02 | — |
| D1_recovery | init_vx_mps | 4.0 | 0.23 | 0.17 | — | +0.06 | — |
| A1_dead_struct | k_wheels | 2 | 0.77 | 0.61 | — | +0.16 | — |
| A1_dead_struct | k_legs | 1 | 0.54 | 0.43 | — | +0.11 | — |
| A2_weak_one | one_strength | 0.2 | 0.88 | 0.83 | — | +0.05 | — |
| A1_dead_more | k_all_on300 | 1 | 0.70 | 0.57 | — | +0.13 | — |
| A3_hardlock | lock_all | 2 | 0.84 | 0.73 | — | +0.11 | — |
| A3_hardlock | lock_hip | 2 | 0.76 | 0.68 | — | +0.08 | — |
| A3_hardlock | lock_thigh | 4 | 0.94 | 0.76 | — | +0.18 | — |
| A3_hardlock | lock_calf | 2 | 0.88 | 0.88 | — | -0.00 | — |
| A3_hardlock | lock_wheel | 1 | 0.84 | 0.74 | — | +0.09 | — |
| A4_control | delay_steps | 2 | 0.86 | 0.65 | — | +0.21 | — |
| A4_control | kp_low | 0.5 | 0.71 | 0.78 | — | -0.07 | — |
| A4_control | kp_high | 2.0 | 1.00 | 0.99 | — | +0.01 | — |
| A4_control | kd_low | 0.25 | 1.00 | 1.00 | — | +0.00 | — |
| A4_control | kd_high | 4.0 | 1.00 | 1.00 | — | +0.00 | — |
| A4_control | torque_limit | 0.5 | 0.73 | 0.49 | — | +0.23 | — |
| A4_control | action_noise | 2.0 | 0.44 | 0.10 | — | +0.34 | — |
| A4_control | obs_noise_x | 10 | 0.56 | 0.01 | — | +0.55 | — |
| A4_control | gbias_roll_deg | 20 | 0.70 | 0.70 | — | +0.01 | — |
| A4_control | gbias_pitch_deg | 20 | 1.00 | 0.94 | — | +0.05 | — |
| A4_control | encoder_rad | 0.5 | 0.80 | 0.65 | — | +0.15 | — |
| B3_terrain | rough_cm | 12 | 0.64 | 0.33 | — | +0.31 | — |
| B3_terrain | slope_up_deg | 20 | 0.63 | 0.44 | — | +0.19 | — |
| B3_terrain | slope_down_deg | 20 | 0.78 | 0.07 | — | +0.71 | — |
| B3_terrain | stairs_up_m | 0.1 | 0.49 | 0.39 | — | +0.11 | — |
| B3_terrain | stairs_down_m | 0.1 | 0.37 | 0.06 | — | +0.31 | — |
| B3_terrain | obstacle_m | 0.1 | 0.67 | 0.51 | — | +0.16 | — |
| C2_force | force_fore_N | 60 | 0.89 | 0.12 | — | +0.76 | — |
| C2_force | force_lat_N | 40 | 0.89 | 0.12 | — | +0.77 | — |
| C2_force | force_down_N | 100 | 0.84 | 0.71 | — | +0.13 | — |
| C2_force | force_up_N | 100 | 0.89 | 0.19 | — | +0.70 | — |
| C3_torque | torque_x_Nm | 20 | 0.58 | 0.28 | — | +0.31 | — |
| C3_torque | torque_y_Nm | 20 | 0.95 | 0.76 | — | +0.19 | — |
| C3_torque | torque_z_Nm | 20 | 0.82 | 0.53 | — | +0.30 | — |
| E_command | cmd_vx | 2.0 | 1.00 | 0.93 | — | +0.07 | — |
| E_command | cmd_vy | 2.0 | 0.98 | 0.65 | — | +0.34 | — |
| E_command | cmd_wz | 1.0 | 0.81 | 1.00 | — | -0.19 | — |
| F_combo | k_x_friction0.3 | 1 | 0.52 | 0.41 | — | +0.12 | — |
| F_combo | k_x_friction0.1 | 1 | 0.48 | 0.33 | — | +0.15 | — |
| F_combo | k1_x_payload_kg | 6 | 0.46 | 0.35 | — | +0.11 | — |
| F_combo | k1_x_push_lat_mps | 1.0 | 0.63 | 0.46 | — | +0.17 | — |
| F_combo | k1_x_push_fore_mps | 1.0 | 0.62 | 0.51 | — | +0.12 | — |
| G6_random_search | search | 1 | 0.63 | 0.48 | — | +0.15 | — |

## 排序（事实，自动生成）

**(1) K1 和 K2（粗糙或平地，取较好的那个）都低于 0.5 的最轻剂量**，按两者中较好的值从低到高（每个序列一行）：

| # | 轴 | 序列 | 剂量 | K1（种子） | K2 粗糙 | K2 平地 | M0 |
|---|---|---|---|---|---|---|---|
| — | 还没有 K1 和 K2 都测过的条件 | | | | | | |

**(2) K1 与 K2 粗糙差别最大的条件**（每个序列取 |差| 最大的剂量，前 20）：

| # | 轴 | 序列 | 剂量 | K1 | K2 粗糙 | 差 K1 − K2 |
|---|---|---|---|---|---|---|
| — | 还没有 K2 结果 | | | | | |

**(3) K1 教师 − 部署最大的条件**（只算教师信息真实的轴，全部剂量，前 15）：

| # | 轴 | 序列 | 剂量 | 部署 | 教师 | 差 | 种子数 |
|---|---|---|---|---|---|---|---|
| 1 | B1_payload | payload_kg | 15 | 0.43 | 0.50 | +0.07 | 1 |
| 2 | A2_weak_all | all_strength | 0.5 | 0.77 | 0.84 | +0.07 | 1 |
| 3 | A2_weak_all | all_strength | 0.4 | 0.33 | 0.40 | +0.07 | 1 |
| 4 | B1_payload | payload_kg | 12 | 0.79 | 0.83 | +0.04 | 1 |
| 5 | B1_payload | payload_kg | 20 | 0.07 | 0.10 | +0.03 | 1 |
| 6 | A1_dead_struct | k_legs | 2 | 0.19 | 0.22 | +0.03 | 1 |
| 7 | A1_dead_struct | k_legs | 3 | 0.05 | 0.07 | +0.02 | 1 |
| 8 | B1_payload | payload_kg | 9 | 0.96 | 0.97 | +0.01 | 1 |
| 9 | A1_dead_struct | k_legs | 1 | 0.54 | 0.56 | +0.01 | 1 |
| 10 | A2_weak_all | all_strength | 0.6 | 0.97 | 0.98 | +0.01 | 1 |
| 11 | A1_dead_struct | k_legs | 4 | 0.01 | 0.02 | +0.01 | 1 |
| 12 | A1_dead_more | k_all_on300 | 2 | 0.36 | 0.37 | +0.01 | 1 |
| 13 | A1_dead_k | k_all | 4 | 0.04 | 0.04 | +0.00 | 1 |
| 14 | A1_dead_more | k_all_on300 | 1 | 0.70 | 0.70 | +0.00 | 1 |
| 15 | A2_weak_one | one_strength | 0.3 | 0.94 | 0.94 | +0.00 | 1 |

**(4) 需要复查（自动筛）**：同一序列里更重的剂量比前一个高 0.15 以上（单个种子），或同一剂量各种子相差 0.3 以上：

| 模型 | 轴 | 序列 | 现象 |
|---|---|---|---|