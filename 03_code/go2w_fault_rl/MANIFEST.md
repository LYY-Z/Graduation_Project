# MANIFEST：本包全部文件的来源与校验值

- 第一次取回：2026-12-22 19:03–19:10（服务器时间）。第二次取回：2026-12-24 12:40 之后（服务器时间），全部训练、评测和读数已结束；更新了核对报告 2.3 节的 8 个过期文件和读点任务行，补入 3.2 节的缺失文件、读数前置文件、环境包列表和机器人 URDF。两次都逐文件核对服务器 md5 与本机所得一致（命令输出类除外）。
- "来源"一列是服务器工作区（`gram_innov/`）内的相对路径，或毕业设计仓库内的相对路径（来源类型为"本仓库"）；`gen/...` 表示该文件是服务器上只读命令的输出（如 `git diff`、落盘配置的复制、日志开头的截取），服务器上没有同名文件。
- "原始 md5"：来源文件脱敏前的 md5。"本机 md5"：本包内文件的 md5。两者相同表示逐字节一致；不同表示做了脱敏替换，"改动"列写明处数与占位符类型，规则见 `docs/SANITIZATION.md`。除"改动"列写明的以外没有其他改动。
- 用 `tools/desanitize.py --check` 可把脱敏还原并核对"原始 md5"；用 `tools/check_package.py` 核对"本机 md5"与文件清单。
- 运行验证（`docs/VERIFY_PLAN.md`）：**尚未执行**。

统计：共 309 个文件（不含本文件），其中服务器文件 227 个、服务器命令输出 39 个、本仓库已有文件 13 个、本包新写 30 个。有脱敏替换的文件 107 个，共 886 处：`/path/to/ws` 767 处，`gram_py311_env` 57 处，`SERVER_USER` 26 处，`SERVER_HOST` 24 处，`/path/to/datadisk` 6 处，`/path/to/home_ws` 5 处，`/path/to/home` 1 处。

体积（字节）：(根目录) 51565，assets 37566，configs 1518617，docs 103250，scripts 692944，src 1791319，tools 5735，upstream 1064544；合计 5265540。

