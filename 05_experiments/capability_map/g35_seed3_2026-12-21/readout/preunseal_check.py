#!/usr/bin/env python3
"""preunseal_check.py -- mechanical check list before un-sealing.  Prints only 齐 / 不齐 and counts.  It never opens an evaluation array and never prints a success rate 【运行前需自行设置：把占位符 /path/to/home_ws、/path/to/datadisk 换成自己的值】
(of evaluation files it looks at existence / size / lock / fail counter, and of their logs only at whether 'Traceback' occurs).
Writes PREUNSEAL_REPORT.txt and KEY_REGISTRY.tsv (plan 3.5: key, checkpoint path, md5) next to this script's directory in tmp/g35/readout/."""
import os, sys, glob, json, time, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ro_lib as L

I, G = L.ROOT, L.G35
OUT = []
def p(s=""):
    print(s); OUT.append(s)
def item(name, ok, detail=""):
    p(f"[{'齐' if ok else '不齐'}] {name}" + (f" — {detail}" if detail else ""))
    return ok

TBF = f"{G}/readout/tb_cache.json"
TBC = json.load(open(TBF)) if os.path.exists(TBF) else {}
def has_traceback(log):
    if not os.path.exists(log):
        return None
    st = os.stat(log); k = f"{log}|{st.st_size}|{int(st.st_mtime)}"
    if k not in TBC:
        TBC[k] = subprocess.run(["grep", "-a", "-q", "Traceback", log]).returncode == 0
    return TBC[k]
