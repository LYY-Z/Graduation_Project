"""12-11 S7.47 (coordinator rule): after every eval batch, check that each result json's recorded checkpoint is the one its job asked for.
Wanted = '--checkpoint X' in the job line's args field if present, else the cm_models.txt checkpoint of the job's model key.
Usage: ckcheck.py [--requeue]   (from gram_innov). Prints checked / mismatch counts and each mismatch (id|model|wanted|got).
--requeue: for each mismatch append a corrected job '<id with model key K -> K + "r">' with explicit --checkpoint, and the alias
model 'K r' to cm_models.txt (same run, same checkpoint). Old files are kept.
"""
import glob, json, os, re, sys

I = "/data3/robotic_dog/lyy_ws/gram_innov"; SC = I + "/scripts/cmap"; RD = I + "/results/ca"
cm = {}
for l in open(SC + "/cm_models.txt"):
    p = l.strip().split("|")
    if len(p) >= 5 and not l.startswith("#"):
        cm[p[0]] = p
jobs = {}; jfile = {}
for f in sorted(glob.glob(SC + "/*jobs*.txt")):
    if ".bak" in f:
        continue
    for l in open(f, errors="ignore"):
        p = l.rstrip("\n").split("|")
        if len(p) >= 7 and p[1] == "ca":
            jobs[p[0]] = p; jfile[p[0]] = f
bad = []; n = 0
for j in sorted(glob.glob(RD + "/*.json")):
    id_ = os.path.basename(j)[:-5]
    if id_ not in jobs or jobs[id_][2] not in cm:
        continue
    try:
        got = os.path.basename(json.load(open(j)).get("checkpoint", ""))
    except Exception:
        continue
    m = re.search(r"--checkpoint\s+(\S+)", jobs[id_][5])
    want = os.path.basename(m.group(1)) if m else cm[jobs[id_][2]][4]
    n += 1
    if got != want:
        bad.append((id_, jobs[id_][2], want, got))
print(f"checked {n} mismatch {len(bad)}")
for b in bad:
    print("|".join(b))
if "--requeue" in sys.argv:
    J = SC + "/ca_jobs_ppshare.txt"; have = {l.split("|")[0] for l in open(J) if "|" in l}
    with open(SC + "/cm_models.txt", "a") as fm, open(J, "a") as fj:
        for id_, K, want, got in bad:
            if re.search(r"--checkpoint", jobs[id_][5]):
                continue
            KR = K + "r"
            if KR not in cm:
                p = list(cm[K]); p[0] = KR; fm.write("|".join(p) + "\n"); cm[KR] = p
            nid = re.sub(r"(^|_)" + re.escape(K) + r"(?=_|$)", lambda x: x.group(1) + KR, id_, count=1)
            if nid == id_ or nid in have:
                continue
            p = list(jobs[id_]); p[0] = nid; p[2] = KR; p[5] = (p[5] + " " if p[5] else "") + "--checkpoint " + want
            fj.write("|".join(p) + "\n"); have.add(nid); print("queued", nid, want)