| 路径 | 来源 | 来源类型 | 原始 md5 | 本机 md5 | 类别 | 改动 |
|---|---|---|---|---|---|---|
| `.gitattributes` | — | 本包新写 | — | 44cff964353dae24d10ff1790e12dadb | 整理时新写的说明、配置或工具 | — |
| `LICENSE` | — | 本包新写 | — | a6f3b7a456185a40d6568a5f8586d327 | 整理时新写的说明、配置或工具 | — |
| `README.md` | — | 本包新写 | — | 5481fa83619f9702d1a0f5ab5605616c | 整理时新写的说明、配置或工具 | — |
| `THIRD_PARTY.md` | — | 本包新写 | — | e9d43bd650719f80c99adaeaac88820a | 整理时新写的说明、配置或工具 | — |
| `THIRD_PARTY_NOTICES.md` | — | 本包新写 | — | f837b9af456cfbd56b986f05d9b609c7 | 整理时新写的说明、配置或工具 | — |
| `VERIFY_REPORT_2026-12-23.md` | — | 本包新写 | — | 65e01ec83b9e2479f6258e0c990bb54d | 补齐之前的核对报告，原样保留 | — |
| `assets/go2w_description/LICENSE.robot_lab` | robot_lab v2.3.2 根目录的 `LICENSE` | 服务器文件 | 502df4552c3fa604cef12536f0615721 | 502df4552c3fa604cef12536f0615721 | 第三方文件（许可证见 THIRD_PARTY_NOTICES.md） | 无（逐字节一致） |
| `assets/go2w_description/urdf/go2w_description.urdf` | robot_lab v2.3.2 的 `source/robot_lab/data/Robots/unitree/go2w_description/urdf/` | 服务器文件 | 30b2b6733f264b26b954849867742558 | 30b2b6733f264b26b954849867742558 | 第三方文件（许可证见 THIRD_PARTY_NOTICES.md） | 无（逐字节一致） |
| `configs/asset_urdf_to_usd_config.yaml` | `assets/go2w_usd/config.yaml` | 服务器文件 | 59a9b5155536acca2f9d9b03cec85930 | 2082f1cf1195ad6a8ec5ceab72c4c011 | 配置与运行记录 | 脱敏替换 2 处：`/path/to/ws`×2 |
| `configs/environment/train_env_packages.txt` | gen/train_env_packages.txt（训练环境 site-packages 中 dist-info 目录名的列表） | 服务器只读命令的输出 | 409b4a1c65d2cf93c1c0f1c24c60e626 | 409b4a1c65d2cf93c1c0f1c24c60e626 | 配置与运行记录 | 无（逐字节一致） |
| `configs/eval/b4_mirror_collision_classes.txt` | `tmp/g35/b4_patch/mirror_collision_classes.txt` | 服务器文件 | cc061ca34c2badb5b5a23c3ac9c2e393 | cc061ca34c2badb5b5a23c3ac9c2e393 | 配置与运行记录 | 无（逐字节一致） |
| `configs/eval/b4_phase2_jobs.txt` | `tmp/g35/b4_patch/b4_phase2_draft_jobs.txt` | 服务器文件 | e3a6f534d1f790e74af87bb6bb36a934 | a472bd088c7535d6f87073a9c4c5294e | 配置与运行记录 | 脱敏替换 140 处：`/path/to/ws`×140 |
| `configs/eval/ca_jobs_g1_template.txt` | `scripts/cmap/ca_jobs_g1_template.txt` | 服务器文件 | 7aa062506cfdd959265512d04663a095 | 7aa062506cfdd959265512d04663a095 | 配置与运行记录 | 无（逐字节一致） |
| `configs/eval/checkpoint_registry.tsv` | `tmp/g35/readout/KEY_REGISTRY.tsv` | 服务器文件 | 0f40e1663ecdee9b111a4db20659dd57 | d5706b122630ac679771e38fdad43bfc | 配置与运行记录 | 脱敏替换 80 处：`/path/to/ws`×80 |
| `configs/eval/cm_models.txt` | `scripts/cmap/cm_models.txt` | 服务器文件 | 03545fd95a5b1983689c7e177157099f | 03545fd95a5b1983689c7e177157099f | 配置与运行记录 | 无（逐字节一致） |
| `configs/eval/evalq_jobs_snapshot.txt` | `tmp/g35/evalq/jobs.txt` | 服务器文件 | cb403d47fd5f5f20fd9996d66c0d4bf2 | 152bb81fb992d0bdd6e6ce427e224623 | 配置与运行记录 | 脱敏替换 301 处：`/path/to/ws`×301 |
| `configs/eval/readpoint_jobs_R18_snapshot.txt` | `gen/ca_jobs_d1c.R18_lines.txt` | 服务器只读命令的输出 | 0c264723d6131d784a3494c0720ad074 | 0c264723d6131d784a3494c0720ad074 | 配置与运行记录 | 无（逐字节一致） |
| `configs/networks/leg_shared.env` | — | 本包新写 | — | 7d7f314e49045263d5374d9d240216a4 | 整理时新写的说明、配置或工具 | — |
| `configs/networks/mirror.env` | — | 本包新写 | — | e3e22da63ee8746ea822dcba9928c2cd | 整理时新写的说明、配置或工具 | — |
| `configs/networks/mirror_fair.env` | — | 本包新写 | — | 69d684d18e878e89463cfd068166f66f | 整理时新写的说明、配置或工具 | — |
| `configs/networks/no_indicator.env` | — | 本包新写 | — | 4be4e53bcbc8b194882c5a6cd1f17d60 | 整理时新写的说明、配置或工具 | — |
| `configs/networks/unaligned.env` | — | 本包新写 | — | 02a5d244e96700dbd5d8cf852a9aaf08 | 整理时新写的说明、配置或工具 | — |
| `configs/networks/whole_body.env` | — | 本包新写 | — | c73a186d2c1c529a2271e1fd25e75f12 | 整理时新写的说明、配置或工具 | — |
| `configs/readout_inputs/DRIFT_CHECK.txt` | `tmp/g35/DRIFT_CHECK.txt` | 服务器文件 | f7dbd8059cedf4974b561a58d816f6df | f7dbd8059cedf4974b561a58d816f6df | 配置与运行记录 | 无（逐字节一致） |
| `configs/readout_inputs/M2_REPORT.txt` | `tmp/g35/b4_patch/M2_REPORT.txt` | 服务器文件 | 2ebc7c0a50c7bd3a907248b3b35fcac0 | 2ebc7c0a50c7bd3a907248b3b35fcac0 | 配置与运行记录 | 无（逐字节一致） |
| `configs/readout_inputs/MANUAL_ITEMS.txt` | `tmp/g35/readout/MANUAL_ITEMS.txt` | 服务器文件 | 814c685f4f6309f049c726426baf0f4c | 814c685f4f6309f049c726426baf0f4c | 配置与运行记录 | 无（逐字节一致） |
| `configs/readout_inputs/P2_FINAL_REPORT.txt` | `tmp/g35/b4_patch/P2_FINAL_REPORT.txt` | 服务器文件 | 33d97b5eb38e2033bf110f404e6d0b34 | 06eeb4a3971b277b51c929ea575896cc | 配置与运行记录 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `configs/readout_inputs/RULES_FROZEN.txt` | `tmp/g35/RULES_FROZEN.txt` | 服务器文件 | f5a96abd8f3dc0a8a10ded8f9487abad | f5a96abd8f3dc0a8a10ded8f9487abad | 配置与运行记录 | 无（逐字节一致） |
| `configs/readout_inputs/VALIDITY_LOG.txt` | `tmp/g35/VALIDITY_LOG.txt` | 服务器文件 | 1bc3b9e7f67cedcaf8a4cb9b0db17176 | 1bc3b9e7f67cedcaf8a4cb9b0db17176 | 配置与运行记录 | 无（逐字节一致） |
| `configs/run_samples/agent_a1_s1.yaml` | `gen/params/a1_s1_agent.yaml` | 服务器只读命令的输出 | dde492d0f0240a0f12a396b4b59c6396 | dde492d0f0240a0f12a396b4b59c6396 | 配置与运行记录 | 无（逐字节一致） |
| `configs/run_samples/agent_lsc_s1.yaml` | `gen/params/lsc_s1_agent.yaml` | 服务器只读命令的输出 | 94f6a24dbf739c6d22c88983289d63e1 | 94f6a24dbf739c6d22c88983289d63e1 | 配置与运行记录 | 无（逐字节一致） |
| `configs/run_samples/agent_lscfix_s1.yaml` | `gen/params/lscfix_s1_agent.yaml` | 服务器只读命令的输出 | 478aadff33320dac9441d9772073cc6e | 478aadff33320dac9441d9772073cc6e | 配置与运行记录 | 无（逐字节一致） |
| `configs/run_samples/agent_lscnobit_s1.yaml` | `gen/params/lscnobit_s1_agent.yaml` | 服务器只读命令的输出 | b566786fbd19d7ad3f98197cca4ca16b | b566786fbd19d7ad3f98197cca4ca16b | 配置与运行记录 | 无（逐字节一致） |
| `configs/run_samples/agent_msym_s1.yaml` | `gen/params/msym_s1_agent.yaml` | 服务器只读命令的输出 | 12da5aadf34ff91ff21fdfbd0592c1e2 | 12da5aadf34ff91ff21fdfbd0592c1e2 | 配置与运行记录 | 无（逐字节一致） |
| `configs/run_samples/agent_phc23_s1.yaml` | `gen/params/phc23_s1_agent.yaml` | 服务器只读命令的输出 | cb18b8e57b88d7855434d26af972ff93 | cb18b8e57b88d7855434d26af972ff93 | 配置与运行记录 | 无（逐字节一致） |
| `configs/run_samples/agent_phc_s1.yaml` | `gen/params/phc_s1_agent.yaml` | 服务器只读命令的输出 | 65c008c72545c5c9d37cc67c97310f77 | 65c008c72545c5c9d37cc67c97310f77 | 配置与运行记录 | 无（逐字节一致） |
| `configs/run_samples/env.yaml` | `gen/params/phc_s1_env.yaml` | 服务器只读命令的输出 | 0f3853956ade2d0072f00fdc9ec6aa45 | 7aedf45f5b930db69cd67928259b453e | 配置与运行记录 | 脱敏替换 2 处：`/path/to/ws`×2 |
| `configs/run_samples/launch_headers/go2w_r18a1_s1.head.txt` | `gen/loghead/go2w_r18a1_s1.head.txt` | 服务器只读命令的输出 | 7faed1169223469334fa2ebba69bf3cd | f625098d3c974610af88e233d50e0c24 | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18a1_s2.head.txt` | `gen/loghead/go2w_r18a1_s2.head.txt` | 服务器只读命令的输出 | b639b72a43a0f9a4b9e53531ab711244 | ee4bba97006af8da15b47c323afe1260 | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18a1_s3.head.txt` | `gen/loghead/go2w_r18a1_s3.head.txt` | 服务器只读命令的输出 | d7919fd094b97441af0fc8ccfef97403 | 55d8f4d6a79c54dca47498ea7e0d1f89 | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18lsc_s1.head.txt` | `gen/loghead/go2w_r18lsc_s1.head.txt` | 服务器只读命令的输出 | b095fcc92182f7c2e72d08dfad498583 | 2f2590a77bdff2dac42d9f005b635c3f | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18lsc_s2.head.txt` | `gen/loghead/go2w_r18lsc_s2.head.txt` | 服务器只读命令的输出 | f7b0361a967401e188711ec09237168a | a5baf77ac3b0857582c9cced8607d016 | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18lsc_s3.head.txt` | `gen/loghead/go2w_r18lsc_s3.head.txt` | 服务器只读命令的输出 | 649adcf71982d48609a87d9b92a0ef05 | 6ccc845fb155c545088ec9576c5f6d6b | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18lsc_s4.head.txt` | `gen/loghead/go2w_r18lsc_s4.head.txt` | 服务器只读命令的输出 | cf2ab7e49b9063b2622cd33466065082 | 4f4db20bba1267fe67df9f2f35b2b429 | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18lscfix_s1.head.txt` | `gen/loghead/go2w_r18lscfix_s1.head.txt` | 服务器只读命令的输出 | 1203c095159359d9b724b5c8d66bd669 | b1ba7d2f97c8c785f2262a8b78488504 | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18lscfix_s2.head.txt` | `gen/loghead/go2w_r18lscfix_s2.head.txt` | 服务器只读命令的输出 | 76c14ef92511cf37d5b37cc5df007e6b | 2470389b90e4241c829c3a35cbd35619 | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18lscfix_s3.head.txt` | `gen/loghead/go2w_r18lscfix_s3.head.txt` | 服务器只读命令的输出 | a41b42d78556209f2a080194a3cdb4ad | b9f930503fc0acde8cc56766b58bae4e | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18lsckp_s1.head.txt` | `gen/loghead/go2w_r18lsckp_s1.head.txt` | 服务器只读命令的输出 | fb1113de727fb2c888628c9d0ec18676 | 20dff1440d5913d06fae53f4b7a694fe | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18lscnobit_s1.head.txt` | `gen/loghead/go2w_r18lscnobit_s1.head.txt` | 服务器只读命令的输出 | 353a420ccd4750a71134241d9cda4515 | df5c454c309febb64ec6363421ee9264 | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18lscnobit_s2.head.txt` | `gen/loghead/go2w_r18lscnobit_s2.head.txt` | 服务器只读命令的输出 | 1a94655c930217bca7a4cbc2cd9f20eb | b73cfd717711a5a2209ce1e66b9fd82a | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18msym23_s1.head.txt` | `gen/loghead/go2w_r18msym23_s1.head.txt` | 服务器只读命令的输出 | 8ec0a85ccbe8d6a090764127748aaf46 | 5cf8345d27801b942ab0f475183863bd | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18msym_s1.head.txt` | `gen/loghead/go2w_r18msym_s1.head.txt` | 服务器只读命令的输出 | 5af9117b32b62dbffd7692449f8895c5 | e2337494c8eb9b05b5aa146a1c84733a | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18msym_s2.head.txt` | `gen/loghead/go2w_r18msym_s2.head.txt` | 服务器只读命令的输出 | e09e35a3276e503e6053c85dda873516 | ea6797763ef6bb685fe574bc37e08429 | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18msym_s3.head.txt` | `gen/loghead/go2w_r18msym_s3.head.txt` | 服务器只读命令的输出 | 663ac1239b97611d75a3c79d4c7e0b9c | 67b2f6d36db87c1aed91b795be0cd2ec | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18msym_s4.head.txt` | `gen/loghead/go2w_r18msym_s4.head.txt` | 服务器只读命令的输出 | cf18a101ac75239525c453e46610f607 | ce105df087cb549c9d45c50263d135f0 | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18phc23_s1.head.txt` | `gen/loghead/go2w_r18phc23_s1.head.txt` | 服务器只读命令的输出 | 0f980f487832c16462ed9f9975f79b03 | 3379943f9fcedf38aca722ff631df31e | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18phc_s1.head.txt` | `gen/loghead/go2w_r18phc_s1.head.txt` | 服务器只读命令的输出 | dc17d9276510165b58f2de547e19acad | 7dee3771d96d9c804e5f1180283adc07 | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18phc_s2.head.txt` | `gen/loghead/go2w_r18phc_s2.head.txt` | 服务器只读命令的输出 | b3da715c4bf03f0a77cd7f0198d81c9d | faa58e4b60b8c61195b6b9d10fb43bfc | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18phc_s3.head.txt` | `gen/loghead/go2w_r18phc_s3.head.txt` | 服务器只读命令的输出 | cec89b6d1206a86158b526d9fc057185 | 5515175e453bc836e7c746b4be136a5e | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18phc_s4.head.txt` | `gen/loghead/go2w_r18phc_s4.head.txt` | 服务器只读命令的输出 | 03776e78644893e88cbdc8bcca7207fe | 2c58669b8fe087e16597f98f9da7ddf2 | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/run_samples/launch_headers/go2w_r18phc_s5.head.txt` | `gen/loghead/go2w_r18phc_s5.head.txt` | 服务器只读命令的输出 | 0812fb7ca6cdc429cd3fd4bce6760959 | 221b6b40f8bbf00a2e88fde2740e44ea | 配置与运行记录 | 脱敏替换 7 处：`/path/to/ws`×5，`gram_py311_env`×1，`SERVER_HOST`×1 |
| `configs/train_args.txt` | `tmp/pp_args.txt` | 服务器文件 | da2f91e01abadfb98fd022edab28b061 | da2f91e01abadfb98fd022edab28b061 | 配置与运行记录 | 无（逐字节一致） |
| `configs/train_queue.txt` | `tmp/g35/queue.txt` | 服务器文件 | 73032fc8a4d98f4252d0e408c727fc61 | 73032fc8a4d98f4252d0e408c727fc61 | 配置与运行记录 | 无（逐字节一致） |
| `docs/CODE_TREES.md` | — | 本包新写 | — | add902f2c88b9324b7ed6240953656d6 | 整理时新写的说明、配置或工具 | — |
| `docs/REPRODUCE.md` | — | 本包新写 | — | 5cc5f3e1fba43ae26e120661b3d38fb8 | 整理时新写的说明、配置或工具 | — |
| `docs/RESULTS_MAP.md` | — | 本包新写 | — | 32bb64f750229ac7706e3ff60eb44cd1 | 整理时新写的说明、配置或工具 | — |
| `docs/SANITIZATION.md` | — | 本包新写 | — | 1aa40b01213f6e9a557e23cfe70ddc2f | 整理时新写的说明、配置或工具 | — |
| `docs/SWITCHES.md` | — | 本包新写 | — | 83939562dbb59c7b917631f3efaacc0b | 整理时新写的说明、配置或工具 | — |
| `docs/VERIFY_PLAN.md` | — | 本包新写 | — | b7fb150dfe39d48901ccd1a611c6eac9 | 整理时新写的说明、配置或工具 | — |
| `docs/as_run_notes/A1_HOWTO_LAUNCH.txt` | `tmp/g35/a1/HOWTO_LAUNCH.txt` | 服务器文件 | 37908b4cd803bbc1934665aef381da70 | 750991eb8ec7d579bf150408974ef1c7 | 服务器说明文档 | 脱敏替换 4 处：`/path/to/ws`×4 |
| `docs/as_run_notes/B4_COPYTREE_PY_MD5.txt` | `tmp/g35/b4_patch/COPYTREE_PY_MD5.txt` | 服务器文件 | 959c89799aa77fe1a1a1deb766c087e0 | 959c89799aa77fe1a1a1deb766c087e0 | 服务器说明文档 | 无（逐字节一致） |
| `docs/as_run_notes/B4_MD5SUMS.txt` | `tmp/g35/b4_patch/MD5SUMS.txt` | 服务器文件 | 9137df81a58b92b5cb14e5abe3c8227e | 9137df81a58b92b5cb14e5abe3c8227e | 服务器说明文档 | 无（逐字节一致） |
| `docs/as_run_notes/B4_README_PATCH.md` | `tmp/g35/b4_patch/README_B4_PATCH.md` | 服务器文件 | cd5945f4b1d03d6706e2fa3d9fc01432 | 1541492986e743b4d3ea07a08b6158fc | 服务器说明文档 | 脱敏替换 4 处：`/path/to/ws`×3，`SERVER_USER`×1 |
| `docs/as_run_notes/PRELAUNCH_g35.txt` | `tmp/g35/PRELAUNCH.txt` | 服务器文件 | f66fb256c9e5ed23c7a9c27764e0d7d8 | 07096ffd0e9cb671b0af84a4d504ec2c | 服务器说明文档 | 脱敏替换 2 处：`/path/to/datadisk`×1，`SERVER_USER`×1 |
| `docs/detector_facts.md` | — | 本包新写 | — | f6da6142f672bd8552505d01daa3bde4 | 整理时新写的说明、配置或工具 | — |
| `scripts/evaluate/README.md` | — | 本包新写 | — | fb6123741af15bf49879fcb1998834f5 | 整理时新写的说明、配置或工具 | — |
| `scripts/evaluate/autoadd.py` | `tmp/g35/evalq/autoadd.py` | 服务器文件 | e1d2f435beeb9c48afd4736d5436efc2 | f4a832fad80c1307b283e88ab855c8ed | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/evaluate/b7_build.sh` | `tmp/g35/b7_build.sh` | 服务器文件 | 11bc650f5bec90c2618a9a4726e664d5 | 647a7aecbd0e32dfd94f6c2a4d9a93d9 | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/evaluate/b7_build_valid.sh` | `tmp/g35/b7_build_valid.sh` | 服务器文件 | 34b4a8cb6951e99fe5ebf50a3620c955 | 54bea5871b2c43810ec2f528c9efb29a | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/evaluate/b7_gen.py` | `tmp/g35/b7_gen.py` | 服务器文件 | fc3c7bbcc3df0c34aa1d4bef7f0ff249 | c3acfd776aa5c0a27134c1a306c32bb4 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/evaluate/ca_worker.sh` | `scripts/cmap/ca_worker.sh` | 服务器文件 | 12f842112cab0b8955e614181eeeee90 | d5901412a65c654b5df297dfa545c8be | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/evaluate/cmp_npz.py` | `tmp/g35/evalq/cmp_npz.py` | 服务器文件 | 32ea2ede3117c62934b479beb4761dcf | 32ea2ede3117c62934b479beb4761dcf | 脚本 | 无（逐字节一致） |
| `scripts/evaluate/d1_worker.sh` | `scripts/cmap/d1_worker.sh` | 服务器文件 | 26bb096f6ef6d518cc8ede550ee6edae | c4c9040d14203a39a68c02d76c75a70b | 脚本 | 脱敏替换 6 处：`/path/to/ws`×2，`SERVER_USER`×1，`gram_py311_env`×3 |
| `scripts/evaluate/d1_worker2.sh` | `scripts/cmap/d1_worker2.sh` | 服务器文件 | bfa7d5cdab11ac505ed91c41be1c1c0a | 8e9a7ea119d9c1b94e332465508d8533 | 脚本 | 脱敏替换 6 处：`/path/to/ws`×2，`SERVER_USER`×1，`gram_py311_env`×3 |
| `scripts/evaluate/d3a_auto.sh` | `tmp/g35/d3a_auto.sh` | 服务器文件 | 212b505a30d1ff1af67655efe40839ab | 34a7f9540281ea30bc5b7acb3baaa782 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/evaluate/dead_diag.py` | `scripts/cmap/dead_diag.py` | 服务器文件 | 3751824edb2aa03ed8811aba4d689421 | 3751824edb2aa03ed8811aba4d689421 | 脚本 | 无（逐字节一致） |
| `scripts/evaluate/evalq.sh` | `tmp/g35/evalq/evalq.sh` | 服务器文件 | 12e8798ccd5313f442cf58eeec1c23f9 | 043d52e316bf2322ca9e5f6a23136034 | 脚本 | 脱敏替换 6 处：`/path/to/ws`×1，`SERVER_USER`×3，`gram_py311_env`×2 |
| `scripts/evaluate/evq_one.sh` | `tmp/g35/evalq/evq_one.sh` | 服务器文件 | e4577aca42bcdb88ccd753994d3e4aa7 | 61afbed415703ddeed36b1e51d58fb36 | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/evaluate/extract.py` | `tmp/g35/extract.py` | 服务器文件 | 037a76012ad43a68f4842ef27bfd6d8c | e091ada76b5ff0112ac4840871f0d24f | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/evaluate/g1_dev.py` | `scripts/cmap/g1_dev.py` | 服务器文件 | 7f8285488ad774035f4ae27560f77028 | 7f8285488ad774035f4ae27560f77028 | 脚本 | 无（逐字节一致） |
| `scripts/evaluate/gen_jobs.py` | `tmp/g35/evalq/gen/gen_jobs.py` | 服务器文件 | b2446d44fc3495d702545f410ead5b03 | b2446d44fc3495d702545f410ead5b03 | 脚本 | 无（逐字节一致） |
| `scripts/evaluate/p0_jobs.py` | `scripts/cmap/p0_jobs.py` | 服务器文件 | 9a4b7fb2d6f4f8ec0eeb219563477086 | 9a4b7fb2d6f4f8ec0eeb219563477086 | 脚本 | 无（逐字节一致） |
| `scripts/evaluate/p0_sets.py` | `scripts/cmap/p0_sets.py` | 服务器文件 | 060786e90ffb9f3f049297f86923474f | 060786e90ffb9f3f049297f86923474f | 脚本 | 无（逐字节一致） |
| `scripts/evaluate/p1b_jobs.py` | `scripts/cmap/p1b_jobs.py` | 服务器文件 | 8e7e849d90ea23c8d751b315b4793a27 | 8e7e849d90ea23c8d751b315b4793a27 | 脚本 | 无（逐字节一致） |
| `scripts/evaluate/ut_p0_sets.py` | `scripts/cmap/ut_p0_sets.py` | 服务器文件 | 1282b1ce8b76d855600aca2ae91920e3 | 1282b1ce8b76d855600aca2ae91920e3 | 脚本 | 无（逐字节一致） |
| `scripts/plot/README.md` | — | 本包新写 | — | bd859d7e25b6295feadd8e513ecb631d | 整理时新写的说明、配置或工具 | — |
| `scripts/plot/SOURCES.md` | `07_thesis/thesis_draft/figs/SOURCES.md` | 本仓库 | — | 0d970da5dc2bc527726aebce65a97dc1 | 说明 | 文件头加 3 行整理说明，本机路径替换 1 处；原文 md5 26673698ef360b7c437400c97ef169d4（不参与还原核对） |
| `scripts/plot/fig_data.json` | `07_thesis/thesis_draft/v5_filled_final/figs/fig_data.json` | 本仓库 | 20fc179913d5948c6f1758756e67b08f | 20fc179913d5948c6f1758756e67b08f | 配置与运行记录 | 无（逐字节一致） |
| `scripts/plot/make_ch345_figs.py` | `07_thesis/thesis_draft/figs/make_ch345_figs.py` | 本仓库 | 77579aeafd650b94685bcdb056e818d1 | 77579aeafd650b94685bcdb056e818d1 | 脚本 | 无（逐字节一致） |
| `scripts/queue_control/README.md` | — | 本包新写 | — | 7933656e5dd424da49e9d22945745e50 | 整理时新写的说明、配置或工具 | — |
| `scripts/queue_control/STATUS_ONEPAGE.sh` | `tmp/g35/STATUS_ONEPAGE.sh` | 服务器文件 | 6216f2d282bf2dcf0f4f02348faa0e9d | 040a33c67df48a7c7fc7d1dab5808403 | 脚本 | 脱敏替换 8 处：`/path/to/ws`×5，`/path/to/datadisk`×1，`SERVER_USER`×1，`gram_py311_env`×1 |
| `scripts/queue_control/bk30.sh` | `tmp/g35/bk30/bk30.sh` | 服务器文件 | 5b61fc33ff61bcb0dbeb00d7515aa3be | 36c2117bb502aba3d55e8da2ea0bfff9 | 脚本 | 脱敏替换 7 处：`/path/to/ws`×3，`/path/to/home_ws`×2，`/path/to/datadisk`×1，`gram_py311_env`×1 |
| `scripts/queue_control/bk35.sh` | `tmp/g35/bk35.sh` | 服务器文件 | 07beea387a19d7df632b229a392e15fd | c11bca0fcc75cc4d9cee5295fa6260c2 | 脚本 | 脱敏替换 4 处：`/path/to/ws`×1，`/path/to/home_ws`×2，`/path/to/datadisk`×1 |
| `scripts/queue_control/qctl.sh` | `tmp/g35/qctl.sh` | 服务器文件 | 55fb7d17552efe1a2f4c9468e83dac68 | 2087f5279f0339747674c1bc3bba3c70 | 脚本 | 脱敏替换 10 处：`/path/to/ws`×2，`SERVER_USER`×7，`gram_py311_env`×1 |
| `scripts/queue_control/subst.py` | `tmp/g35/subst.py` | 服务器文件 | 488a4f6ac54826ce6a7a4384dbf45ac2 | 6527b1cd6a769af0792754683fb7f349 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/queue_control/subst_test.sh` | `tmp/g35/subst_test.sh` | 服务器文件 | bbea222a39406c49785a509e8d91a9e7 | f602f247721c940b8364379a4f0f54a0 | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/queue_control/swcheck.py` | `tmp/g35/swcheck.py` | 服务器文件 | 7ba7ca4a9c5cdf660d834643976982d4 | cac2e8a5db5f7d0841cb43d5864636a5 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/queue_control/swcheck_test.sh` | `tmp/g35/swcheck_test.sh` | 服务器文件 | 1848793796fe642620af642ee9ac1dcd | af2bc016b3ccd48a443a1593d8d3a0e8 | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/queue_control/watchdog.py` | `tmp/g35/watchdog.py` | 服务器文件 | 80112f17405462fd429c79a48440537f | aa3812580a11f7e99ead6f05c0391a1e | 脚本 | 脱敏替换 5 处：`/path/to/ws`×2，`/path/to/home`×1，`/path/to/datadisk`×1，`gram_py311_env`×1 |
| `scripts/queue_control/watchdog_test.sh` | `tmp/g35/watchdog_test.sh` | 服务器文件 | def9511f20fc87790e1d0750c63e3169 | e740e135b03d44b892cb28c95a6f23c4 | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/readout/README.md` | — | 本包新写 | — | 3c01f8ecfa0b34b95bb27b39fc21e070 | 整理时新写的说明、配置或工具 | — |
| `scripts/readout/diag_phc_s3.py` | `tmp/g35/diag_phc_s3.py` | 服务器文件 | 75b5c1ec124a5031cb3a105a3bc53ad7 | 494f7ba29d91fed53549b429c31c0e78 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/readout/final_readout/indep_h1.py` | `tmp/g35/readout/indep_h1.py` | 服务器文件 | 05983c213b7d59c2cf44640985927ab7 | 7e9524e15d05d98291a030d2fa43e6af | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/readout/final_readout/indep_h1_full.py` | `tmp/g35/readout/indep_h1_full.py` | 服务器文件 | 4dd5fdf470c012098a240451f3f752bd | c286e49a62bb38065926e79b84ba4aa4 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/readout/final_readout/indep_h2.py` | `tmp/g35/readout/indep_h2.py` | 服务器文件 | 16143fd231f35358007ccf04fdbcdfda | 8775eac7fe6303c83a1919e02da7eb37 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/readout/final_readout/p2_final_watch.py` | `tmp/g35/readout/p2_final_watch.py` | 服务器文件 | 1a8331d30dfeb16b6175a6f920bfe722 | 2fe395a2dc03ef193ad31c85484a72eb | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/readout/final_readout/preunseal_check.py` | `tmp/g35/readout/preunseal_check.py` | 服务器文件 | ca038c06472f6d0dd387516e5d450028 | e7d0ffb788c5ed641fb6f354ba579a9c | 脚本 | 脱敏替换 2 处：`/path/to/home_ws`×1，`/path/to/datadisk`×1 |
| `scripts/readout/final_readout/rerun_watch.py` | `tmp/g35/readout/rerun_watch.py` | 服务器文件 | 373f3a9ffe703def1e3ca217514e224d | 373f3a9ffe703def1e3ca217514e224d | 脚本 | 无（逐字节一致） |
| `scripts/readout/final_readout/ro_lib.py` | `tmp/g35/readout/ro_lib.py` | 服务器文件 | fec2c49ef0249aea97afab8bd76d616c | 3893278bc5f726a3102230747868ced3 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/readout/final_readout/ro_readout.py` | `tmp/g35/readout/ro_readout.py` | 服务器文件 | b95678aeb408bd016cd3b355a985ad5a | b95678aeb408bd016cd3b355a985ad5a | 脚本 | 无（逐字节一致） |
| `scripts/readout/final_readout/ro_test.py` | `tmp/g35/readout/ro_test.py` | 服务器文件 | c8efb20449abbc43aea41655823a5fbc | c8efb20449abbc43aea41655823a5fbc | 脚本 | 无（逐字节一致） |
| `scripts/readout/final_readout/ro_verify.py` | `tmp/g35/readout/ro_verify.py` | 服务器文件 | 49216f23ef3676d10b6b1bdc5f6e2063 | 49216f23ef3676d10b6b1bdc5f6e2063 | 脚本 | 无（逐字节一致） |
| `scripts/readout/final_readout/run_readout.sh` | `tmp/g35/readout/run_readout.sh` | 服务器文件 | e209a7971865c0591f0694b589ca026d | eee097df5a838e8268e73f1775eabdae | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/readout/final_readout/test_out/keys.py` | `tmp/g35/readout/test_out/keys.py` | 服务器文件 | cce25ed054ef86b24b2d21396f6ac3b3 | cce25ed054ef86b24b2d21396f6ac3b3 | 脚本 | 无（逐字节一致） |
| `scripts/readout/g29_read.py` | `scripts/cmap/g29_read.py` | 服务器文件 | 62850b6e077fd07e8af133056d2d4a5d | 62850b6e077fd07e8af133056d2d4a5d | 脚本 | 无（逐字节一致） |
| `scripts/readout/p0_metric.py` | `scripts/cmap/p0_metric.py` | 服务器文件 | 313dadf302cb76d32ef62e82df8164c5 | 313dadf302cb76d32ef62e82df8164c5 | 脚本 | 无（逐字节一致） |
| `scripts/readout/ut_validity_health.py` | `tmp/g35/validity/ut_validity_health.py` | 服务器文件 | 0190313c3704e73f6a112df8169aa8f3 | c8fbd4b4e1e2a5bdb1292a3ad90d50c0 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/readout/validity.py` | `tmp/g35/validity/validity.py` | 服务器文件 | ab42113f68359feb55f785ad8748bb04 | c4cb842373b826f74c3ea84d73c7f323 | 脚本 | 脱敏替换 2 处：`/path/to/ws`×2 |
| `scripts/readout/vloop.sh` | `tmp/g35/validity/vloop.sh` | 服务器文件 | 2283c1b628fcca56747fb222faf8aa7e | df27ba8b79ef0a724fcabfe5aade5fd3 | 脚本 | 脱敏替换 4 处：`/path/to/ws`×3，`gram_py311_env`×1 |
| `scripts/sim2sim/README.md` | — | 本包新写 | — | c194919825305cc26535cd46f2c667c1 | 整理时新写的说明、配置或工具 | — |
| `scripts/sim2sim/analyze.py` | `sim2sim/code/analyze.py` | 服务器文件 | ab0ac00afb5333b417becca2bc430534 | ab0ac00afb5333b417becca2bc430534 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/build_model.py` | `05_experiments/sim2sim_mujoco_2026-12-22/build_model.py` | 本仓库 | e87e4de2335e7ccc0e25143befb6a71e | e87e4de2335e7ccc0e25143befb6a71e | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/check_blind.py` | `sim2sim/code/check_blind.py` | 服务器文件 | 54a45930b0aeda0d513ae818dd3c4f38 | 54a45930b0aeda0d513ae818dd3c4f38 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/check_interface.py` | `sim2sim/code/check_interface.py` | 服务器文件 | 4496ed774d1498d00763dfe1e686847a | 4496ed774d1498d00763dfe1e686847a | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/check_policy.py` | `sim2sim/code/check_policy.py` | 服务器文件 | 7939d551d3d0a15408cd26e6cc62dbe2 | 7939d551d3d0a15408cd26e6cc62dbe2 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/check_prerun.py` | `sim2sim/code/check_prerun.py` | 服务器文件 | f370c737a0f4d2ef97fd08efe99927bf | f370c737a0f4d2ef97fd08efe99927bf | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/dev_classes.txt` | `sim2sim/code/dev_classes.txt` | 服务器文件 | 1b0b5ae210de657128e59e06ef075d26 | 1b0b5ae210de657128e59e06ef075d26 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/isaac_h1.json` | `05_experiments/sim2sim_mujoco_2026-12-22/isaac_h1.json` | 本仓库 | a2003f725a1de0c3aad400a9e8484235 | a2003f725a1de0c3aad400a9e8484235 | 配置与运行记录 | 无（逐字节一致） |
| `scripts/sim2sim/model/go2w_train.xml` | `sim2sim/code/model/go2w_train.xml` | 服务器文件 | ef47e057dda0a46c722d5073ffe26cf1 | ef47e057dda0a46c722d5073ffe26cf1 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/models.json` | `sim2sim/code/models.json` | 服务器文件 | 6a03072ced711bd254422d9e5081242e | 6a03072ced711bd254422d9e5081242e | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/policy.py` | `sim2sim/code/policy.py` | 服务器文件 | e12213ec469d1464a4ae041a3a418bee | e12213ec469d1464a4ae041a3a418bee | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/record_episode.py` | `05_experiments/sim2sim_mujoco_2026-12-22/record_episode.py` | 本仓库 | 1aa4cc3d8dcd5b7a9133a18999a46097 | 1aa4cc3d8dcd5b7a9133a18999a46097 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/render.py` | `05_experiments/sim2sim_mujoco_2026-12-22/render.py` | 本仓库 | 9cf42c572f9f866199457d354c65be67 | 9cf42c572f9f866199457d354c65be67 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/render_video.py` | `05_experiments/sim2sim_mujoco_2026-12-22/render_video.py` | 本仓库 | 10603fa8f2531aa872e8b9ff6322e287 | 10603fa8f2531aa872e8b9ff6322e287 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/run_eval.py` | `sim2sim/code/run_eval.py` | 服务器文件 | b3013b2f4cb6b8a03e592a7aea8629cb | b3013b2f4cb6b8a03e592a7aea8629cb | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/run_formal.py` | `sim2sim/code/run_formal.py` | 服务器文件 | 3d4d0fe54d7bd6eecec12da1ed2802f8 | 3d4d0fe54d7bd6eecec12da1ed2802f8 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/run_healthy.sh` | `05_experiments/sim2sim_mujoco_2026-12-22/run_healthy.sh` | 本仓库 | 848dbf8b743d059b82ec2e22f4433d21 | 848dbf8b743d059b82ec2e22f4433d21 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/server/ckspeed.sh` | `sim2sim/ckspeed.sh` | 服务器文件 | 7a4815ec26b5ca16a22b4676a0be0895 | d83748f372578a70d5d1ab0ab73f8028 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/sim2sim/server/dump_usd.py` | `05_experiments/sim2sim_mujoco_2026-12-22/server/dump_usd.py` | 本仓库 | 82323af7c4a6a72a93eb2be115265097 | 82323af7c4a6a72a93eb2be115265097 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/server/export_ref.py` | `05_experiments/sim2sim_mujoco_2026-12-22/server/export_ref.py` | 本仓库 | 04e10408d17f6c631503704a7dba2908 | 04e10408d17f6c631503704a7dba2908 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/server/isaac_healthy.py` | `05_experiments/sim2sim_mujoco_2026-12-22/server/isaac_healthy.py` | 本仓库 | 8aae775590c06e24fad590b0bcdafe66 | 8aae775590c06e24fad590b0bcdafe66 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/server/server_start.sh` | `sim2sim/code/server/server_start.sh` | 服务器文件 | 2b9a2fc48227087bfb1b7c215d013e16 | 2b9a2fc48227087bfb1b7c215d013e16 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/server/server_status.sh` | `sim2sim/code/server/server_status.sh` | 服务器文件 | 3f903a32cdfa0f6339db836103255d69 | 3f903a32cdfa0f6339db836103255d69 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/server/server_stop.sh` | `sim2sim/code/server/server_stop.sh` | 服务器文件 | afce8703642fd8ad571c72555928556c | afce8703642fd8ad571c72555928556c | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/server/server_watch.sh` | `sim2sim/code/server/server_watch.sh` | 服务器文件 | c5d7f9809d51076e8b59736a9f410a61 | c5d7f9809d51076e8b59736a9f410a61 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/server/spd.sh` | `sim2sim/spd.sh` | 服务器文件 | 3c5a023da50d4e64486587936ef5d3e8 | 1c03549f6238178bd288ec8ad2442e7d | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/sim2sim/sim.py` | `sim2sim/code/sim.py` | 服务器文件 | 112e6f478c59cf25fe735b2265ac28d0 | 112e6f478c59cf25fe735b2265ac28d0 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/summarize.py` | `05_experiments/sim2sim_mujoco_2026-12-22/summarize.py` | 本仓库 | 89e7c171c2151c2dd1d925a13c6bbd75 | 89e7c171c2151c2dd1d925a13c6bbd75 | 脚本 | 无（逐字节一致） |
| `scripts/sim2sim/test_analyze.py` | `sim2sim/code/test_analyze.py` | 服务器文件 | f4ce4d55775d2d4150bf9eed6b925569 | f4ce4d55775d2d4150bf9eed6b925569 | 脚本 | 无（逐字节一致） |
| `scripts/tests/README.md` | — | 本包新写 | — | 7abcd33da94c7e71dafdb6ca8e9b5845 | 整理时新写的说明、配置或工具 | — |
| `scripts/tests/a1_fair_control/apply_a1.py` | `tmp/g35/a1/apply_a1.py` | 服务器文件 | 6ec0a0cbd4bb7945de4a87149107a2e4 | 6ec0a0cbd4bb7945de4a87149107a2e4 | 脚本 | 无（逐字节一致） |
| `scripts/tests/a1_fair_control/canary.sh` | `tmp/g35/a1/canary.sh` | 服务器文件 | 7a0f7e5f676f904e2a24e413998e6c94 | 23ec52e9c2eda5ba6e1beb0384fafe9c | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/tests/a1_fair_control/chain1.sh` | `tmp/g35/a1/chain1.sh` | 服务器文件 | 8008b1941ca06382ee314c25b254256c | b641ff699686222f95bc5e66b7f6289d | 脚本 | 脱敏替换 2 处：`/path/to/ws`×1，`SERVER_USER`×1 |
| `scripts/tests/a1_fair_control/deploy1.sh` | `tmp/g35/a1/deploy1.sh` | 服务器文件 | 7d27965e1a0df64de8d451933d38698f | fcecc6430aa80bb19fd2be571be99715 | 脚本 | 脱敏替换 2 处：`/path/to/ws`×1，`SERVER_USER`×1 |
| `scripts/tests/a1_fair_control/deploy2.sh` | `tmp/g35/a1/deploy2.sh` | 服务器文件 | b43417786eefe5e60bb19609626e2fd8 | 7080dbf3d835d2b55ec214f64620048f | 脚本 | 脱敏替换 3 处：`/path/to/ws`×1，`SERVER_USER`×2 |
| `scripts/tests/a1_fair_control/eval14.sh` | `tmp/g35/a1/eval14.sh` | 服务器文件 | 63eb22002181e9918778a17739647837 | 1c09c816f37080ebcf72f99f38a7f584 | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/tests/a1_fair_control/eval_smoke.sh` | `tmp/g35/a1/eval_smoke.sh` | 服务器文件 | 21333c420883471be65be73be2c5cce0 | 4b0e8edb0930e3db63b58d33359ffe8b | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/tests/a1_fair_control/evl.sh` | `tmp/g35/a1/evl.sh` | 服务器文件 | eb9121679a229aab4cf13fdff696ea92 | b180bf6d748c5c66397922e5121a14f1 | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/tests/a1_fair_control/jcmp.py` | `tmp/g35/a1/jcmp.py` | 服务器文件 | ad80d3e8fbb669e167d9aa54e9ade4ae | ad80d3e8fbb669e167d9aa54e9ade4ae | 脚本 | 无（逐字节一致） |
| `scripts/tests/a1_fair_control/jdiff.py` | `tmp/g35/a1/jdiff.py` | 服务器文件 | bed5192d7dc09fd87bde8ad100fc6d0f | bed5192d7dc09fd87bde8ad100fc6d0f | 脚本 | 无（逐字节一致） |
| `scripts/tests/a1_fair_control/mk_qctl.py` | `tmp/g35/a1/mk_qctl.py` | 服务器文件 | e830a38d089062dfc425c27875ebaab3 | e830a38d089062dfc425c27875ebaab3 | 脚本 | 无（逐字节一致） |
| `scripts/tests/a1_fair_control/qctl_a1.sh` | `tmp/g35/a1/qctl_a1.sh` | 服务器文件 | 55fb7d17552efe1a2f4c9468e83dac68 | 2087f5279f0339747674c1bc3bba3c70 | 脚本 | 脱敏替换 10 处：`/path/to/ws`×2，`SERVER_USER`×7，`gram_py311_env`×1 |
| `scripts/tests/a1_fair_control/reapply.sh` | `tmp/g35/a1/reapply.sh` | 服务器文件 | 8816692b404ce03f1f7825ec6fabf962 | 5f704b34b55583e7c90169e64e722353 | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/tests/a1_fair_control/smoke_train.sh` | `tmp/g35/a1/smoke_train.sh` | 服务器文件 | 707018f370680fa5853a876efc148e0c | 04891aa7643b0062319e324cd7e216d0 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/tests/a1_fair_control/smoke_train60.sh` | `tmp/g35/a1/smoke_train60.sh` | 服务器文件 | f698932755401b999ae8a148cb8859dc | 5619fdb7f854746f7b7829ba973a3385 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/tests/a1_fair_control/unit/run_all_ut.sh` | `code/gram_a1_tests/run_all_ut.sh` | 服务器文件 | 9cf50dcc7a8e39cab3e1d613f954cef8 | a240277c74e4f5930ed4860e28fda39d | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/tests/a1_fair_control/unit/u1_run.sh` | `code/gram_a1_tests/u1_run.sh` | 服务器文件 | 4dba2a23ad5887e95220469aedbc1382 | 0bf55eca9505449d0b32585832251fbd | 脚本 | 脱敏替换 4 处：`/path/to/ws`×3，`gram_py311_env`×1 |
| `scripts/tests/a1_fair_control/unit/ut_a1.py` | `code/gram_a1_tests/ut_a1.py` | 服务器文件 | 3f4e69c2a624b42d90b7d40138a2bf5a | 3f4e69c2a624b42d90b7d40138a2bf5a | 脚本 | 无（逐字节一致） |
| `scripts/tests/a1_fair_control/unit/ut_ckpt.py` | `code/gram_a1_tests/ut_ckpt.py` | 服务器文件 | 7d1d076fd3e66337f7903dc0a4187a92 | 8e7e18338716fd27c47e27059fc8aab5 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/tests/a1_fair_control/unit/ut_ckpt2.py` | `code/gram_a1_tests/ut_ckpt2.py` | 服务器文件 | 86f47abd9bca097b9ac5a7ae77ff8e73 | 05319f12b970d7e7f6b108fb7774ad76 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/tests/a1_fair_control/unit/ut_cmp.py` | `code/gram_a1_tests/ut_cmp.py` | 服务器文件 | d5641055f9ea93cac8206f2164cf23df | d5641055f9ea93cac8206f2164cf23df | 脚本 | 无（逐字节一致） |
| `scripts/tests/a1_fair_control/unit/ut_common.py` | `code/gram_a1_tests/ut_common.py` | 服务器文件 | 7efe51d56ce714194df55dedc6c5f6ec | 7efe51d56ce714194df55dedc6c5f6ec | 脚本 | 无（逐字节一致） |
| `scripts/tests/a1_fair_control/unit/ut_dump.py` | `code/gram_a1_tests/ut_dump.py` | 服务器文件 | f40cab21d295668ebec42798f8629f11 | f40cab21d295668ebec42798f8629f11 | 脚本 | 无（逐字节一致） |
| `scripts/tests/b4_flag_error/m1_check.py` | `tmp/g35/b4_patch/m1_check.py` | 服务器文件 | 99490d3ef72df195a2fdf054885346da | 313f5af97d48f51e076920fdd95c2a57 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/tests/b4_flag_error/m1d2_check.py` | `tmp/g35/b4_patch/m1d2_check.py` | 服务器文件 | dcf47e2352aebb9ce416464d20a820c8 | 33852b77e6fd3dd4100857aed86ab448 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/tests/b4_flag_error/m2_check.py` | `tmp/g35/b4_patch/m2_check.py` | 服务器文件 | 3ea3f109ad2e4cae050e8b658c27eed6 | fa2fa7b3b6df002694c56da143265a16 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/tests/b4_flag_error/p2_auto.py` | `tmp/g35/b4_patch/p2_auto.py` | 服务器文件 | e577aa387a9f2bd2c6f7c1e71c7c2b6b | 973f9d1e6861c6248c93a32371e0d226 | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/tests/b4_flag_error/patch_b4flags.py` | `tmp/g35/b4_patch/patch_b4flags.py` | 服务器文件 | 3915e740efdabe9cb347fbc868e7a708 | 3915e740efdabe9cb347fbc868e7a708 | 脚本 | 无（逐字节一致） |
| `scripts/tests/b4_flag_error/ut_b4flags.py` | `tmp/g35/b4_patch/ut_b4flags.py` | 服务器文件 | 1a390cf73dbac9e80dd10e4f53e4e7d8 | c0bb82ccda491ef38a2842f74bfb8ef6 | 脚本 | 脱敏替换 2 处：`/path/to/ws`×2 |
| `scripts/tests/ut_mavgdep.py` | `scripts/cmap/ut_mavgdep.py` | 服务器文件 | e9ee50dbd08822036a1d2d67419cee07 | e9ee50dbd08822036a1d2d67419cee07 | 脚本 | 无（逐字节一致） |
| `scripts/train/README.md` | — | 本包新写 | — | e97d1ec68b729cf88fdfa84ef2fb6657 | 整理时新写的说明、配置或工具 | — |
| `scripts/train/drift_cmp.py` | `tmp/g35/drift_cmp.py` | 服务器文件 | f4cfc0eb4db5b710fcc730fce7ae6d9f | f6e6f6c2321956396a97caa5da79f39b | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/train/drift_launch.sh` | `tmp/g35/drift_launch.sh` | 服务器文件 | 23fa36b8fb8a3a53662e006cd7956cb1 | 6e9b0354eca75a63dee1ab9cd3cf6bd5 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/train/run_wfam.sh` | `scripts/run_wfam.sh` | 服务器文件 | 66fef5e688e0a04f6b96bf9f03683789 | 57ef77bf3b8405c014b3161ba74996aa | 脚本 | 脱敏替换 4 处：`/path/to/ws`×3，`gram_py311_env`×1 |
| `scripts/train/run_wfam_c.sh` | `scripts/run_wfam_c.sh` | 服务器文件 | 7d6d216cec9d648c1b23e6c2960a74b2 | 6bb3c2805d15355bf602319a5cd37631 | 脚本 | 脱敏替换 4 处：`/path/to/ws`×3，`gram_py311_env`×1 |
| `scripts/train/smoke_nobit.sh` | `tmp/g35/smoke_nobit.sh` | 服务器文件 | 7aa74c0cb83a211d7394eb634b598424 | e584504f28091eac3c6d47e80e805801 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/video/README.md` | — | 本包新写 | — | 8cd2f83653a97b96235c4ec8b194c278 | 整理时新写的说明、配置或工具 | — |
| `scripts/video/film.py` | `tmp/g35/video/film.py` | 服务器文件 | 906944055fa716c77c475546dd12ae0f | 906944055fa716c77c475546dd12ae0f | 脚本 | 无（逐字节一致） |
| `scripts/video/paircheck.py` | `tmp/g35/video/paircheck.py` | 服务器文件 | 4c3928b315b2968ac5e5c405c4a0e515 | 4c3928b315b2968ac5e5c405c4a0e515 | 脚本 | 无（逐字节一致） |
| `scripts/video/patch_tree.py` | `tmp/g35/video/patch_tree.py` | 服务器文件 | fcd28b834e7d413146a2ef59d003acd0 | fcd28b834e7d413146a2ef59d003acd0 | 脚本 | 无（逐字节一致） |
| `scripts/video/perclass.py` | `tmp/g35/video/perclass.py` | 服务器文件 | 5168db2555449f4f15e2dd6447fc4378 | c035b44096ebe74f05958ea66f58b701 | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `scripts/video/run_all.sh` | `tmp/g35/video/run_all.sh` | 服务器文件 | 295a6ef44cedac756c09f365b79f0774 | d536ff188c22b1e2eddd31233f51c725 | 脚本 | 脱敏替换 3 处：`/path/to/ws`×2，`gram_py311_env`×1 |
| `scripts/video/select_classes.py` | `tmp/g35/video/select_classes.py` | 服务器文件 | c10d7a73d77aa736c9b25f811a61ba2d | c10d7a73d77aa736c9b25f811a61ba2d | 脚本 | 无（逐字节一致） |
| `scripts/video/showcase.py` | `tmp/g35/video/showcase.py` | 服务器文件 | 8a55b9ebfd25cf6254c49d976c309eaa | 8a55b9ebfd25cf6254c49d976c309eaa | 脚本 | 无（逐字节一致） |
| `scripts/video/vid_hooks.py` | `tmp/g35/video/vid_hooks.py` | 服务器文件 | 07cb2a1ad6813629b8c80c2116de5e17 | 07cb2a1ad6813629b8c80c2116de5e17 | 脚本 | 无（逐字节一致） |
| `scripts/video/vidpipe.py` | `tmp/g35/video/vidpipe.py` | 服务器文件 | 265bd9f2edf894053e6d8a271dc957d0 | 4f7eaa4a1b1c3743edbbe6b8b956fd0a | 脚本 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `src/eval_tree/source/__init__.py` | `code/gram_w/source/__init__.py` | 服务器文件 | 8c377dc6e4b858fe89e990c5875bebbe | 8c377dc6e4b858fe89e990c5875bebbe | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/algs/__init__.py` | `code/gram_w/source/algs/__init__.py` | 服务器文件 | 745c850aea46ba912afa6765042f2180 | 745c850aea46ba912afa6765042f2180 | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/algs/gram/__init__.py` | `code/gram_w/source/algs/gram/__init__.py` | 服务器文件 | 2587273c1af84ec80086bed62c66970b | 2587273c1af84ec80086bed62c66970b | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/algs/gram/gram_actor_critic.py` | `code/gram_w/source/algs/gram/gram_actor_critic.py` | 服务器文件 | 7430f4116655e1983f51180b6b8ab8c5 | 7430f4116655e1983f51180b6b8ab8c5 | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/algs/gram/gram_adversary.py` | `code/gram_w/source/algs/gram/gram_adversary.py` | 服务器文件 | 4bd2b3a963fc5a8dd2de4f2f7a26843a | 4bd2b3a963fc5a8dd2de4f2f7a26843a | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/algs/gram/gram_on_policy_runner.py` | `code/gram_w/source/algs/gram/gram_on_policy_runner.py` | 服务器文件 | c21f05f0153625c366d32242f741430b | c21f05f0153625c366d32242f741430b | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/algs/gram/gram_ppo.py` | `code/gram_w/source/algs/gram/gram_ppo.py` | 服务器文件 | 1fba1724c806e179854a56b1cae2228c | 1fba1724c806e179854a56b1cae2228c | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/algs/gram/gram_rollout_storage.py` | `code/gram_w/source/algs/gram/gram_rollout_storage.py` | 服务器文件 | 7a5eb4148a81739992a34391b02172f7 | 7a5eb4148a81739992a34391b02172f7 | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/algs/gram/legshare.py` | `code/gram_w/source/algs/gram/legshare.py` | 服务器文件 | b866b1172f056538ecf16efbab3d9125 | b866b1172f056538ecf16efbab3d9125 | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/algs/gram/rjf.py` | `code/gram_w/source/algs/gram/rjf.py` | 服务器文件 | 2ffd277159e488b6466bdab72a5e2558 | 2ffd277159e488b6466bdab72a5e2558 | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/ca_eval.py` | `code/gram_w/source/ca_eval.py` | 服务器文件 | c2db88e00a99d625d5baf1c97b4b1519 | 02e486708fc8b1b38a5fabac96a2d64b | 新文件（未跟踪）；入口导入范围内 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `src/eval_tree/source/ca_eval_moe.py` | `code/gram_w/source/ca_eval_moe.py` | 服务器文件 | 7eaa90827b8c8adf47bb71d0cb0cc455 | 57a3375c109c7cd41557f9e745858518 | 新文件（未跟踪）；入口导入范围外 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `src/eval_tree/source/ca_eval_orig1211.py` | `code/gram_w/source/ca_eval_orig1211.py` | 服务器文件 | cd8c8835d7eccfd6b6d14bb26749c8d8 | 4b241c1e95f5ec3fcce801916e65d6c5 | 新文件（未跟踪）；入口导入范围外 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `src/eval_tree/source/ca_eval_vid.py` | `code/gram_w/source/ca_eval_vid.py` | 服务器文件 | 37ef02c54f6b20f4020f7c84e87e1999 | fd9d426de482908935d3be0f6399bb1b | 新文件（未跟踪）；入口导入范围外 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `src/eval_tree/source/collect_enc.py` | `code/gram_w/source/collect_enc.py` | 服务器文件 | 77e81f5ab80d14e2c120e69d0b6d609c | 77e81f5ab80d14e2c120e69d0b6d609c | 新文件（已提交）；入口导入范围外 | 无（逐字节一致） |
| `src/eval_tree/source/collect_hist.py` | `code/gram_w/source/collect_hist.py` | 服务器文件 | c1049cadcf1ebe6710059e6b9f7609d2 | c1049cadcf1ebe6710059e6b9f7609d2 | 新文件（已提交）；入口导入范围外 | 无（逐字节一致） |
| `src/eval_tree/source/collect_trans.py` | `code/gram_w/source/collect_trans.py` | 服务器文件 | e15a027a89ae27cc5eaa199aaa3d94d4 | e15a027a89ae27cc5eaa199aaa3d94d4 | 新文件（已提交）；入口导入范围外 | 无（逐字节一致） |
| `src/eval_tree/source/compat/__init__.py` | `code/gram_w/source/compat/__init__.py` | 服务器文件 | 9aed746a6800ed2eb52de33c23074d87 | 9aed746a6800ed2eb52de33c23074d87 | 新文件（已提交）；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/compat/io.py` | `code/gram_w/source/compat/io.py` | 服务器文件 | d68341f32b00b46465dd969bc94de796 | d68341f32b00b46465dd969bc94de796 | 新文件（已提交）；入口导入范围外 | 无（逐字节一致） |
| `src/eval_tree/source/compat/rsl_rl_vecenv_v1.py` | `code/gram_w/source/compat/rsl_rl_vecenv_v1.py` | 服务器文件 | 6eabec8937ec24346c67290b9aabaa4e | 6eabec8937ec24346c67290b9aabaa4e | 新文件（已提交）；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/compat/runner_config.py` | `code/gram_w/source/compat/runner_config.py` | 服务器文件 | 43e3279f883acc10d6cac6801d8def41 | 43e3279f883acc10d6cac6801d8def41 | 新文件（已提交）；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/det_rule.py` | `code/gram_w/source/det_rule.py` | 服务器文件 | 2c6aec79bc2d4db656d32f4795a4f9d4 | 2c6aec79bc2d4db656d32f4795a4f9d4 | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/envs/__init__.py` | `code/gram_w/source/envs/__init__.py` | 服务器文件 | 873bfec851a62f3cc4aeca1a33b8e7d7 | 873bfec851a62f3cc4aeca1a33b8e7d7 | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/envs/context_env_wrapper.py` | `code/gram_w/source/envs/context_env_wrapper.py` | 服务器文件 | 51a1a991ddb94afb0dbb19daadeab1fe | 51a1a991ddb94afb0dbb19daadeab1fe | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/envs/envs_utils.py` | `code/gram_w/source/envs/envs_utils.py` | 服务器文件 | 0faec7b7750ab42bff12c9206b26cb3d | 0faec7b7750ab42bff12c9206b26cb3d | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/envs/go2w_assets.py` | `code/gram_w/source/envs/go2w_assets.py` | 服务器文件 | cba3370fe2cdbec301e8321373f2076f | b7dc1a3496e647fc19f98ad9c83de94f | 新文件（已提交）；入口导入范围内 | 脱敏替换 2 处：`/path/to/ws`×2 |
| `src/eval_tree/source/envs/unitree_go2_cfg.py` | `code/gram_w/source/envs/unitree_go2_cfg.py` | 服务器文件 | 963e2821ea466dc428f088cffe150834 | 963e2821ea466dc428f088cffe150834 | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/envs/unitree_go2_custom_env.py` | `code/gram_w/source/envs/unitree_go2_custom_env.py` | 服务器文件 | f724474af33734e9565d8f1b81080e7a | f724474af33734e9565d8f1b81080e7a | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/eval.py` | `code/gram_w/source/eval.py` | 服务器文件 | b8c5aa1241fb99d3554bbd2d7b6f7e6f | b8c5aa1241fb99d3554bbd2d7b6f7e6f | 上游文件，已改；入口导入范围外 | 无（逐字节一致） |
| `src/eval_tree/source/launcher.py` | `code/gram_w/source/launcher.py` | 服务器文件 | 34acc488ea1287493a483f5f3ba46fa9 | 34acc488ea1287493a483f5f3ba46fa9 | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/p0_eval.py` | `code/gram_w/source/p0_eval.py` | 服务器文件 | d0f3acaf8a784655cd9b22ceb24e739f | d0f3acaf8a784655cd9b22ceb24e739f | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/screen_eval.py` | `code/gram_w/source/screen_eval.py` | 服务器文件 | 65661acf70924c6d835fce87a9cd3d55 | 65661acf70924c6d835fce87a9cd3d55 | 新文件（已提交）；入口导入范围外 | 无（逐字节一致） |
| `src/eval_tree/source/screen_eval_v2.py` | `code/gram_w/source/screen_eval_v2.py` | 服务器文件 | dcfd32ac1df0842d95ec5604f31b36cd | dcfd32ac1df0842d95ec5604f31b36cd | 新文件（已提交）；入口导入范围外 | 无（逐字节一致） |
| `src/eval_tree/source/train.py` | `code/gram_w/source/train.py` | 服务器文件 | e9083e6ddb2d662954a9c957134cc4c1 | e9083e6ddb2d662954a9c957134cc4c1 | 上游文件，已改；入口导入范围外 | 无（逐字节一致） |
| `src/eval_tree/source/utils/__init__.py` | `code/gram_w/source/utils/__init__.py` | 服务器文件 | 8c377dc6e4b858fe89e990c5875bebbe | 8c377dc6e4b858fe89e990c5875bebbe | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/utils/cli_utils.py` | `code/gram_w/source/utils/cli_utils.py` | 服务器文件 | c24963b3a752cfcc512f9504497e3d1b | c24963b3a752cfcc512f9504497e3d1b | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/utils/torch_utils.py` | `code/gram_w/source/utils/torch_utils.py` | 服务器文件 | b3d925e6b5135da08c65afe1762f9b3b | b3d925e6b5135da08c65afe1762f9b3b | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/eval_tree/source/w_eval.py` | `code/gram_w/source/w_eval.py` | 服务器文件 | 83dcedc21305cb0ccaca7e11fe8dd860 | 4d3d8e9d6ef7244f38c19a51ae606408 | 新文件（未跟踪）；入口导入范围外 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `src/eval_tree/source/w_play.py` | `code/gram_w/source/w_play.py` | 服务器文件 | 9254a0cb0f43f5c3ffb311afa6193e35 | 4b42072c22df876f8d35b7ca429e6091 | 新文件（未跟踪）；入口导入范围外 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `src/eval_tree/source/wrench_util.py` | `code/gram_w/source/wrench_util.py` | 服务器文件 | ecda88379a8bedf5bf77a43a7c522501 | ecda88379a8bedf5bf77a43a7c522501 | 新文件（已提交）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/__init__.py` | `code/gram_wfam/source/__init__.py` | 服务器文件 | 8c377dc6e4b858fe89e990c5875bebbe | 8c377dc6e4b858fe89e990c5875bebbe | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/__init__.py` | `code/gram_wfam/source/algs/__init__.py` | 服务器文件 | 745c850aea46ba912afa6765042f2180 | 745c850aea46ba912afa6765042f2180 | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/__init__.py` | `code/gram_wfam/source/algs/gram/__init__.py` | 服务器文件 | 2587273c1af84ec80086bed62c66970b | 2587273c1af84ec80086bed62c66970b | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/c1c_sched.py` | `code/gram_wfam/source/algs/gram/c1c_sched.py` | 服务器文件 | cd4adf8086ccd6e1e0cfed12a55403bc | cd4adf8086ccd6e1e0cfed12a55403bc | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/clipfix.py` | `code/gram_wfam/source/algs/gram/clipfix.py` | 服务器文件 | dd4ffc9ccec642e41f8ff2175e50266f | dd4ffc9ccec642e41f8ff2175e50266f | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/d1_train.py` | `code/gram_wfam/source/algs/gram/d1_train.py` | 服务器文件 | 9d47c417c186e46142e5c55cfa70b6a9 | 9d47c417c186e46142e5c55cfa70b6a9 | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/flag_delay.py` | `code/gram_wfam/source/algs/gram/flag_delay.py` | 服务器文件 | 8592bc1c850c54b4d651711b2d495bc3 | 8592bc1c850c54b4d651711b2d495bc3 | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/grad_meas.py` | `code/gram_wfam/source/algs/gram/grad_meas.py` | 服务器文件 | fa2dc80c4b9c7173886e180d7710874d | fa2dc80c4b9c7173886e180d7710874d | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/gram_actor_critic.py` | `code/gram_wfam/source/algs/gram/gram_actor_critic.py` | 服务器文件 | 52435b80c892fe5b7479d090ff27442c | 52435b80c892fe5b7479d090ff27442c | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/gram_adversary.py` | `code/gram_wfam/source/algs/gram/gram_adversary.py` | 服务器文件 | 4bd2b3a963fc5a8dd2de4f2f7a26843a | 4bd2b3a963fc5a8dd2de4f2f7a26843a | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/gram_on_policy_runner.py` | `code/gram_wfam/source/algs/gram/gram_on_policy_runner.py` | 服务器文件 | 04b99d9247000b68d762ced9d09b6977 | 04b99d9247000b68d762ced9d09b6977 | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/gram_ppo.py` | `code/gram_wfam/source/algs/gram/gram_ppo.py` | 服务器文件 | a0282ce18a08c7a9dd31dc8ca897adce | a0282ce18a08c7a9dd31dc8ca897adce | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/gram_rollout_storage.py` | `code/gram_wfam/source/algs/gram/gram_rollout_storage.py` | 服务器文件 | c8c003fdf6042d49ad2e53b4705c5c74 | c8c003fdf6042d49ad2e53b4705c5c74 | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/legshare.py` | `code/gram_wfam/source/algs/gram/legshare.py` | 服务器文件 | b866b1172f056538ecf16efbab3d9125 | b866b1172f056538ecf16efbab3d9125 | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/m736.py` | `code/gram_wfam/source/algs/gram/m736.py` | 服务器文件 | d54e4abfacbd265e4fa707f971e28ffd | d54e4abfacbd265e4fa707f971e28ffd | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/noise_reset.py` | `code/gram_wfam/source/algs/gram/noise_reset.py` | 服务器文件 | de454e4ba637625f780c1dc1c4b6d2df | de454e4ba637625f780c1dc1c4b6d2df | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/pan.py` | `code/gram_wfam/source/algs/gram/pan.py` | 服务器文件 | 5de79a5a4de8155c5fcbe4c5fca4496b | 5de79a5a4de8155c5fcbe4c5fca4496b | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/rjf.py` | `code/gram_wfam/source/algs/gram/rjf.py` | 服务器文件 | 2ffd277159e488b6466bdab72a5e2558 | 2ffd277159e488b6466bdab72a5e2558 | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/sym_probe.py` | `code/gram_wfam/source/algs/gram/sym_probe.py` | 服务器文件 | 9f7a798e8e2e299ea971d8cc2fec0af9 | 9f7a798e8e2e299ea971d8cc2fec0af9 | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/teach_pert.py` | `code/gram_wfam/source/algs/gram/teach_pert.py` | 服务器文件 | 76315c835ee61377d54427b8be31f59f | 76315c835ee61377d54427b8be31f59f | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/vrho.py` | `code/gram_wfam/source/algs/gram/vrho.py` | 服务器文件 | f228ad54103c3a2a162af51d0f0b0742 | f228ad54103c3a2a162af51d0f0b0742 | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/algs/gram/yu_assist.py` | `code/gram_wfam/source/algs/gram/yu_assist.py` | 服务器文件 | b418f89ca4b1641664656846c5941b57 | b418f89ca4b1641664656846c5941b57 | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/compat/__init__.py` | `code/gram_wfam/source/compat/__init__.py` | 服务器文件 | 9aed746a6800ed2eb52de33c23074d87 | 9aed746a6800ed2eb52de33c23074d87 | 新文件（已提交）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/compat/io.py` | `code/gram_wfam/source/compat/io.py` | 服务器文件 | d68341f32b00b46465dd969bc94de796 | d68341f32b00b46465dd969bc94de796 | 新文件（已提交）；入口导入范围外 | 无（逐字节一致） |
| `src/train_tree/source/compat/rsl_rl_vecenv_v1.py` | `code/gram_wfam/source/compat/rsl_rl_vecenv_v1.py` | 服务器文件 | 6eabec8937ec24346c67290b9aabaa4e | 6eabec8937ec24346c67290b9aabaa4e | 新文件（已提交）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/compat/runner_config.py` | `code/gram_wfam/source/compat/runner_config.py` | 服务器文件 | 43e3279f883acc10d6cac6801d8def41 | 43e3279f883acc10d6cac6801d8def41 | 新文件（已提交）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/envs/__init__.py` | `code/gram_wfam/source/envs/__init__.py` | 服务器文件 | 873bfec851a62f3cc4aeca1a33b8e7d7 | 873bfec851a62f3cc4aeca1a33b8e7d7 | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/envs/context_env_wrapper.py` | `code/gram_wfam/source/envs/context_env_wrapper.py` | 服务器文件 | 026bedbccc18b3dbacd632649123bce4 | 026bedbccc18b3dbacd632649123bce4 | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/envs/envs_utils.py` | `code/gram_wfam/source/envs/envs_utils.py` | 服务器文件 | 0faec7b7750ab42bff12c9206b26cb3d | 0faec7b7750ab42bff12c9206b26cb3d | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/envs/fault_family.py` | `code/gram_wfam/source/envs/fault_family.py` | 服务器文件 | 3acede25df5290db6a1f4c900d61e130 | 3acede25df5290db6a1f4c900d61e130 | 新文件（已提交）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/envs/go2w_assets.py` | `code/gram_wfam/source/envs/go2w_assets.py` | 服务器文件 | cba3370fe2cdbec301e8321373f2076f | b7dc1a3496e647fc19f98ad9c83de94f | 新文件（已提交）；入口导入范围内 | 脱敏替换 2 处：`/path/to/ws`×2 |
| `src/train_tree/source/envs/plr_sampler.py` | `code/gram_wfam/source/envs/plr_sampler.py` | 服务器文件 | 6f86d2941a57959082ebb4284c345e5e | 6f86d2941a57959082ebb4284c345e5e | 新文件（未跟踪）；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/envs/unitree_go2_cfg.py` | `code/gram_wfam/source/envs/unitree_go2_cfg.py` | 服务器文件 | 963e2821ea466dc428f088cffe150834 | 963e2821ea466dc428f088cffe150834 | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/envs/unitree_go2_custom_env.py` | `code/gram_wfam/source/envs/unitree_go2_custom_env.py` | 服务器文件 | f2860381612a55b1427d4565ffc44fb3 | f2860381612a55b1427d4565ffc44fb3 | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/eval.py` | `code/gram_wfam/source/eval.py` | 服务器文件 | b8c5aa1241fb99d3554bbd2d7b6f7e6f | b8c5aa1241fb99d3554bbd2d7b6f7e6f | 上游文件，已改；入口导入范围外 | 无（逐字节一致） |
| `src/train_tree/source/launcher.py` | `code/gram_wfam/source/launcher.py` | 服务器文件 | 34acc488ea1287493a483f5f3ba46fa9 | 34acc488ea1287493a483f5f3ba46fa9 | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/screen_eval.py` | `code/gram_wfam/source/screen_eval.py` | 服务器文件 | 65661acf70924c6d835fce87a9cd3d55 | 65661acf70924c6d835fce87a9cd3d55 | 新文件（已提交）；入口导入范围外 | 无（逐字节一致） |
| `src/train_tree/source/train.py` | `code/gram_wfam/source/train.py` | 服务器文件 | e9083e6ddb2d662954a9c957134cc4c1 | e9083e6ddb2d662954a9c957134cc4c1 | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/utils/__init__.py` | `code/gram_wfam/source/utils/__init__.py` | 服务器文件 | 8c377dc6e4b858fe89e990c5875bebbe | 8c377dc6e4b858fe89e990c5875bebbe | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/utils/cli_utils.py` | `code/gram_wfam/source/utils/cli_utils.py` | 服务器文件 | 5bc3ab38fb5fd84b0065a71777783d1f | 5bc3ab38fb5fd84b0065a71777783d1f | 上游文件，已改；入口导入范围内 | 无（逐字节一致） |
| `src/train_tree/source/utils/torch_utils.py` | `code/gram_wfam/source/utils/torch_utils.py` | 服务器文件 | b3d925e6b5135da08c65afe1762f9b3b | b3d925e6b5135da08c65afe1762f9b3b | 上游文件，未改；入口导入范围内 | 无（逐字节一致） |
| `src/variants/a1_fair_control_train/source/algs/gram/gram_actor_critic.py` | `code/gram_wfam_c/source/algs/gram/gram_actor_critic.py` | 服务器文件 | 11756a0b169ac678723f6611e2fc21a7 | 11756a0b169ac678723f6611e2fc21a7 | 副本树差异文件 | 无（逐字节一致） |
| `src/variants/b4_flag_error_eval/source/ca_eval.py` | `code/gram_w_b4p/source/ca_eval.py` | 服务器文件 | babed5bc2d34d50c14da786a808bf4f0 | 29bdf93d095c9c855d3fffeb7a5c8772 | 副本树差异文件 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `src/variants/b4_flag_error_eval/source/flag_edit.py` | `code/gram_w_b4p/source/flag_edit.py` | 服务器文件 | 6c32b3b725c7ad2ebb456e60a3519a44 | 6c32b3b725c7ad2ebb456e60a3519a44 | 副本树差异文件 | 无（逐字节一致） |
| `src/variants/video_eval/source/ca_eval.py` | `tmp/g35/video/gram_w_vid/source/ca_eval.py` | 服务器文件 | ade0a5769d010f0e4abeb6c35faf4497 | 1b0c1e93a5ac9b0cc3fc8a53684e5893 | 副本树差异文件 | 脱敏替换 1 处：`/path/to/ws`×1 |
| `src/variants/video_eval/source/vid_hooks.py` | `tmp/g35/video/gram_w_vid/source/vid_hooks.py` | 服务器文件 | 07cb2a1ad6813629b8c80c2116de5e17 | 07cb2a1ad6813629b8c80c2116de5e17 | 副本树差异文件 | 无（逐字节一致） |
| `tools/check_package.py` | — | 本包新写 | — | 330c6fa23bf28ba65f80cfbce5ff511b | 整理时新写的说明、配置或工具 | — |
| `tools/desanitize.py` | — | 本包新写 | — | 47d4b49e59ec28da8b3f1cf64b25a690 | 整理时新写的说明、配置或工具 | — |
| `upstream/UPSTREAM.md` | — | 本包新写 | — | b3c978689318557b9a0b55fcb4409f8c | 整理时新写的说明、配置或工具 | — |
| `upstream/original_meta/CONTRIBUTING.upstream.md` | `code/gram_w/CONTRIBUTING.md` | 服务器文件 | 4e056feba9153b193036d9743f872c90 | 4e056feba9153b193036d9743f872c90 | 上游元数据与补丁 | 无（逐字节一致） |
| `upstream/original_meta/LICENSE.md` | `code/gram_w/LICENSE.md` | 服务器文件 | 3eb0667dcc3172875e1343ffb1fb531e | 3eb0667dcc3172875e1343ffb1fb531e | 上游元数据与补丁 | 无（逐字节一致） |
| `upstream/original_meta/LICENSES/BSD-3-Clause.md` | `code/gram_w/LICENSES/BSD-3-Clause.md` | 服务器文件 | a17f07c705250ecf65e32e197bba1b04 | a17f07c705250ecf65e32e197bba1b04 | 上游元数据与补丁 | 无（逐字节一致） |
| `upstream/original_meta/README.upstream.md` | `code/gram_w/README.md` | 服务器文件 | 5ae92416141d5ab4da14cb5fa60782c3 | 5ae92416141d5ab4da14cb5fa60782c3 | 上游元数据与补丁 | 无（逐字节一致） |
| `upstream/original_meta/environment.upstream.yaml` | `code/gram_w/environment.yaml` | 服务器文件 | f0f06b5de703cac494461f63e1795fad | f0f06b5de703cac494461f63e1795fad | 上游元数据与补丁 | 无（逐字节一致） |
| `upstream/original_meta/reuse_dep5.txt` | `code/gram_w/.reuse/dep5` | 服务器文件 | e46ed6f92f0fc52fe86b9e9a9c243c40 | e46ed6f92f0fc52fe86b9e9a9c243c40 | 上游元数据与补丁 | 无（逐字节一致） |
| `upstream/patches/eval_tree.git_state.txt` | `gen/gram_w.git_state.txt` | 服务器只读命令的输出 | b2e2d82587914b4bd0fdae9c6d4eed31 | b2e2d82587914b4bd0fdae9c6d4eed31 | 上游元数据与补丁 | 无（逐字节一致） |
| `upstream/patches/eval_tree.vs_upstream_ea3f26c.tracked.diff` | `gen/gram_w.vs_upstream_ea3f26c.tracked.diff` | 服务器只读命令的输出 | aaa491919ce7999d978f67b4118af839 | c0663ab8956ffd62b03b2c74bc18b5be | 上游元数据与补丁 | 脱敏替换 2 处：`/path/to/ws`×2 |
| `upstream/patches/train_tree.git_state.txt` | `gen/gram_wfam.git_state.txt` | 服务器只读命令的输出 | 05bcf7bdd9e29c61c7e1f10540a90f05 | 05bcf7bdd9e29c61c7e1f10540a90f05 | 上游元数据与补丁 | 无（逐字节一致） |
| `upstream/patches/train_tree.vs_upstream_ea3f26c.tracked.diff` | `gen/gram_wfam.vs_upstream_ea3f26c.tracked.diff` | 服务器只读命令的输出 | d69d2b244838962f7610f1f3fffa5b25 | 50582dee1b5f33d5aaef9e19d02f8c62 | 上游元数据与补丁 | 脱敏替换 2 处：`/path/to/ws`×2 |
| `upstream/patches/variants/a1_fair_control.DIFF.patch` | `tmp/g35/a1/DIFF.patch` | 服务器文件 | 713131a3536eccc4383844d2e67039c8 | 713131a3536eccc4383844d2e67039c8 | 上游元数据与补丁 | 无（逐字节一致） |
| `upstream/patches/variants/a1_qctl.diff` | `tmp/g35/a1/qctl_a1.diff` | 服务器文件 | 7803ef255c715cd04c0e21dc51c28fa3 | 7803ef255c715cd04c0e21dc51c28fa3 | 上游元数据与补丁 | 无（逐字节一致） |
| `upstream/patches/variants/b4_flag_error.DIFF.patch` | `tmp/g35/b4_patch/DIFF.patch` | 服务器文件 | ea01fd9d545d31e7f89347af3a6ecba7 | ea01fd9d545d31e7f89347af3a6ecba7 | 上游元数据与补丁 | 无（逐字节一致） |
| `upstream/upstream_ea3f26c_files.txt` | `gen/upstream_ea3f26c_files.txt` | 服务器只读命令的输出 | df17c9d506310ced8fb4033a310e3989 | df17c9d506310ced8fb4033a310e3989 | 上游元数据与补丁 | 无（逐字节一致） |
