"""12-09 overnight (coordinator 20:55): keep the eval job file in priority order. Every 60 s, stable sort of the non-comment lines
of ca_jobs_ppshare.txt by class: 1 specialists (SPC_*), 2 teacher fine-tunes (TCH*), 3 PAF50, 4 PHC50 / PPC50, 5 MAG / MAF,
6 everything else. Done jobs (their .json exists) are skipped by the worker anyway; the worker re-reads the file top-down after
every job, so the next job taken is the highest-priority pending one. Replace is atomic (os.replace) and only done if the file
did not change while sorting. Stop: touch results/ca/STOP_QPRIO.  Usage: qprio.py <jobs file> <results dir>"""
import os, re, sys, time
J, RD = sys.argv[1], sys.argv[2]
RULES = [(1, r"^SPC_"), (2, r"^TCH"), (3, r"_PAF50$"), (4, r"_(PHC50|PPC50)$"), (5, r"_(MAG|MAF)(2k5|5k)$")]


def cls(line):
    if not line.strip() or line.startswith("#"):
        return 6
    jid = line.split("|", 1)[0]
    for c, rx in RULES:
        if re.search(rx, jid):
            return c
    return 6


while not os.path.exists(os.path.join(RD, "STOP_QPRIO")):
    try:
        st = os.stat(J); txt = open(J).read()
        lines = txt.splitlines()
        new = sorted(lines, key=cls)   # stable
        if new != lines:
            tmp = J + ".qp"
            open(tmp, "w").write("\n".join(new) + "\n")
            st2 = os.stat(J)
            if st2.st_mtime_ns == st.st_mtime_ns and st2.st_size == st.st_size:
                os.replace(tmp, J)
            else:
                os.remove(tmp)
    except Exception as ex:
        print("qprio error", ex, flush=True)
    time.sleep(60)
