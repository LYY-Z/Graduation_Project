import json, sys
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2]))
def walk(x, y, p=""):
    out = []
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y)):
            if k not in x or k not in y: out.append((p + "/" + k, "missing", None)); continue
            out += walk(x[k], y[k], p + "/" + k)
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        for i, (u, v) in enumerate(zip(x, y)): out += walk(u, v, p + f"[{i}]")
    elif x != y: out.append((p, str(x)[:60], str(y)[:60]))
    return out
d = walk(a, b)
print("n differing leaves:", len(d))
for r in d[:15]: print(r)
