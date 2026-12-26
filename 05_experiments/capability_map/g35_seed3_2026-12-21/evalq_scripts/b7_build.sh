#!/bin/bash
# b7_build.sh -- NOT RUN, NOT QUEUED. Writes the B7 job files for every model read point listed in the plan whose dev line exists in ca_jobs_d1c.txt  # 运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值
# (the keys of seeds 3 / 4 appear when qctl queues their read point). Output: tmp/g35/B7_jobs/B7_all.txt (+ per-key files). Nothing is added to tmp/g35/evalq/jobs.txt.
# Plain networks (PHC): both sides (rep + mirror); LSC / MSYM: one side (rep).  Test set and held-out structure group for each model.
cd /path/to/ws/gram_innov; PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python; O=tmp/g35/B7_jobs; mkdir -p $O; : > $O/B7_all.txt
KEYS_LSC="R18LSC10000 R18LSCS210000 R18LSCS310000 R18LSCS410000 R18LSCS223499 R18LSCS323499 R18LSCS423499"
KEYS_MSYM="R18MSYM10000 R18MSYMS210000 R18MSYMS310000 R18MSYMS410000 R18MSYML23499 R18MSYMS323499 R18MSYMS423499"
KEYS_PHC="R18PHC9999 R18PHCS29999 R18PHCS310000 R18PHCS410000 R18PHCL23499 R18PHCS323499 R18PHCS423499"
for K in $KEYS_LSC $KEYS_MSYM $KEYS_PHC; do
  grep -q "^G1W_${K}_main0|" scripts/cmap/ca_jobs_d1c.txt || { echo "skip $K (no dev line yet)"; continue; }
  case " $KEYS_PHC " in *" $K "*) side=both;; *) side=rep;; esac
  { $PY tmp/g35/b7_gen.py $K test $side; $PY tmp/g35/b7_gen.py $K holdout $side; } > $O/$K.txt; cat $O/$K.txt >> $O/B7_all.txt; echo "$K side=$side lines=$(wc -l < $O/$K.txt)"
done
echo "total job lines: $(wc -l < $O/B7_all.txt)"
# M6 (code_review_b4): every output file is renamed *.LOCKED; after tmp/g35/D3A_DONE exists the main thread runs: for f in tmp/g35/B7_jobs/*.LOCKED; do mv $f ${f%.LOCKED}; done ; evalq.sh add refuses EQ_B7_* jobs while D3A_DONE is missing.
for f in $O/*.txt; do mv $f $f.LOCKED; done
