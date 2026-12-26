cd /path/to/ws/gram_innov; N=tmp/g35/evalq/evalq_new.sh; T=$PWD/tmp/g35/evalq_t2; rm -rf $T; mkdir -p $T; cp tmp/g35/evalq/evq_one.sh $T/; : > $T/fakeJF.txt  # 运行前需自行设置：把占位符 /path/to/ws 换成自己的值
export EVALQ_DIR=$T EVALQ_JF=$T/fakeJF.txt EVALQ_DRY=1 EVALQ_DRY_SLEEP=5 EVALQ_FAKE_EVALS=0 EVALQ_FAKE_OURS=0:0,1:0 EVALQ_NOCHECK=1 EVALQ_D3A=$T/D3A_DONE_TEST
printf "EQ_B7_test_x_1|ca|M|1|e|a|dep|15|B7\nEQ_X_1|ca|M|1|e|a|dep|20|T\nEQ_X_2|ca|M|1|e|a|dep|20|T\n" > $T/add1.txt
echo "--- add without gate file"; bash $N add $T/add1.txt
echo "--- jobs.txt ids:"; cut -d"|" -f1 $T/jobs.txt | tr "\n" " "; echo
touch $T/D3A_DONE_TEST; echo "--- add with gate file"; bash $N add $T/add1.txt; rm -f $T/D3A_DONE_TEST
setsid nohup bash $N run > $T/runner.out 2>&1 < /dev/null & sleep 28
echo "--- events"; cut -c21- $T/events.txt | grep -v "^WAIT"
touch $T/STOP; sleep 1
