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
 # neighbouring-field surveys (05_neighbor_fields.CN.md)
 "N1_2020_abbaspour_aftc": ["S_abbaspour2020.txt"],
 "N1_2026_sheikhi_fdi": ["S_sheikhi2026.txt"],
 "N1_2025_airev_robotftc": ["S_airev2025.txt"],
 "N2_2023_blaha_controlallocation": ["S_blaha2023.txt"],
 "N2_2021_stolte_vehicleftc": ["S_A_2103.13671.txt"],
 "N6_2021_fourlas_uavftc": ["S_fourlas2021.txt"],
 "N3_2020_chatzilygeroudis_fewtrials": ["S_A_1807.02303.txt", "S_A_2012.04322.txt"],
 "N3_2017_zhang_resilient": ["S_zhang2017resilient.txt"],
 "N3_2024_quamar_manipulatorftc": ["S_A_2402.02980.txt"],
 "N4_2015_garcia_saferl": ["S_garcia2015.txt"],
 "N4_2022_brunke_safelearning": ["S_A_2108.06266.txt"],
 "N4_2024_hsu_safetyfilter": ["S_A_2309.05837.txt"],
 "N5_2022_lockwood_uncertaintyrl": ["S_A_2208.09052.txt"],
 "N5_2022_sinha_systemood": ["S_A_2212.14020.txt"],
 # 2026 additions
 "2026_frey_legged_scirob": ["S_G0_Frey_legged_SciRob.txt"],
 "N5_2026_physicalai": ["S_G0_PhysicalAI_survey.txt"],
 "N2_2026_milz_ndi": ["S_N2_Milz_Looye_NDI.txt"],
 "N4_2026_wang_safetycert": ["S_N4_Wang_Bansal_HJ_CBF.txt"],
 "N5_2026_nofreechecker": ["S_N5_NoFreeChecker.txt"],
 "N6_2026_zheng_contingency": ["S_N6_Zheng_contingency_AV.txt"],
 # 2026-12-06 full-text batch (student downloads; text in ../ft1206/, Pxx numbering in ft1206/index.txt)
 "2022_bjelonic_wheeledlegged": ["../ft1206/S_P01.txt"],
 "N1_2026_pillai_robotpdm": ["../ft1206/S_P02.txt"],
 "N6_2026_aner_uavftc": ["../ft1206/S_P03.txt"],
 "N4_2026_robey_contextsafety": ["../ft1206/S_P05.txt"],
 "N1_2003_zhang_reconfigftc": ["../ft1206/S_P06.txt"],
 "N2_2013_johansen_controlallocation": ["../ft1206/S_P07.txt"],
 "N6_2026_wang_wheelforce": ["../ft1206/S_P08.txt"],
 "N1_2016_blanke_textbook": ["../ft1206/S_P09.txt"],
 "2026_gu_humanoid_scirob": ["../ft1206/S_P10.txt"],
 "P_2026_ftwbc": ["../ft1206/S_P11.txt"],
 "N3_2026_french_manipulatorfd": ["../ft1206/S_P12.txt"],
 "N6_2026_liu_inwheelmotor": ["../ft1206/S_P13.txt"],
 "N1_2015_yu_safetyftc": ["../ft1206/S_P14.txt"],
 "P_2002_yang_ftgaits": ["../ft1206/S_P15.txt"],
 "2026_cao_humanoid_unstructured": ["../ft1206/S_P16.txt"],
 "2026_kurniawan_perceptive": ["../ft1206/S_P17.txt"],
 "N4_2026_manchester_nnloop": ["../ft1206/S_P18.txt"],
 "P_2026_moe_ftloco": ["../ft1206/S_P19.txt"],
 "N1_2018_khalastchi_robotfdd": ["../ft1206/S_P20.txt"],
 "N1_2026_noun_rlftc": ["../ft1206/S_P21.txt"],
 "P_2026_sgcpg": ["../ft1206/S_P22.txt"],
}
# Frey card upgraded to the official Science Robotics PDF on 2026-12-06 (old author-version text kept as fallback)
# 2026-12-06 night: Liu RA-L 2025, Rohrs 1985 (OCR), Hespanha 2003 (Yale copy)
MAP["P_2025_liu_gruftc"] = ["../ft1206b/S_liu.txt"]
MAP["NC_1985_rohrs_adaptive"] = ["../ft1206b/S_rohrs.txt"]
MAP["NC_2003_hespanha_switching"] = ["../hespanha/y_S.txt"]
MAP["2026_frey_legged_scirob"] = ["../ft1206/S_P04.txt", "S_G0_Frey_legged_SciRob.txt"]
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
            print(f"  [FAIL] {key}: {q[:110]}".encode("ascii","replace").decode())
    print(f"[{key}] quotes ok={ok} fail={bad}")
print("TOTAL FAIL", bad_total)
