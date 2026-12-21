import re
t = open("RESULTS_template.md", encoding="utf8").read()
def sub(m):
    name = m.group(1)
    fn = "out/tbl_repro.md" if name == "repro" else f"out/tbl_{name}.md"
    return open(fn, encoding="utf8").read().rstrip("\n")
t = re.sub(r"\{\{(\w+)\}\}", sub, t)
open("RESULTS.CN.md", "w", encoding="utf8").write(t)
print("ok", len(t))
