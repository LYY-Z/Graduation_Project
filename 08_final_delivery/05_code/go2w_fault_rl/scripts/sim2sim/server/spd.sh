W=/path/to/ws/gram_innov/tmp/g35/watch.txt
snap() { grep "state active" $W | sed -E 's/^(\S+) .* it=([0-9]+).*/\1 \2/'; }
a=$(snap); t0=$(date +%s); sleep ${1:-100}; b=$(snap); t1=$(date +%s)
join <(echo "$a" | sort) <(echo "$b" | sort) | awk -v dt=$((t1 - t0)) '{printf "%s: %d it in %d s = %.3f s/it\n", $1, $3-$2, dt, dt/($3-$2)}'
uptime