def nfail(f):
    try: return int(open(f).read().strip() or 0)
    except Exception: return 0

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    man = L.build_manifest()
    V = L.verdicts()
    p(f"解封前检查清单  {L.now()}  （只打印齐/不齐，不含任何成功率）")
    p(f"解封标记 tmp/g35/RULES_FROZEN.txt: {'存在（已解封）' if L.marker() else '不存在（封存中）'}")
    p("\n== 1. 运行有效性（3.2 / 3.2b） ==")
    for arm, lab, blocking in (("LSC", "主对比 四腿共用", True), ("MSYM", "主对比 普通加对称", True), ("PHC", "主对比 普通网络", True),
                               ("A1", "T3 公平对照", False), ("FIX", "T4", False), ("NOBIT", "T5a", False), ("KP", "T5b", False)):
        rows = [x for x in man if x["arm"] == arm and x["rp"] == 10000]
        desc = ", ".join(f"种子{x['seed']}{'(替补' + str(x['replaces']) + ')' if x['replaces'] else ''}:" + {"ok": "有效", "invalid": "无效(按3.2b处理)", "pending_validity": "未判定", "cut": "按日程砍掉",
                                                                                                "replacement_not_queued": "替补未排队"}[x["status"]] for x in rows)
        n = sum(x["status"] == "ok" for x in rows)
        pend = [x for x in rows if x["status"] in ("pending_validity", "replacement_not_queued")]
        item(f"{lab}（有效种子 {n} 个）" + ("" if blocking else " [不阻塞 H1/H2]"), not pend, desc)

    p("\n== 2. 读点评测文件（9 个开发集块：json+npz、无锁、无两次失败、日志无 Traceback） ==")
    def point_state(x):
        miss, bad = 0, 0
        for b in L.BL:
            i = f"G1W_{x['key']}_{b}"
            if not L.files_ready(f"{L.CA}/{i}"):
                miss += 1
            if nfail(f"{L.CA}/.fail/{i}") >= 2:
                bad += 1
            if has_traceback(f"{I}/logs_console/ca/{i}.log") and not L.files_ready(f"{L.CA}/{i}"):
                bad += 1
        tb = sum(bool(has_traceback(f"{I}/logs_console/ca/G1W_{x['key']}_{b}.log")) for b in L.BL if x["key"] not in L.OLD_KEYS)
        return miss, bad, tb
    groups = [("H1 主对比 10000 轮", ("LSC", "MSYM", "PHC"), (10000,)), ("H2 第 23499 轮", ("LSC", "MSYM", "PHC"), (23499,)),
              ("长训练其余读点 5000/14500/19000", ("LSC", "MSYM", "PHC"), (5000, 14500, 19000)), ("T3 A1", ("A1",), (5000, 10000)),
              ("T4", ("FIX",), (5000, 10000)), ("T5a", ("NOBIT",), (5000, 10000)), ("T5b", ("KP",), (5000, 10000)), ("B6 文献臂旧读点", ("PANC", "PANCL", "PLRK", "AUG", "MML"), L.RPS)]
    for name, arms, rps in groups:
        rows = [x for x in man if x["arm"] in arms and x["rp"] in rps and x["status"] not in ("invalid", "cut")]
        st = [(x, point_state(x)) for x in rows]
        short = [f"{x['key']}(缺{m}块" + (f",坏{b}" if b else "") + (f",日志Traceback {t}" if t else "") + ")" for x, (m, b, t) in st if m or b or t]
        item(name, not short, f"{len(rows) - len(short)}/{len(rows)} 个读点齐" + ("；缺：" + " ".join(short[:12]) + (f" …共{len(short)}个" if len(short) > 12 else "") if short else ""))

    p("\n== 3. 积压评测（B3 / B4 / B5 / B7） ==")
    J = {}
    jf = f"{G}/evalq/jobs.txt"
    if os.path.exists(jf):
        for l in open(jf, errors="replace"):
            f = l.rstrip("\n").split("|")
            if len(f) >= 9 and f[0].startswith(("EQ_B3_", "EQ_B4_", "EQ_B4P_", "EQ_B5_", "EQ_B7_")):
                J[f[0]] = f
    skipped = {i for i, f in J.items() if f[2].startswith("R18PHCS3")}   # plain seed 3 judged invalid -> its B3 jobs were marked skipped
    for tag, pre in (("B3 镜像一侧", "EQ_B3_"), ("B4 延迟/误报/检测器(LSC,普通)", "EQ_B4_"), ("B4 第二阶段(MSYM+漏报/错位)", "EQ_B4P_"), ("B5 敏感性", "EQ_B5_"), ("B7 测试集", "EQ_B7_")):
        ids = [i for i in J if i.startswith(pre) and i not in skipped]
        if not ids:
            item(tag, False, "尚未排队" + ("（要等 D3A_DONE；不阻塞第一次解封）" if pre == "EQ_B7_" else "")); continue
        done = [i for i in ids if L.files_ready(f"{G}/evalq/out/{i}")]
        ff = [i for i in ids if i not in done and nfail(f"{G}/evalq/fail/{i}") >= 2]
        tb = [i for i in done if has_traceback(f"{G}/evalq/logs/{i}.log")]
        item(tag, len(done) == len(ids) and not tb, f"{len(done)}/{len(ids)} 完成，两次失败 {len(ff)}，已完成作业日志含 Traceback {len(tb)}")
    pend_b3 = [k for k in ("R18PHCS410000", "R18PHCS510000", "R18PHCS423499", "R18PHCS523499") if not any(i.startswith(f"EQ_B3_{k}_") for i in J)]
    item("B3 普通网络新种子作业已追加", not pend_b3, "" if not pend_b3 else "未追加：" + " ".join(pend_b3))

    p("\n== 4. B4 第二阶段核对（S-B4-7、副本代码比对） ==")
    f = f"{G}/b4_patch/P2_FINAL_REPORT.txt"
    txt = open(f, encoding="utf-8").read() if os.path.exists(f) else ""
    item("P2_FINAL_REPORT.txt 已写且通过（M4 副本比对 + M2 逐作业日志核对）", "RESULT: PASS" in txt, "" if "RESULT: PASS" in txt else ("未写" if not txt else "见该文件"))

    p("\n== 5. 冻结记录“解封前必须完成”逐条 ==")
    man_items = {}
    mf = f"{G}/readout/MANUAL_ITEMS.txt"
    if os.path.exists(mf):
        for l in open(mf, encoding="utf-8"):
            if l.strip() and not l.startswith("#"):
                n, s, note = (l.rstrip("\n").split("|") + ["", ""])[:3]; man_items[n] = (s, note)
    d = f"{G}/DRIFT_CHECK.txt"
    item("5 代码偏移核对通过(3.0b)", os.path.exists(d) and "Result: CONSISTENT" in open(d, errors="replace").read(), "DRIFT_CHECK.txt")
    for n, name in (("6", "6 低指令异常分析 B2-1 做完并登记"), ("7", "7 作者确认 4.8 或明确接受默认口径")):
        s, note = man_items.get(n, ("未完成", "MANUAL_ITEMS.txt 无此项"))
        item(name + "（人工登记项）", s == "完成", note)
    bk = "/path/to/home_ws/g35_backup/bk30"
    okb = os.path.exists(f"{bk}/MD5SUMS") and os.stat(bk).st_dev != os.stat(I).st_dev
    age = (time.time() - os.path.getmtime(f"{bk}/MD5SUMS")) / 60 if os.path.exists(f"{bk}/MD5SUMS") else -1
    item("8 备份不在 /path/to/datadisk 且在更新", okb and 0 <= age < 120, f"{bk}，清单 {age:.0f} 分钟前更新" if okb else "路径不存在或与数据盘同一设备")
    nov, notyet = [], []
    for x in man:
        if x["rp"] != 10000 or x["key"] in L.OLD_KEYS or x["status"] == "cut":
            continue
        if x["run"] in V:
            continue
        (nov if all(L.files_ready(f"{L.CA}/G1W_{x['key']}_{b}") for b in L.BL) else notyet).append(x["run"])
    item("9 已到 10000 轮的新运行都有有效性判定", not nov, ("缺判定：" + " ".join(nov) if nov else "") + (f"尚未到读点 {len(notyet)} 个运行：" + " ".join(r.replace("go2w_r18", "") for r in notyet) if notyet else ""))
    rl = f"{G}/readout/READ_LOG.txt"
    item("解封读数记录为空（尚无人用本脚本解封读过）", not os.path.exists(rl) or L.marker(), "")

    p("\n== 6. 读点存档登记（3.5：键、路径、md5） ==")
    cm = {}
    if os.path.exists(f"{I}/scripts/cmap/cm_models.txt"):
        for l in open(f"{I}/scripts/cmap/cm_models.txt"):
            f = l.rstrip("\n").split("|")
            if len(f) >= 5:
                cm[f[0]] = f
    cache = {}
    reg = f"{G}/readout/KEY_REGISTRY.tsv"
    if os.path.exists(reg):
        for l in open(reg, encoding="utf-8").read().splitlines()[1:]:
            c = l.split("\t"); cache[(c[1], c[2], c[3])] = c[4]
    rows, miss = [], []
    for x in sorted({(x["key"], x["arm"], x["seed"], x["rp"], x["status"]) for x in man}):
        key = x[0]; path = ""; h = ""
        if key in cm:
            dirs = sorted(glob.glob(f"{I}/runs/unitree_go2w_custom/*_{cm[key][1]}"))
            if dirs:
                path = f"{dirs[-1]}/{cm[key][4]}"
        if path and os.path.exists(path):
            st = os.stat(path); ck = (path, str(st.st_size), str(int(st.st_mtime)))
            h = cache.get(ck) or L.md5(path)
            rows.append([key, path, str(st.st_size), str(int(st.st_mtime)), h, x[1], str(x[2]), str(x[3]), x[4]])
        elif x[4] not in ("cut", "invalid"):
            miss.append(key)
    with open(reg, "w", encoding="utf-8") as f:
        f.write("key\tcheckpoint\tsize\tmtime\tmd5\tarm\tseed\trp\tstatus\n" + "".join("\t".join(r) + "\n" for r in rows))
    item("清单内每个读点的检查点存在并已记 md5", not miss, f"登记 {len(rows)} 个（KEY_REGISTRY.tsv）" + (f"；缺 {len(miss)} 个：" + " ".join(miss[:8]) + (" …" if len(miss) > 8 else "") if miss else ""))

    p("\n== 7. 读数脚本自检 ==")
    r = subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ro_test.py")], capture_output=True, text=True)
    item("判读单元测试与硬门测试", r.returncode == 0, (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1])

    json.dump(TBC, open(TBF, "w"))
    open(f"{G}/readout/PREUNSEAL_REPORT.txt", "w", encoding="utf-8").write("\n".join(OUT) + "\n")

if __name__ == "__main__":
    main()
