"""Check that every English quote in the reading cards appears verbatim in the survey text.
Normalisation: lowercase, keep only [a-z0-9], so line breaks / hyphenation / spacing differences are ignored.
Quotes split on '...' / '…' are checked segment by segment."""
import re, sys, glob, os
TXT = r"C:/Users/RJ903/AppData/Local/Temp/claude/3539a96fb9884e79/0bbc2a4c-0f01-4670-a802-983c2a0caf69/scratchpad/survey_txt/"
CARDS = r"D:/LYY/Graduation_Project/04_research/survey_tree/cards/"
MAP = {
 "2020_zhao_sim2real": ["S_2009.13303.txt"],
 "2021_ibarz_howtotrain": ["S_2102.02915.txt"],
 "2022_moos_robustRL": ["S_moos2022.txt"],
 "2023_beck_metarl": ["S_2301.08028.txt"],
 "2024_ha_legged": ["S_2406.01152.txt"],
 "2024_tang_realworld_drl": ["S_2408.03539.txt"],
 "2025_gu_humanoid": ["S_2501.02116.txt"],
 "2026_aljalbout_realitygap": ["S_2510.20808.txt"],
 "2026_noninertial_legged": ["S_2604.20990.txt"],
 "2026_frontiers_quadruped": ["../frontiers2026/*.txt"],
}
def norm(s):
    s = s.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff").replace("ﬃ", "ffi")
    # drop hyphen at line end
    s = re.sub(r"-\s*\n\s*", "", s)
    return re.sub(r"[^a-z0-9]", "", s.lower())
QRE = re.compile(r'[“"]([^“”"]{25,})[”"]')
bad_total = 0
for card in sorted(glob.glob(CARDS + "*.CN.md")):
    key = os.path.basename(card).replace(".CN.md", "")
    srcs = []
    for p in MAP.get(key, []):
        srcs += glob.glob(TXT + p) + glob.glob(TXT + p.replace("S_", "R_"))
    if not srcs:
        print(f"[skip] {key}: no source text"); continue
    src = norm("\n".join(open(s, encoding="utf-8", errors="ignore").read() for s in srcs))
    text = open(card, encoding="utf-8").read()
    quotes = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.split("|")] if line.lstrip().startswith("|") else [line]
        for c in cells:
            for q in QRE.findall(c):
                if re.search(r"[A-Za-z]{4,}", q) and not re.search(r"[\u4e00-\u9fff]", q):
                    quotes.append(q)
    ok = bad = 0
    for q in quotes:
        segs = [norm(x) for x in re.split(r"\.\.\.|…|\[\.\.\.\]", q)]
        segs = [x for x in segs if len(x) >= 12]
        if segs and all(x in src for x in segs):
            ok += 1
        else:
            bad += 1; bad_total += 1
            print(f"  [FAIL] {key}: {q[:110]}")
    print(f"[{key}] quotes ok={ok} fail={bad}")
print("TOTAL FAIL", bad_total)
