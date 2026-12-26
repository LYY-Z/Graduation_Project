"""compare re-run eval json with the stored one: every leaf must be equal except the two path strings (checkpoint, cmap_env/W_OUT). usage: jcmp.py <newdir> <olddir> id..."""
import json, sys
nd, od = sys.argv[1:3]
OK = {"/checkpoint", "/cmap_env/W_OUT"}
def walk(x, y, p=""):
    out = []
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y)):
            if k not in x or k not in y: out.append(p + "/" + k + " (missing)"); continue
            out += walk(x[k], y[k], p + "/" + k)
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        for i, (u, v) in enumerate(zip(x, y)): out += walk(u, v, p + f"[{i}]")
    elif x != y: out.append(p)
    return out
for i in sys.argv[3:]:
    try:
        a = json.load(open(f"{nd}/{i}.json")); b = json.load(open(f"{od}/{i}.json"))
    except Exception as e:
        print(i, "NO_JSON", e); continue
    d = walk(a, b); bad = [x for x in d if x not in OK]
    nl = len(json.dumps(a))
    print(i, "IDENTICAL (all numeric / string leaves equal; only the 2 path strings differ: %s; json size %d chars)" % (sorted(set(d)), nl) if not bad else "DIFFERS at %s" % bad[:10])
