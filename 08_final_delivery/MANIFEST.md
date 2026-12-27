# MANIFEST：最终交付物校验清单

- 生成日期：2026-12-26。
- 文件数：341；总大小：266,240,080 字节（253.91 MiB）。
- 范围：本目录下全部交付文件（含子目录）；不含参考目录 `02_defense/优秀PPT参考/`、`02_defense/其他agent_PPT/`，不含本文件。
- 与 `05_code/go2w_fault_rl/MANIFEST.md` 的关系：那一份只管代码包内部，记录每个文件的来源、脱敏前后的 MD5 和改动；本清单管整个交付目录，并把那一份当作普通文件列入。两者各自独立复核。
- 校验值按生成时本机工作区的文件字节计算。经版本库重新检出时，若换行符被自动转换（如 Git 的 `core.autocrlf`），文本文件的字节数和 MD5 会不同，复核应以直接拷贝的交付目录为准。
- 任何交付文件改动后，本清单须重新生成。

## 复核

在本目录（`08_final_delivery/`）下运行下面一条命令（PowerShell 与 Bash 均可）。它核对清单所列文件是否存在、字节数和 MD5 是否一致，不检查多出的文件。预期输出为 `338 files, 0 mismatch []`。

```
python -c "import re,hashlib,pathlib as P;r=re.findall(r'(?m)^\| \x60(.+?)\x60 \| (\d+) \| ([0-9a-f]{32}) \|',P.Path('MANIFEST.md').read_text(encoding='utf-8'));bad=[p for p,n,h in r if not P.Path(p).is_file() or P.Path(p).stat().st_size!=int(n) or hashlib.md5(P.Path(p).read_bytes()).hexdigest()!=h];print(len(r),'files,',len(bad),'mismatch',bad)"
```

## 分组汇总

| 目录 | 文件数 | 字节数 |
|---|---:|---:|
| 01_thesis | 3 | 28,905,994 |
| 02_defense | 6 | 54,660,668 |
| 03_defense_prep | 9 | 263,835 |
| 04_videos | 13 | 177,067,667 |
| 05_code | 308 | 5,326,695 |
| 06_results | 1 | 7,667 |
| （根目录） | 1 | 7,554 |
| 合计 | 341 | 266,240,080 |

## 01_thesis

| 相对路径 | 字节数 | MD5 |
|---|---:|---|
| `01_thesis/填写与导出步骤.md` | 2773 | 00f2c60aba9bc83b5925538a92fabab1 |
| `01_thesis/论文_完整版.pdf` | 19615909 | d31acfdfdb2b2c31c401c535b2044eb1 |
| `01_thesis/论文_待填个人信息.docx` | 9287312 | 2b752f2e80ca9ea553805fef09c1f2b6 |

## 02_defense

| 相对路径 | 字节数 | MD5 |
|---|---:|---|
| `02_defense/答辩PPT.pdf` | 1476251 | 87453edd65964e75ba9adab8a35d5f79 |
| `02_defense/答辩PPT.pptx` | 25857578 | 2493b61d2b3201eed55d01a3fdfed9fb |
| `02_defense/讲稿.md` | 11955 | be6201b68ab2dd9233869496ac8bb010 |
| `02_defense/答辩PPT_缩减版.pdf` | 1451173 | dd617435a484ccde5119348f67d52ea5 |
| `02_defense/答辩PPT_缩减版.pptx` | 25851472 | 31181415375f44a7cf81b96ae96f3daf |
| `02_defense/讲稿_缩减版.md` | 12239 | 7455c1225585a7f3f7c90b1dfc37f485 |

## 03_defense_prep

| 相对路径 | 字节数 | MD5 |
|---|---:|---|
| `03_defense_prep/00_必练15题.md` | 12471 | 61487be8dd16bc7b7d0fdeeac3da8913 |
| `03_defense_prep/01_问答题库.md` | 143838 | da6828a4e8eb35c5984cc07d6868bf95 |
| `03_defense_prep/02_关键数字一页纸.md` | 14966 | 081055930805db87d2efbfa0bae13b3b |
| `03_defense_prep/03_术语小抄.md` | 13201 | ab9c4e3baf0ac4c6324db5322552c778 |
| `03_defense_prep/04_答辩流程与临场指南.md` | 20756 | 16d68579efa397f85b9468d15b768db5 |
| `03_defense_prep/05_三分钟与一分钟版本.md` | 4772 | e62e00cff471617d5b69d1efeb4dcfb7 |
| `03_defense_prep/06_自述工作量与本人贡献.md` | 7794 | 30372658463ef528f2ceeae9e760f60f |
| `03_defense_prep/07_四项事实的记录依据.md` | 26635 | 192dd63d0aa6968e3f8a2f63d55ebd26 |
| `03_defense_prep/README.md` | 19402 | 179402a19a7e2d011bf758face18add7 |

## 04_videos

| 相对路径 | 字节数 | MD5 |
|---|---:|---|
| `04_videos/comparison/宽幅版/对比_失效2个电机_宽幅.mp4` | 8710020 | 7268dfd30a2e9c93a74766141a9a3c8b |
| `04_videos/comparison/宽幅版/对比_失效3个电机_MuJoCo_宽幅.mp4` | 8294474 | 9067468c3254716fe4a3b43aa86fce6d |
| `04_videos/comparison/宽幅版/对比_失效3个电机_主例_宽幅.mp4` | 9016687 | f56c429203a0c0205f9c9cb8ac61902b |
| `04_videos/comparison/宽幅版/对比_失效3个电机_例2_宽幅.mp4` | 8731402 | fe1f58c7914f9ce4ebb1ac2b0367ddc4 |
| `04_videos/comparison/宽幅版/对比_失效4个电机_宽幅.mp4` | 9021537 | b5d794c2e3f83aae4e5c3824d4c3ba20 |
| `04_videos/comparison/对比_失效2个电机.mp4` | 8332275 | 6943e44ff9204ce41c5ed9905178f2b1 |
| `04_videos/comparison/对比_失效2个电机_MuJoCo.mp4` | 8107106 | a19074e056a83698003f37d5b319910d |
| `04_videos/comparison/对比_失效3个电机_MuJoCo.mp4` | 8253450 | 63be2a4b868655ee2f5f929c92652267 |
| `04_videos/comparison/对比_失效3个电机_主例.mp4` | 8320147 | f2f6c3e801fa25c19622b74d558db908 |
| `04_videos/comparison/对比_失效3个电机_例2.mp4` | 8434307 | 26f4c871d0f4bf60ac0e09aed50834f1 |
| `04_videos/comparison/对比_失效4个电机.mp4` | 8431065 | 34ed3cf3bc6ad3fd7bcf7e0a9db99b31 |
| `04_videos/comparison/对比_失效4个电机_MuJoCo.mp4` | 8212826 | b0d155ed087db720157af49031aec58d |
| `04_videos/展示成片.mp4` | 75202371 | 499731e69595eca854324d7e4e2a394e |

