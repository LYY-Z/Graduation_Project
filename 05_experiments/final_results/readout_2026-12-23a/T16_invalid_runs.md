### 无效运行附录（不进入任何比较；3.2b 要求正文一句话 + 附录列读数）

| 运行 | 读点 | 数据键 | 判定 | none | k1 | k2 | k3 | k4 |
|---|---|---|---|---|---|---|---|---|
| go2w_r18phc_s3 | 5000 | R18PHCS35000 | INVALID | 0.7143 | 0.6080 | 0.4087 | 0.1922 | 0.0758 |
| go2w_r18phc_s3 | 10000 | R18PHCS310000 | INVALID | 0.7278 | 0.6238 | 0.4405 | 0.2314 | 0.1078 |
| go2w_r18phc_s5 | 5000 | R18PHCS55000 | INVALID | 0.7245 | 0.5780 | 0.3880 | 0.2057 | 0.0961 |
| go2w_r18phc_s5 | 10000 | R18PHCS510000 | INVALID | 0.7490 | 0.6230 | 0.4256 | 0.2285 | 0.1029 |

判定记录（只含无故障类）：go2w_r18phc_s3 key=R18PHCS310000 none_class=0.7278 (n=4000) ref_plain_mean=0.9699 (refs: go2w_r18phc_s1,go2w_r18phc_s2) diff=-0.2421 REL(|diff|<=0.05)=FAIL ABS(>=0.90)=FAIL HEALTH=PASS [events500/1000/2500=ok/ok/ok traceback=0 clipfix_lines=>0 gradnorm_lines=>0] => INVALID (REL+ABS) ／ go2w_r18phc_s5 key=R18PHCS510000 none_class=0.7490 (n=4000) ref_plain_mean=0.9679 (refs: go2w_r18phc_s1,go2w_r18phc_s2,go2w_r18phc_s4) diff=-0.2189 REL(|diff|<=0.05)=FAIL ABS(>=0.90)=FAIL HEALTH=PASS [events500/1000/2500=ok/ok/ok traceback=0 clipfix_lines=>0 gradnorm_lines=>0] => INVALID (REL+ABS)
