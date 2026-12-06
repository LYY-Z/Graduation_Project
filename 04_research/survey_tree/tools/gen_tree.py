# -*- coding: utf-8 -*-
"""Generate Mermaid blocks for every round + final tree + self-contained HTML from tree_data.py and details.py."""
import json, os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
td = load("tree_data"); dt = load("details")
B, N, R = td.BRANCHES, td.NODES, td.ROUNDS
MARK = {"open": "🔴", "part": "🟡", "done": "✅"}
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "gen_out")
os.makedirs(OUT, exist_ok=True)

def state_upto(k):
    present, status, stars, first = set(), {}, set(), {}
    for i, r in enumerate(R[:k + 1]):
        for n in r["new"]:
            present.add(n); first.setdefault(n, r["id"])
        status.update(r["status"]); stars |= r["star"]
    return present, status, stars, first

def label(n, status, stars, newset):
    lab = N[n][0]
    m = ""
    if N[n][2] == "L" and n in status: m += " " + MARK[status[n]]
    if n in stars: m += " ⭐"
    if n in newset: m += " 🆕"
    return lab + m

def cls(n, status):
    if N[n][2] == "M": return "meth"
    return {"open": "open", "part": "part", "done": "done"}[status.get(n, "open")]

CLASSDEF = ["    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222",
            "    classDef open fill:#ffe1e1,stroke:#c62828,color:#222",
            "    classDef part fill:#fff6cc,stroke:#b58900,color:#222",
            "    classDef done fill:#dcf5dc,stroke:#2e7d32,color:#222",
            "    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold"]

R10_NEW = next(r["new"] for r in R if r["id"] == "R10")
# 2026-12-07: nodes first grown in R13 (primary papers for the two new leads + thin-branch surveys) are also marked 🆕 in the final diagrams
R10_NEW = R10_NEW | next((r["new"] for r in R if r["id"] == "R13"), set())

def mermaid(k, branches=None, root=True, newset=None):
    present, status, stars, first = state_upto(k)
    if newset is None: newset = R[k]["new"]
    lines = ["```mermaid", "graph LR"]
    if root: lines.append('    ROOT["学习型足式运动控制 适应 鲁棒 恢复"]')
    used = [b for b in B if (branches is None or b in branches) and any(N[n][1] == b for n in present)]
    for b in used:
        lines.append(f'    {b}["{B[b]}"]')
        if root: lines.append(f"    ROOT --> {b}")
    for n in N:  # keep declared order
        if n not in present or N[n][1] not in used: continue
        lines.append(f'    {n}["{label(n, status, stars, newset)}"]')
        arrow = "-->" if N[n][2] == "M" else "-.->"
        lines.append(f"    {N[n][1]} {arrow} {n}")
    lines += CLASSDEF
    for b in used: lines.append(f"    class {b} br")
    for n in N:
        if n in present and N[n][1] in used: lines.append(f"    class {n} {cls(n, status)}")
    lines.append("```")
    return "\n".join(lines)

# ---- round diagrams
with open(os.path.join(OUT, "rounds.md"), "w", encoding="utf-8") as f:
    for k, r in enumerate(R):
        f.write(f"<!-- {r['id']} -->\n" + mermaid(k) + "\n\n")
# ---- final diagrams per branch
K = len(R) - 1
with open(os.path.join(OUT, "final.md"), "w", encoding="utf-8") as f:
    # 🆕 in the final diagrams keeps its original meaning: first appeared in R10 (primary-paper round).
    # NB-branch nodes come from the side round R11 and are recognisable by their branch.
    f.write("<!-- overview without NB -->\n" + mermaid(K, branches=set(B) - {"NB"}, newset=R10_NEW) + "\n\n")
    f.write("<!-- overview with NB -->\n" + mermaid(K, newset=R10_NEW) + "\n\n")
    for b in B:
        f.write(f"<!-- branch {b} -->\n" + mermaid(K, branches={b}, root=False, newset=R10_NEW) + "\n\n")

# ---- status history table
present, status, stars, first = state_upto(K)
hist = {}
for n in N:
    row = []
    for k, r in enumerate(R):
        p, s, st, _ = state_upto(k)
        if n not in p: row.append("·"); continue
        cell = MARK.get(s.get(n), "●") if N[n][2] == "L" else "●"
        if n in r["new"]: cell += "🆕"
        if n in r["star"]: cell += "⭐"
        row.append(cell)
    hist[n] = row
with open(os.path.join(OUT, "history.md"), "w", encoding="utf-8") as f:
    f.write("| 节点 | " + " | ".join(r["id"] for r in R) + " |\n|---|" + "---|" * len(R) + "\n")
    for n in N:
        f.write(f"| {N[n][0]} | " + " | ".join(hist[n]) + " |\n")

# ---- HTML
data = {"branches": B, "nodes": {}, "rounds": [{"id": r["id"], "year": r["year"], "title": r["title"]} for r in R]}
for n, (lab, b, kind) in N.items():
    d = dt.DETAILS.get(n, {})
    data["nodes"][n] = dict(label=lab, branch=b, kind=kind, status=status.get(n) if kind == "L" else None,
                            star=n in stars, first=first[n], history=hist[n], **d)
html = open(os.path.join(HERE, "tree_template.html"), encoding="utf-8").read()
html = html.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
with open(os.path.join(OUT, "final_tree.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("ok", OUT)