## 05_code

| 相对路径 | 字节数 | MD5 |
|---|---:|---|
| `05_code/go2w_fault_rl/.gitattributes` | 112 | 44cff964353dae24d10ff1790e12dadb |
| `05_code/go2w_fault_rl/LICENSE` | 1571 | a6f3b7a456185a40d6568a5f8586d327 |
| `05_code/go2w_fault_rl/MANIFEST.md` | 72440 | 9a9123a1f4e205ee4dd5e6f05ab51c79 |
| `05_code/go2w_fault_rl/README.md` | 31377 | a52e6ad4434f6f374071813315252779 |
| `05_code/go2w_fault_rl/THIRD_PARTY.md` | 6624 | c976543a229c02728071c33ce07d1bb6 |
| `05_code/go2w_fault_rl/THIRD_PARTY_NOTICES.md` | 3827 | 14252d7bac1e98f7278d25f5be04bb9e |
| `05_code/go2w_fault_rl/assets/go2w_description/LICENSE.robot_lab` | 11343 | 502df4552c3fa604cef12536f0615721 |
| `05_code/go2w_fault_rl/assets/go2w_description/urdf/go2w_description.urdf` | 26223 | 30b2b6733f264b26b954849867742558 |
| `05_code/go2w_fault_rl/configs/asset_urdf_to_usd_config.yaml` | 1659 | 2082f1cf1195ad6a8ec5ceab72c4c011 |
| `05_code/go2w_fault_rl/configs/environment/train_env_packages.txt` | 3443 | 409b4a1c65d2cf93c1c0f1c24c60e626 |
| `05_code/go2w_fault_rl/configs/eval/b4_mirror_collision_classes.txt` | 381 | cc061ca34c2badb5b5a23c3ac9c2e393 |
| `05_code/go2w_fault_rl/configs/eval/b4_phase2_jobs.txt` | 82250 | a472bd088c7535d6f87073a9c4c5294e |
| `05_code/go2w_fault_rl/configs/eval/ca_jobs_g1_template.txt` | 5393 | 7aa062506cfdd959265512d04663a095 |
| `05_code/go2w_fault_rl/configs/eval/checkpoint_registry.tsv` | 14488 | d5706b122630ac679771e38fdad43bfc |
| `05_code/go2w_fault_rl/configs/eval/cm_models.txt` | 22178 | 03545fd95a5b1983689c7e177157099f |
| `05_code/go2w_fault_rl/configs/eval/evalq_jobs_snapshot.txt` | 585851 | 152bb81fb992d0bdd6e6ce427e224623 |
| `05_code/go2w_fault_rl/configs/eval/readpoint_jobs_R18_snapshot.txt` | 691142 | 0c264723d6131d784a3494c0720ad074 |
| `05_code/go2w_fault_rl/configs/networks/leg_shared.env` | 643 | 3ebcba90361c7a7c8ecf9f14568c9a27 |
| `05_code/go2w_fault_rl/configs/networks/mirror.env` | 743 | 6f101d7f08a63c2373fea765312e90e6 |
| `05_code/go2w_fault_rl/configs/networks/mirror_fair.env` | 881 | 60b50cd5bcf2de6fbf4ad63b10ea9b3d |
| `05_code/go2w_fault_rl/configs/networks/no_indicator.env` | 782 | 293570088157540ab5356071ed1475ca |
| `05_code/go2w_fault_rl/configs/networks/unaligned.env` | 874 | 02a5d244e96700dbd5d8cf852a9aaf08 |
| `05_code/go2w_fault_rl/configs/networks/whole_body.env` | 671 | c73a186d2c1c529a2271e1fd25e75f12 |
| `05_code/go2w_fault_rl/configs/readout_inputs/DRIFT_CHECK.txt` | 1362 | f7dbd8059cedf4974b561a58d816f6df |
| `05_code/go2w_fault_rl/configs/readout_inputs/M2_REPORT.txt` | 4958 | 2ebc7c0a50c7bd3a907248b3b35fcac0 |
| `05_code/go2w_fault_rl/configs/readout_inputs/MANUAL_ITEMS.txt` | 382 | 814c685f4f6309f049c726426baf0f4c |
| `05_code/go2w_fault_rl/configs/readout_inputs/P2_FINAL_REPORT.txt` | 579 | 06eeb4a3971b277b51c929ea575896cc |
| `05_code/go2w_fault_rl/configs/readout_inputs/RULES_FROZEN.txt` | 210 | f5a96abd8f3dc0a8a10ded8f9487abad |
| `05_code/go2w_fault_rl/configs/readout_inputs/VALIDITY_LOG.txt` | 6706 | 1bc3b9e7f67cedcaf8a4cb9b0db17176 |
| `05_code/go2w_fault_rl/configs/run_samples/agent_a1_s1.yaml` | 3028 | dde492d0f0240a0f12a396b4b59c6396 |
| `05_code/go2w_fault_rl/configs/run_samples/agent_lsc_s1.yaml` | 3029 | 94f6a24dbf739c6d22c88983289d63e1 |
| `05_code/go2w_fault_rl/configs/run_samples/agent_lscfix_s1.yaml` | 3032 | 478aadff33320dac9441d9772073cc6e |
| `05_code/go2w_fault_rl/configs/run_samples/agent_lscnobit_s1.yaml` | 3034 | b566786fbd19d7ad3f98197cca4ca16b |
| `05_code/go2w_fault_rl/configs/run_samples/agent_msym_s1.yaml` | 3030 | 12da5aadf34ff91ff21fdfbd0592c1e2 |
| `05_code/go2w_fault_rl/configs/run_samples/agent_phc23_s1.yaml` | 3031 | cb18b8e57b88d7855434d26af972ff93 |
| `05_code/go2w_fault_rl/configs/run_samples/agent_phc_s1.yaml` | 3029 | 65c008c72545c5c9d37cc67c97310f77 |
| `05_code/go2w_fault_rl/configs/run_samples/env.yaml` | 27088 | 7aedf45f5b930db69cd67928259b453e |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18a1_s1.head.txt` | 1793 | f625098d3c974610af88e233d50e0c24 |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18a1_s2.head.txt` | 1793 | ee4bba97006af8da15b47c323afe1260 |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18a1_s3.head.txt` | 1793 | 55d8f4d6a79c54dca47498ea7e0d1f89 |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18lsc_s1.head.txt` | 1731 | 2f2590a77bdff2dac42d9f005b635c3f |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18lsc_s2.head.txt` | 1760 | a5baf77ac3b0857582c9cced8607d016 |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18lsc_s3.head.txt` | 1760 | 6ccc845fb155c545088ec9576c5f6d6b |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18lsc_s4.head.txt` | 1760 | 4f4db20bba1267fe67df9f2f35b2b429 |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18lscfix_s1.head.txt` | 1788 | b1ba7d2f97c8c785f2262a8b78488504 |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18lscfix_s2.head.txt` | 1788 | 2470389b90e4241c829c3a35cbd35619 |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18lscfix_s3.head.txt` | 1788 | b9f930503fc0acde8cc56766b58bae4e |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18lsckp_s1.head.txt` | 1804 | 20dff1440d5913d06fae53f4b7a694fe |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18lscnobit_s1.head.txt` | 1796 | df5c454c309febb64ec6363421ee9264 |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18lscnobit_s2.head.txt` | 1796 | b73cfd717711a5a2209ce1e66b9fd82a |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18msym23_s1.head.txt` | 1791 | 5cf8345d27801b942ab0f475183863bd |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18msym_s1.head.txt` | 1784 | e2337494c8eb9b05b5aa146a1c84733a |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18msym_s2.head.txt` | 1784 | ea6797763ef6bb685fe574bc37e08429 |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18msym_s3.head.txt` | 1783 | 67b2f6d36db87c1aed91b795be0cd2ec |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18msym_s4.head.txt` | 1783 | ce105df087cb549c9d45c50263d135f0 |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18phc23_s1.head.txt` | 1752 | 3379943f9fcedf38aca722ff631df31e |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18phc_s1.head.txt` | 1716 | 7dee3771d96d9c804e5f1180283adc07 |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18phc_s2.head.txt` | 1745 | faa58e4b60b8c61195b6b9d10fb43bfc |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18phc_s3.head.txt` | 1744 | 5515175e453bc836e7c746b4be136a5e |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18phc_s4.head.txt` | 1744 | 2c58669b8fe087e16597f98f9da7ddf2 |
| `05_code/go2w_fault_rl/configs/run_samples/launch_headers/go2w_r18phc_s5.head.txt` | 1744 | 221b6b40f8bbf00a2e88fde2740e44ea |
| `05_code/go2w_fault_rl/configs/train_args.txt` | 953 | da2f91e01abadfb98fd022edab28b061 |
| `05_code/go2w_fault_rl/configs/train_queue.txt` | 1276 | 73032fc8a4d98f4252d0e408c727fc61 |
| `05_code/go2w_fault_rl/docs/CODE_TREES.md` | 9566 | 7beec2088910159f4c6347270dad247b |
| `05_code/go2w_fault_rl/docs/REPRODUCE.md` | 7874 | 0973906014b0a2d306ac95e4a30b9322 |
| `05_code/go2w_fault_rl/docs/RESULTS_MAP.md` | 8885 | 8b48910ae9106fd9892a2b285d9a3983 |
| `05_code/go2w_fault_rl/docs/SANITIZATION.md` | 4152 | ba3a7ecdeba0d1379b38c79c081c9520 |
| `05_code/go2w_fault_rl/docs/SWITCHES.md` | 29062 | 470f11843401767dce5a0fe6b1b6c5a0 |
| `05_code/go2w_fault_rl/docs/VERIFY_PLAN.md` | 11714 | 3cf62e28ecd8f63008a190871c7d027c |
| `05_code/go2w_fault_rl/docs/as_run_notes/A1_HOWTO_LAUNCH.txt` | 7024 | 750991eb8ec7d579bf150408974ef1c7 |
| `05_code/go2w_fault_rl/docs/as_run_notes/B4_COPYTREE_PY_MD5.txt` | 2894 | 959c89799aa77fe1a1a1deb766c087e0 |
| `05_code/go2w_fault_rl/docs/as_run_notes/B4_MD5SUMS.txt` | 322 | 9137df81a58b92b5cb14e5abe3c8227e |
| `05_code/go2w_fault_rl/docs/as_run_notes/B4_README_PATCH.md` | 6990 | 1541492986e743b4d3ea07a08b6158fc |
| `05_code/go2w_fault_rl/docs/as_run_notes/PRELAUNCH_g35.txt` | 4525 | 07096ffd0e9cb671b0af84a4d504ec2c |
| `05_code/go2w_fault_rl/docs/detector_facts.md` | 11446 | 994701d00f59ca5b058d75deb0bb96c3 |
| `05_code/go2w_fault_rl/scripts/evaluate/README.md` | 3178 | b8ecfd1a812d39c6b1a2db95f1618957 |
| `05_code/go2w_fault_rl/scripts/evaluate/autoadd.py` | 2709 | f4a832fad80c1307b283e88ab855c8ed |
| `05_code/go2w_fault_rl/scripts/evaluate/b7_build.sh` | 1663 | 647a7aecbd0e32dfd94f6c2a4d9a93d9 |
| `05_code/go2w_fault_rl/scripts/evaluate/b7_build_valid.sh` | 1635 | 54bea5871b2c43810ec2f528c9efb29a |
| `05_code/go2w_fault_rl/scripts/evaluate/b7_gen.py` | 3474 | c3acfd776aa5c0a27134c1a306c32bb4 |
| `05_code/go2w_fault_rl/scripts/evaluate/ca_worker.sh` | 4099 | d5901412a65c654b5df297dfa545c8be |
| `05_code/go2w_fault_rl/scripts/evaluate/cmp_npz.py` | 1342 | 32ea2ede3117c62934b479beb4761dcf |
| `05_code/go2w_fault_rl/scripts/evaluate/d1_worker.sh` | 5250 | c4c9040d14203a39a68c02d76c75a70b |
| `05_code/go2w_fault_rl/scripts/evaluate/d1_worker2.sh` | 5628 | 8e9a7ea119d9c1b94e332465508d8533 |
| `05_code/go2w_fault_rl/scripts/evaluate/d3a_auto.sh` | 2435 | 34a7f9540281ea30bc5b7acb3baaa782 |
| `05_code/go2w_fault_rl/scripts/evaluate/dead_diag.py` | 4802 | 3751824edb2aa03ed8811aba4d689421 |
| `05_code/go2w_fault_rl/scripts/evaluate/evalq.sh` | 11152 | 043d52e316bf2322ca9e5f6a23136034 |
| `05_code/go2w_fault_rl/scripts/evaluate/evq_one.sh` | 2376 | 61afbed415703ddeed36b1e51d58fb36 |
| `05_code/go2w_fault_rl/scripts/evaluate/extract.py` | 6307 | e091ada76b5ff0112ac4840871f0d24f |
| `05_code/go2w_fault_rl/scripts/evaluate/g1_dev.py` | 3729 | 7f8285488ad774035f4ae27560f77028 |
| `05_code/go2w_fault_rl/scripts/evaluate/gen_jobs.py` | 5627 | b2446d44fc3495d702545f410ead5b03 |
| `05_code/go2w_fault_rl/scripts/evaluate/p0_jobs.py` | 2883 | 9a4b7fb2d6f4f8ec0eeb219563477086 |
| `05_code/go2w_fault_rl/scripts/evaluate/p0_sets.py` | 9593 | 060786e90ffb9f3f049297f86923474f |
| `05_code/go2w_fault_rl/scripts/evaluate/p1b_jobs.py` | 2604 | 8e7e849d90ea23c8d751b315b4793a27 |
| `05_code/go2w_fault_rl/scripts/evaluate/ut_p0_sets.py` | 4759 | 1282b1ce8b76d855600aca2ae91920e3 |
| `05_code/go2w_fault_rl/scripts/plot/README.md` | 2658 | bdc999fe4011df10a5e2795102b88a02 |
| `05_code/go2w_fault_rl/scripts/plot/fig_data.json` | 7892 | 20fc179913d5948c6f1758756e67b08f |
| `05_code/go2w_fault_rl/scripts/plot/make_ch345_figs.py` | 45377 | 90bf6d77d0d848d1bd0c2fb7123fc629 |
| `05_code/go2w_fault_rl/scripts/queue_control/README.md` | 1231 | 27579c6fb9df333907ddbe6b5e414be9 |
| `05_code/go2w_fault_rl/scripts/queue_control/STATUS_ONEPAGE.sh` | 6020 | 040a33c67df48a7c7fc7d1dab5808403 |
| `05_code/go2w_fault_rl/scripts/queue_control/bk30.sh` | 4723 | 36c2117bb502aba3d55e8da2ea0bfff9 |
| `05_code/go2w_fault_rl/scripts/queue_control/bk35.sh` | 2945 | c11bca0fcc75cc4d9cee5295fa6260c2 |
| `05_code/go2w_fault_rl/scripts/queue_control/qctl.sh` | 20478 | 2087f5279f0339747674c1bc3bba3c70 |
| `05_code/go2w_fault_rl/scripts/queue_control/subst.py` | 8397 | 6527b1cd6a769af0792754683fb7f349 |
| `05_code/go2w_fault_rl/scripts/queue_control/subst_test.sh` | 4096 | f602f247721c940b8364379a4f0f54a0 |
| `05_code/go2w_fault_rl/scripts/queue_control/swcheck.py` | 5024 | cac2e8a5db5f7d0841cb43d5864636a5 |
| `05_code/go2w_fault_rl/scripts/queue_control/swcheck_test.sh` | 1920 | af2bc016b3ccd48a443a1593d8d3a0e8 |
| `05_code/go2w_fault_rl/scripts/queue_control/watchdog.py` | 11919 | aa3812580a11f7e99ead6f05c0391a1e |
| `05_code/go2w_fault_rl/scripts/queue_control/watchdog_test.sh` | 2373 | e740e135b03d44b892cb28c95a6f23c4 |
| `05_code/go2w_fault_rl/scripts/readout/README.md` | 2039 | 3c01f8ecfa0b34b95bb27b39fc21e070 |
| `05_code/go2w_fault_rl/scripts/readout/diag_phc_s3.py` | 5136 | 494f7ba29d91fed53549b429c31c0e78 |
| `05_code/go2w_fault_rl/scripts/readout/final_readout/indep_h1.py` | 1990 | 7e9524e15d05d98291a030d2fa43e6af |
| `05_code/go2w_fault_rl/scripts/readout/final_readout/indep_h1_full.py` | 2010 | c286e49a62bb38065926e79b84ba4aa4 |
| `05_code/go2w_fault_rl/scripts/readout/final_readout/indep_h2.py` | 2223 | 8775eac7fe6303c83a1919e02da7eb37 |
| `05_code/go2w_fault_rl/scripts/readout/final_readout/p2_final_watch.py` | 4222 | 2fe395a2dc03ef193ad31c85484a72eb |
| `05_code/go2w_fault_rl/scripts/readout/final_readout/preunseal_check.py` | 10307 | e7d0ffb788c5ed641fb6f354ba579a9c |
| `05_code/go2w_fault_rl/scripts/readout/final_readout/rerun_watch.py` | 5950 | 373f3a9ffe703def1e3ca217514e224d |
| `05_code/go2w_fault_rl/scripts/readout/final_readout/ro_lib.py` | 20948 | 3893278bc5f726a3102230747868ced3 |
| `05_code/go2w_fault_rl/scripts/readout/final_readout/ro_readout.py` | 57396 | b95678aeb408bd016cd3b355a985ad5a |
| `05_code/go2w_fault_rl/scripts/readout/final_readout/ro_test.py` | 6408 | c8efb20449abbc43aea41655823a5fbc |
| `05_code/go2w_fault_rl/scripts/readout/final_readout/ro_verify.py` | 3219 | 49216f23ef3676d10b6b1bdc5f6e2063 |
| `05_code/go2w_fault_rl/scripts/readout/final_readout/run_readout.sh` | 1012 | eee097df5a838e8268e73f1775eabdae |
| `05_code/go2w_fault_rl/scripts/readout/final_readout/test_out/keys.py` | 1070 | cce25ed054ef86b24b2d21396f6ac3b3 |
| `05_code/go2w_fault_rl/scripts/readout/g29_read.py` | 3375 | 62850b6e077fd07e8af133056d2d4a5d |
| `05_code/go2w_fault_rl/scripts/readout/p0_metric.py` | 4673 | 313dadf302cb76d32ef62e82df8164c5 |
| `05_code/go2w_fault_rl/scripts/readout/ut_validity_health.py` | 2757 | c8fbd4b4e1e2a5bdb1292a3ad90d50c0 |
| `05_code/go2w_fault_rl/scripts/readout/validity.py` | 10076 | c4cb842373b826f74c3ea84d73c7f323 |
| `05_code/go2w_fault_rl/scripts/readout/vloop.sh` | 888 | df27ba8b79ef0a724fcabfe5aade5fd3 |
| `05_code/go2w_fault_rl/scripts/sim2sim/README.md` | 3264 | f02e10c2e430c59698a1c69c4da60de9 |
| `05_code/go2w_fault_rl/scripts/sim2sim/analyze.py` | 10110 | ab0ac00afb5333b417becca2bc430534 |
| `05_code/go2w_fault_rl/scripts/sim2sim/build_model.py` | 7216 | e87e4de2335e7ccc0e25143befb6a71e |
| `05_code/go2w_fault_rl/scripts/sim2sim/check_blind.py` | 1684 | 54a45930b0aeda0d513ae818dd3c4f38 |
| `05_code/go2w_fault_rl/scripts/sim2sim/check_interface.py` | 4223 | 4496ed774d1498d00763dfe1e686847a |
| `05_code/go2w_fault_rl/scripts/sim2sim/check_policy.py` | 823 | 7939d551d3d0a15408cd26e6cc62dbe2 |
| `05_code/go2w_fault_rl/scripts/sim2sim/check_prerun.py` | 6336 | f370c737a0f4d2ef97fd08efe99927bf |
| `05_code/go2w_fault_rl/scripts/sim2sim/dev_classes.txt` | 2846 | 1b0b5ae210de657128e59e06ef075d26 |
| `05_code/go2w_fault_rl/scripts/sim2sim/isaac_h1.json` | 1472 | a2003f725a1de0c3aad400a9e8484235 |
| `05_code/go2w_fault_rl/scripts/sim2sim/model/go2w_train.xml` | 10579 | ef47e057dda0a46c722d5073ffe26cf1 |
| `05_code/go2w_fault_rl/scripts/sim2sim/models.json` | 2111 | 6a03072ced711bd254422d9e5081242e |
| `05_code/go2w_fault_rl/scripts/sim2sim/policy.py` | 4036 | e12213ec469d1464a4ae041a3a418bee |
| `05_code/go2w_fault_rl/scripts/sim2sim/record_episode.py` | 2153 | 1aa4cc3d8dcd5b7a9133a18999a46097 |
| `05_code/go2w_fault_rl/scripts/sim2sim/render.py` | 2557 | 9cf42c572f9f866199457d354c65be67 |
| `05_code/go2w_fault_rl/scripts/sim2sim/render_video.py` | 14513 | 10603fa8f2531aa872e8b9ff6322e287 |
| `05_code/go2w_fault_rl/scripts/sim2sim/run_eval.py` | 8446 | b3013b2f4cb6b8a03e592a7aea8629cb |
| `05_code/go2w_fault_rl/scripts/sim2sim/run_formal.py` | 5725 | 3d4d0fe54d7bd6eecec12da1ed2802f8 |
| `05_code/go2w_fault_rl/scripts/sim2sim/run_healthy.sh` | 645 | 848dbf8b743d059b82ec2e22f4433d21 |
| `05_code/go2w_fault_rl/scripts/sim2sim/server/ckspeed.sh` | 356 | d83748f372578a70d5d1ab0ab73f8028 |
| `05_code/go2w_fault_rl/scripts/sim2sim/server/dump_usd.py` | 621 | 82323af7c4a6a72a93eb2be115265097 |
| `05_code/go2w_fault_rl/scripts/sim2sim/server/export_ref.py` | 2569 | 04e10408d17f6c631503704a7dba2908 |
| `05_code/go2w_fault_rl/scripts/sim2sim/server/isaac_healthy.py` | 1753 | 8aae775590c06e24fad590b0bcdafe66 |
| `05_code/go2w_fault_rl/scripts/sim2sim/server/server_start.sh` | 1168 | 2b9a2fc48227087bfb1b7c215d013e16 |
| `05_code/go2w_fault_rl/scripts/sim2sim/server/server_status.sh` | 614 | 3f903a32cdfa0f6339db836103255d69 |
| `05_code/go2w_fault_rl/scripts/sim2sim/server/server_stop.sh` | 510 | afce8703642fd8ad571c72555928556c |
| `05_code/go2w_fault_rl/scripts/sim2sim/server/server_watch.sh` | 2357 | c5d7f9809d51076e8b59736a9f410a61 |
| `05_code/go2w_fault_rl/scripts/sim2sim/server/spd.sh` | 341 | 1c03549f6238178bd288ec8ad2442e7d |
| `05_code/go2w_fault_rl/scripts/sim2sim/sim.py` | 12052 | 112e6f478c59cf25fe735b2265ac28d0 |
| `05_code/go2w_fault_rl/scripts/sim2sim/summarize.py` | 2907 | 89e7c171c2151c2dd1d925a13c6bbd75 |
| `05_code/go2w_fault_rl/scripts/sim2sim/test_analyze.py` | 8801 | f4ce4d55775d2d4150bf9eed6b925569 |
| `05_code/go2w_fault_rl/scripts/tests/README.md` | 2566 | 557f05791c6d5df2170b4e04ed588393 |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/apply_a1.py` | 5840 | 6ec0a0cbd4bb7945de4a87149107a2e4 |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/canary.sh` | 2271 | 23ec52e9c2eda5ba6e1beb0384fafe9c |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/chain1.sh` | 756 | b641ff699686222f95bc5e66b7f6289d |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/deploy1.sh` | 772 | fcecc6430aa80bb19fd2be571be99715 |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/deploy2.sh` | 1421 | 7080dbf3d835d2b55ec214f64620048f |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/eval14.sh` | 2028 | 1c09c816f37080ebcf72f99f38a7f584 |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/eval_smoke.sh` | 1864 | 4b0e8edb0930e3db63b58d33359ffe8b |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/evl.sh` | 411 | b180bf6d748c5c66397922e5121a14f1 |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/jcmp.py` | 1175 | ad80d3e8fbb669e167d9aa54e9ade4ae |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/jdiff.py` | 662 | bed5192d7dc09fd87bde8ad100fc6d0f |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/mk_qctl.py` | 1282 | e830a38d089062dfc425c27875ebaab3 |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/qctl_a1.sh` | 20478 | 2087f5279f0339747674c1bc3bba3c70 |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/reapply.sh` | 540 | 5f704b34b55583e7c90169e64e722353 |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/smoke_train.sh` | 672 | 04891aa7643b0062319e324cd7e216d0 |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/smoke_train60.sh` | 671 | 5619fdb7f854746f7b7829ba973a3385 |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/unit/run_all_ut.sh` | 1789 | a240277c74e4f5930ed4860e28fda39d |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/unit/u1_run.sh` | 640 | 0bf55eca9505449d0b32585832251fbd |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/unit/ut_a1.py` | 15516 | 3f4e69c2a624b42d90b7d40138a2bf5a |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/unit/ut_ckpt.py` | 1270 | 8e7e18338716fd27c47e27059fc8aab5 |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/unit/ut_ckpt2.py` | 1595 | 05319f12b970d7e7f6b108fb7774ad76 |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/unit/ut_cmp.py` | 1453 | d5641055f9ea93cac8206f2164cf23df |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/unit/ut_common.py` | 2432 | 7efe51d56ce714194df55dedc6c5f6ec |
| `05_code/go2w_fault_rl/scripts/tests/a1_fair_control/unit/ut_dump.py` | 1984 | f40cab21d295668ebec42798f8629f11 |
| `05_code/go2w_fault_rl/scripts/tests/b4_flag_error/m1_check.py` | 5679 | 313f5af97d48f51e076920fdd95c2a57 |
| `05_code/go2w_fault_rl/scripts/tests/b4_flag_error/m1d2_check.py` | 3848 | 33852b77e6fd3dd4100857aed86ab448 |
| `05_code/go2w_fault_rl/scripts/tests/b4_flag_error/m2_check.py` | 5994 | fa2fa7b3b6df002694c56da143265a16 |
| `05_code/go2w_fault_rl/scripts/tests/b4_flag_error/p2_auto.py` | 4212 | 973f9d1e6861c6248c93a32371e0d226 |
| `05_code/go2w_fault_rl/scripts/tests/b4_flag_error/patch_b4flags.py` | 3366 | 3915e740efdabe9cb347fbc868e7a708 |
| `05_code/go2w_fault_rl/scripts/tests/b4_flag_error/ut_b4flags.py` | 11006 | c0bb82ccda491ef38a2842f74bfb8ef6 |
| `05_code/go2w_fault_rl/scripts/tests/ut_mavgdep.py` | 2946 | e9ee50dbd08822036a1d2d67419cee07 |
| `05_code/go2w_fault_rl/scripts/train/README.md` | 2263 | bc1ff1fc3b0cef390df4eb855b6f612a |
| `05_code/go2w_fault_rl/scripts/train/drift_cmp.py` | 2296 | f6e6f6c2321956396a97caa5da79f39b |
| `05_code/go2w_fault_rl/scripts/train/drift_launch.sh` | 827 | 6e9b0354eca75a63dee1ab9cd3cf6bd5 |
| `05_code/go2w_fault_rl/scripts/train/run_wfam.sh` | 2144 | 57ef77bf3b8405c014b3161ba74996aa |
| `05_code/go2w_fault_rl/scripts/train/run_wfam_c.sh` | 2146 | 6bb3c2805d15355bf602319a5cd37631 |
| `05_code/go2w_fault_rl/scripts/train/smoke_nobit.sh` | 646 | e584504f28091eac3c6d47e80e805801 |
| `05_code/go2w_fault_rl/scripts/video/README.md` | 1563 | 8cd2f83653a97b96235c4ec8b194c278 |
| `05_code/go2w_fault_rl/scripts/video/film.py` | 17002 | 906944055fa716c77c475546dd12ae0f |
| `05_code/go2w_fault_rl/scripts/video/paircheck.py` | 384 | 4c3928b315b2968ac5e5c405c4a0e515 |
| `05_code/go2w_fault_rl/scripts/video/patch_tree.py` | 1741 | fcd28b834e7d413146a2ef59d003acd0 |
| `05_code/go2w_fault_rl/scripts/video/perclass.py` | 1778 | c035b44096ebe74f05958ea66f58b701 |
| `05_code/go2w_fault_rl/scripts/video/run_all.sh` | 2329 | d536ff188c22b1e2eddd31233f51c725 |
| `05_code/go2w_fault_rl/scripts/video/select_classes.py` | 3877 | c10d7a73d77aa736c9b25f811a61ba2d |
| `05_code/go2w_fault_rl/scripts/video/showcase.py` | 10742 | 8a55b9ebfd25cf6254c49d976c309eaa |
| `05_code/go2w_fault_rl/scripts/video/vid_hooks.py` | 16806 | 07cb2a1ad6813629b8c80c2116de5e17 |
| `05_code/go2w_fault_rl/scripts/video/vidpipe.py` | 35810 | 4f7eaa4a1b1c3743edbbe6b8b956fd0a |
| `05_code/go2w_fault_rl/src/eval_tree/source/__init__.py` | 120 | 8c377dc6e4b858fe89e990c5875bebbe |
| `05_code/go2w_fault_rl/src/eval_tree/source/algs/__init__.py` | 185 | 745c850aea46ba912afa6765042f2180 |
| `05_code/go2w_fault_rl/src/eval_tree/source/algs/gram/__init__.py` | 207 | 2587273c1af84ec80086bed62c66970b |
| `05_code/go2w_fault_rl/src/eval_tree/source/algs/gram/gram_actor_critic.py` | 47610 | 7430f4116655e1983f51180b6b8ab8c5 |
| `05_code/go2w_fault_rl/src/eval_tree/source/algs/gram/gram_adversary.py` | 5311 | 4bd2b3a963fc5a8dd2de4f2f7a26843a |
| `05_code/go2w_fault_rl/src/eval_tree/source/algs/gram/gram_on_policy_runner.py` | 41862 | c21f05f0153625c366d32242f741430b |
| `05_code/go2w_fault_rl/src/eval_tree/source/algs/gram/gram_ppo.py` | 30512 | 1fba1724c806e179854a56b1cae2228c |
| `05_code/go2w_fault_rl/src/eval_tree/source/algs/gram/gram_rollout_storage.py` | 8846 | 7a5eb4148a81739992a34391b02172f7 |
| `05_code/go2w_fault_rl/src/eval_tree/source/algs/gram/legshare.py` | 7998 | b866b1172f056538ecf16efbab3d9125 |
| `05_code/go2w_fault_rl/src/eval_tree/source/algs/gram/rjf.py` | 1627 | 2ffd277159e488b6466bdab72a5e2558 |
| `05_code/go2w_fault_rl/src/eval_tree/source/ca_eval.py` | 134565 | 02e486708fc8b1b38a5fabac96a2d64b |
| `05_code/go2w_fault_rl/src/eval_tree/source/ca_eval_moe.py` | 139245 | 57a3375c109c7cd41557f9e745858518 |
| `05_code/go2w_fault_rl/src/eval_tree/source/ca_eval_orig1211.py` | 123171 | 4b241c1e95f5ec3fcce801916e65d6c5 |
| `05_code/go2w_fault_rl/src/eval_tree/source/ca_eval_vid.py` | 138074 | fd9d426de482908935d3be0f6399bb1b |
| `05_code/go2w_fault_rl/src/eval_tree/source/collect_enc.py` | 4551 | 77e81f5ab80d14e2c120e69d0b6d609c |
| `05_code/go2w_fault_rl/src/eval_tree/source/collect_hist.py` | 4255 | c1049cadcf1ebe6710059e6b9f7609d2 |
| `05_code/go2w_fault_rl/src/eval_tree/source/collect_trans.py` | 5403 | e15a027a89ae27cc5eaa199aaa3d94d4 |
| `05_code/go2w_fault_rl/src/eval_tree/source/compat/__init__.py` | 77 | 9aed746a6800ed2eb52de33c23074d87 |
| `05_code/go2w_fault_rl/src/eval_tree/source/compat/io.py` | 377 | d68341f32b00b46465dd969bc94de796 |
| `05_code/go2w_fault_rl/src/eval_tree/source/compat/rsl_rl_vecenv_v1.py` | 6890 | 6eabec8937ec24346c67290b9aabaa4e |
| `05_code/go2w_fault_rl/src/eval_tree/source/compat/runner_config.py` | 530 | 43e3279f883acc10d6cac6801d8def41 |
| `05_code/go2w_fault_rl/src/eval_tree/source/det_rule.py` | 21974 | 2c6aec79bc2d4db656d32f4795a4f9d4 |
| `05_code/go2w_fault_rl/src/eval_tree/source/envs/__init__.py` | 1042 | 873bfec851a62f3cc4aeca1a33b8e7d7 |
| `05_code/go2w_fault_rl/src/eval_tree/source/envs/context_env_wrapper.py` | 10579 | 51a1a991ddb94afb0dbb19daadeab1fe |
| `05_code/go2w_fault_rl/src/eval_tree/source/envs/envs_utils.py` | 19732 | 0faec7b7750ab42bff12c9206b26cb3d |
| `05_code/go2w_fault_rl/src/eval_tree/source/envs/go2w_assets.py` | 6867 | b7dc1a3496e647fc19f98ad9c83de94f |
| `05_code/go2w_fault_rl/src/eval_tree/source/envs/unitree_go2_cfg.py` | 4019 | 963e2821ea466dc428f088cffe150834 |
| `05_code/go2w_fault_rl/src/eval_tree/source/envs/unitree_go2_custom_env.py` | 14086 | f724474af33734e9565d8f1b81080e7a |
| `05_code/go2w_fault_rl/src/eval_tree/source/eval.py` | 4917 | b8c5aa1241fb99d3554bbd2d7b6f7e6f |
| `05_code/go2w_fault_rl/src/eval_tree/source/launcher.py` | 708 | 34acc488ea1287493a483f5f3ba46fa9 |
| `05_code/go2w_fault_rl/src/eval_tree/source/p0_eval.py` | 11533 | d0f3acaf8a784655cd9b22ceb24e739f |
| `05_code/go2w_fault_rl/src/eval_tree/source/screen_eval.py` | 7037 | 65661acf70924c6d835fce87a9cd3d55 |
| `05_code/go2w_fault_rl/src/eval_tree/source/screen_eval_v2.py` | 18206 | dcfd32ac1df0842d95ec5604f31b36cd |
| `05_code/go2w_fault_rl/src/eval_tree/source/train.py` | 4552 | e9083e6ddb2d662954a9c957134cc4c1 |
| `05_code/go2w_fault_rl/src/eval_tree/source/utils/__init__.py` | 120 | 8c377dc6e4b858fe89e990c5875bebbe |
| `05_code/go2w_fault_rl/src/eval_tree/source/utils/cli_utils.py` | 35948 | c24963b3a752cfcc512f9504497e3d1b |
| `05_code/go2w_fault_rl/src/eval_tree/source/utils/torch_utils.py` | 951 | b3d925e6b5135da08c65afe1762f9b3b |
| `05_code/go2w_fault_rl/src/eval_tree/source/w_eval.py` | 72975 | 4d3d8e9d6ef7244f38c19a51ae606408 |
| `05_code/go2w_fault_rl/src/eval_tree/source/w_play.py` | 46984 | 4b42072c22df876f8d35b7ca429e6091 |
| `05_code/go2w_fault_rl/src/eval_tree/source/wrench_util.py` | 2581 | ecda88379a8bedf5bf77a43a7c522501 |
| `05_code/go2w_fault_rl/src/train_tree/source/__init__.py` | 120 | 8c377dc6e4b858fe89e990c5875bebbe |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/__init__.py` | 185 | 745c850aea46ba912afa6765042f2180 |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/__init__.py` | 207 | 2587273c1af84ec80086bed62c66970b |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/c1c_sched.py` | 1715 | cd4adf8086ccd6e1e0cfed12a55403bc |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/clipfix.py` | 5017 | dd4ffc9ccec642e41f8ff2175e50266f |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/d1_train.py` | 6365 | 9d47c417c186e46142e5c55cfa70b6a9 |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/flag_delay.py` | 3203 | 8592bc1c850c54b4d651711b2d495bc3 |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/grad_meas.py` | 10630 | fa2dc80c4b9c7173886e180d7710874d |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/gram_actor_critic.py` | 40443 | 52435b80c892fe5b7479d090ff27442c |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/gram_adversary.py` | 5311 | 4bd2b3a963fc5a8dd2de4f2f7a26843a |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/gram_on_policy_runner.py` | 84118 | 04b99d9247000b68d762ced9d09b6977 |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/gram_ppo.py` | 71954 | a0282ce18a08c7a9dd31dc8ca897adce |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/gram_rollout_storage.py` | 10025 | c8c003fdf6042d49ad2e53b4705c5c74 |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/legshare.py` | 7998 | b866b1172f056538ecf16efbab3d9125 |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/m736.py` | 11130 | d54e4abfacbd265e4fa707f971e28ffd |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/noise_reset.py` | 908 | de454e4ba637625f780c1dc1c4b6d2df |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/pan.py` | 4221 | 5de79a5a4de8155c5fcbe4c5fca4496b |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/rjf.py` | 1627 | 2ffd277159e488b6466bdab72a5e2558 |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/sym_probe.py` | 1101 | 9f7a798e8e2e299ea971d8cc2fec0af9 |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/teach_pert.py` | 673 | 76315c835ee61377d54427b8be31f59f |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/vrho.py` | 5587 | f228ad54103c3a2a162af51d0f0b0742 |
| `05_code/go2w_fault_rl/src/train_tree/source/algs/gram/yu_assist.py` | 11431 | b418f89ca4b1641664656846c5941b57 |
| `05_code/go2w_fault_rl/src/train_tree/source/compat/__init__.py` | 77 | 9aed746a6800ed2eb52de33c23074d87 |
| `05_code/go2w_fault_rl/src/train_tree/source/compat/io.py` | 377 | d68341f32b00b46465dd969bc94de796 |
| `05_code/go2w_fault_rl/src/train_tree/source/compat/rsl_rl_vecenv_v1.py` | 6890 | 6eabec8937ec24346c67290b9aabaa4e |
| `05_code/go2w_fault_rl/src/train_tree/source/compat/runner_config.py` | 530 | 43e3279f883acc10d6cac6801d8def41 |
| `05_code/go2w_fault_rl/src/train_tree/source/envs/__init__.py` | 1042 | 873bfec851a62f3cc4aeca1a33b8e7d7 |
| `05_code/go2w_fault_rl/src/train_tree/source/envs/context_env_wrapper.py` | 13129 | 026bedbccc18b3dbacd632649123bce4 |
| `05_code/go2w_fault_rl/src/train_tree/source/envs/envs_utils.py` | 19732 | 0faec7b7750ab42bff12c9206b26cb3d |
| `05_code/go2w_fault_rl/src/train_tree/source/envs/fault_family.py` | 54989 | 3acede25df5290db6a1f4c900d61e130 |
| `05_code/go2w_fault_rl/src/train_tree/source/envs/go2w_assets.py` | 6867 | b7dc1a3496e647fc19f98ad9c83de94f |
| `05_code/go2w_fault_rl/src/train_tree/source/envs/plr_sampler.py` | 9013 | 6f86d2941a57959082ebb4284c345e5e |
| `05_code/go2w_fault_rl/src/train_tree/source/envs/unitree_go2_cfg.py` | 4019 | 963e2821ea466dc428f088cffe150834 |
| `05_code/go2w_fault_rl/src/train_tree/source/envs/unitree_go2_custom_env.py` | 15944 | f2860381612a55b1427d4565ffc44fb3 |
| `05_code/go2w_fault_rl/src/train_tree/source/eval.py` | 4917 | b8c5aa1241fb99d3554bbd2d7b6f7e6f |
| `05_code/go2w_fault_rl/src/train_tree/source/launcher.py` | 708 | 34acc488ea1287493a483f5f3ba46fa9 |
| `05_code/go2w_fault_rl/src/train_tree/source/screen_eval.py` | 7037 | 65661acf70924c6d835fce87a9cd3d55 |
| `05_code/go2w_fault_rl/src/train_tree/source/train.py` | 4552 | e9083e6ddb2d662954a9c957134cc4c1 |
| `05_code/go2w_fault_rl/src/train_tree/source/utils/__init__.py` | 120 | 8c377dc6e4b858fe89e990c5875bebbe |
| `05_code/go2w_fault_rl/src/train_tree/source/utils/cli_utils.py` | 35574 | 5bc3ab38fb5fd84b0065a71777783d1f |
| `05_code/go2w_fault_rl/src/train_tree/source/utils/torch_utils.py` | 951 | b3d925e6b5135da08c65afe1762f9b3b |
| `05_code/go2w_fault_rl/src/variants/a1_fair_control_train/source/algs/gram/gram_actor_critic.py` | 43892 | 11756a0b169ac678723f6611e2fc21a7 |
| `05_code/go2w_fault_rl/src/variants/b4_flag_error_eval/source/ca_eval.py` | 136070 | 29bdf93d095c9c855d3fffeb7a5c8772 |
| `05_code/go2w_fault_rl/src/variants/b4_flag_error_eval/source/flag_edit.py` | 2441 | 6c32b3b725c7ad2ebb456e60a3519a44 |
| `05_code/go2w_fault_rl/src/variants/video_eval/source/ca_eval.py` | 135446 | 1b0c1e93a5ac9b0cc3fc8a53684e5893 |
| `05_code/go2w_fault_rl/src/variants/video_eval/source/vid_hooks.py` | 16806 | 07cb2a1ad6813629b8c80c2116de5e17 |
| `05_code/go2w_fault_rl/tools/check_package.py` | 3532 | 8b9d7230d5b3f27917869d22c17d435e |
| `05_code/go2w_fault_rl/tools/desanitize.py` | 2431 | 47d4b49e59ec28da8b3f1cf64b25a690 |
| `05_code/go2w_fault_rl/upstream/UPSTREAM.md` | 3285 | 4737bd694543f9205a18938ca1fd2884 |
| `05_code/go2w_fault_rl/upstream/original_meta/CONTRIBUTING.upstream.md` | 340 | 4e056feba9153b193036d9743f872c90 |
| `05_code/go2w_fault_rl/upstream/original_meta/LICENSE.md` | 1581 | 3eb0667dcc3172875e1343ffb1fb531e |
| `05_code/go2w_fault_rl/upstream/original_meta/LICENSES/BSD-3-Clause.md` | 3273 | a17f07c705250ecf65e32e197bba1b04 |
| `05_code/go2w_fault_rl/upstream/original_meta/README.upstream.md` | 7462 | 5ae92416141d5ab4da14cb5fa60782c3 |
| `05_code/go2w_fault_rl/upstream/original_meta/environment.upstream.yaml` | 534 | f0f06b5de703cac494461f63e1795fad |
| `05_code/go2w_fault_rl/upstream/original_meta/reuse_dep5.txt` | 185 | e46ed6f92f0fc52fe86b9e9a9c243c40 |
| `05_code/go2w_fault_rl/upstream/patches/eval_tree.git_state.txt` | 2236 | b2e2d82587914b4bd0fdae9c6d4eed31 |
| `05_code/go2w_fault_rl/upstream/patches/eval_tree.vs_upstream_ea3f26c.tracked.diff` | 416245 | c0663ab8956ffd62b03b2c74bc18b5be |
| `05_code/go2w_fault_rl/upstream/patches/train_tree.git_state.txt` | 5679 | 05bcf7bdd9e29c61c7e1f10540a90f05 |
| `05_code/go2w_fault_rl/upstream/patches/train_tree.vs_upstream_ea3f26c.tracked.diff` | 599289 | 50582dee1b5f33d5aaef9e19d02f8c62 |
| `05_code/go2w_fault_rl/upstream/patches/variants/a1_fair_control.DIFF.patch` | 14128 | 713131a3536eccc4383844d2e67039c8 |
| `05_code/go2w_fault_rl/upstream/patches/variants/a1_qctl.diff` | 2999 | 7803ef255c715cd04c0e21dc51c28fa3 |
| `05_code/go2w_fault_rl/upstream/patches/variants/b4_flag_error.DIFF.patch` | 6489 | ea01fd9d545d31e7f89347af3a6ecba7 |
| `05_code/go2w_fault_rl/upstream/upstream_ea3f26c_files.txt` | 813 | df17c9d506310ced8fb4033a310e3989 |

## 06_results

| 相对路径 | 字节数 | MD5 |
|---|---:|---|
| `06_results/结果摘要.md` | 7667 | 5df661829fc38913e222642af3d152aa |

## （根目录）

| 相对路径 | 字节数 | MD5 |
|---|---:|---|
| `README.md` | 7554 | 601d4a2c69a2238cecd1184633ea6f10 |
