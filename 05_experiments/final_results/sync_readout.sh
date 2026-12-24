#!/usr/bin/env bash
# sync_readout.sh -- copy one server readout directory into final_results/readout_<date><letter>/, update LATEST.txt, diff it against the previous LATEST.
#
# usage (Git Bash):
#   export SYNC_WRAPPER=<local script that runs its single argument as a shell command on the server and prints the output>
#   export SYNC_REMOTE_DIR=<server directory that holds the out_* readout directories (.../tmp/g35/readout)>
#   bash sync_readout.sh out_YYYYmmdd_HHMM          # the newest name is in <SYNC_REMOTE_DIR>/LATEST_SERVER.txt
# No server address, account or password is stored here.  RESULTS_DIGEST.CN.md is NOT edited: update it by hand from the diff.
set -euo pipefail
: "${SYNC_WRAPPER:?set SYNC_WRAPPER to the remote-command wrapper script}"
: "${SYNC_REMOTE_DIR:?set SYNC_REMOTE_DIR to the server readout directory}"
OUT="${1:?usage: sync_readout.sh out_YYYYmmdd_HHMM}"
[[ "$OUT" =~ ^out_[A-Za-z0-9_]+$ ]] || { echo "bad directory name: $OUT" >&2; exit 2; }
HERE="$(cd "$(dirname "$0")" && pwd)"
PREV="$(tr -d '\r\n' < "$HERE/LATEST.txt" 2>/dev/null || true)"
if done_in=$(grep -lx "$OUT" "$HERE"/readout_*/SOURCE.txt 2>/dev/null); then echo "already synced: $done_in" >&2; exit 2; fi

TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
TO="${TO:-110}" bash "$SYNC_WRAPPER" "cd '$SYNC_REMOTE_DIR' && test -f $OUT/ALL_TABLES.md -a -f $OUT/RUN_INFO.txt && echo B64BEGIN && tar -czf - -C $OUT . | base64 -w0 && echo && echo B64END" > "$TMP/raw"
sed -n '/^B64BEGIN/,/^B64END/p' "$TMP/raw" | sed '1d;$d' | tr -cd 'A-Za-z0-9+/=' > "$TMP/b64"
[ -s "$TMP/b64" ] || { echo "nothing received (directory missing or incomplete?)" >&2; cat "$TMP/raw" | head -5 >&2; exit 1; }
base64 -d "$TMP/b64" > "$TMP/a.tgz"
mkdir "$TMP/x"; tar --force-local -xzf "$TMP/a.tgz" -C "$TMP/x"
[ -f "$TMP/x/ALL_TABLES.md" ] || { echo "incomplete copy" >&2; exit 1; }

DATE="$(sed -n 's/^time \([0-9-]\{10\}\).*/\1/p' "$TMP/x/RUN_INFO.txt")"
[ -n "$DATE" ] || { echo "no date in RUN_INFO.txt" >&2; exit 1; }
NEW=""
for L in {a..z}; do [ -e "$HERE/readout_$DATE$L" ] || { NEW="readout_$DATE$L"; break; }; done
[ -n "$NEW" ] || { echo "no free letter for $DATE" >&2; exit 1; }
mv "$TMP/x" "$HERE/$NEW"
printf '%s\n' "$OUT" > "$HERE/$NEW/SOURCE.txt"

if [ -n "$PREV" ] && [ -d "$HERE/$PREV" ]; then
  PYTHONIOENCODING=utf-8 python -I -X utf8 - "$HERE/$PREV" "$HERE/$NEW" <<'PY' | tee "$HERE/$NEW/DIFF_vs_previous.txt"
import csv, os, sys
old, new = sys.argv[1:]
KEYS = {"编号", "条款", "网络", "读点", "种子", "数据键", "指标", "k", "比较", "条件", "条件/读点", "方法", "底座", "运行", "臂", "键", "量"}
EMPTY = ("", "待数据")
def load(p):
    rows = list(csv.reader(open(p, encoding="utf-8-sig")))
    head, out, seen = rows[0], {}, {}
    idx = [i for i, h in enumerate(head) if h in KEYS] or [0]
    for r in rows[1:]:
        k = tuple(r[i] for i in idx if i < len(r))
        seen[k] = seen.get(k, 0) + 1
        out[k + (seen[k],)] = dict(zip(head, r))
    return out
changed, filled, gone, same = [], {}, [], 0
for f in sorted(x for x in os.listdir(old) if x.endswith(".csv")):
    if not os.path.exists(os.path.join(new, f)):
        gone.append(f"{f}: file missing"); continue
    A, B = load(os.path.join(old, f)), load(os.path.join(new, f))
    for k, a in A.items():
        had = any(v not in EMPTY for h, v in a.items() if h not in KEYS)
        b = B.get(k)
        if b is None:
            if had and not all(v in EMPTY or h in KEYS for h, v in a.items()) and "待数据" not in a.values():
                gone.append(f"{f} {k[:-1]}: row missing")
            continue
        for h, v in a.items():
            w = b.get(h, "")
            if v == w:
                same += v not in EMPTY
            elif v in EMPTY:
                filled[f] = filled.get(f, 0) + 1
            else:
                changed.append(f"{f} {k[:-1]} [{h}]: {v} -> {w}")
    n = sum(1 for k in B if k not in A)
    if n:
        filled[f] = filled.get(f, 0) + n
print(f"compare {os.path.basename(old)} -> {os.path.basename(new)}: unchanged non-empty cells {same}; changed {len(changed)}; missing {len(gone)}")
print("newly filled cells / new rows:", ", ".join(f"{f}({n})" for f, n in filled.items()) or "none")
for s in changed + gone:
    print("  " + s)
PY
fi
printf '%s\n' "$NEW" > "$HERE/LATEST.txt"
echo "synced $OUT -> $NEW (LATEST.txt updated). Now update RESULTS_DIGEST.CN.md by hand."
