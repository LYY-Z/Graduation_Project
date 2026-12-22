import torch, sys, glob, re
I = "/path/to/ws/gram_innov/"
old = glob.glob(I + "runs/unitree_go2w_custom/*_go2w_r18lsc_s1")[0]
new = glob.glob(I + "runs/unitree_go2w_custom/*_go2w_r18lsc_drift_s1")[0]
a = torch.load(old + "/model_500.pt", map_location="cpu", weights_only=False)
b = torch.load(new + "/model_500.pt", map_location="cpu", weights_only=False)
def flat(d, p=""):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items(): out.update(flat(v, p + "/" + str(k)))
    elif isinstance(d, (list, tuple)):
        for i, v in enumerate(d): out.update(flat(v, p + "/" + str(i)))
    elif torch.is_tensor(d): out[p] = d
    return out
fa, fb = flat(a), flat(b)
print("keys only old:", sorted(set(fa) - set(fb))[:5], "only new:", sorted(set(fb) - set(fa))[:5], "n tensors", len(fa), len(fb))
nbad = 0; tot = 0; mx = 0.0
for k in sorted(set(fa) & set(fb)):
    x, y = fa[k], fb[k]; tot += 1
    if x.shape != y.shape or not torch.equal(x, y):
        nbad += 1
        if x.shape == y.shape and x.is_floating_point(): mx = max(mx, float((x.double() - y.double()).abs().max()))
        if nbad <= 8: print("DIFF", k, tuple(x.shape), "max abs diff", float((x.double() - y.double()).abs().max()) if x.shape == y.shape else "shape")
print(f"model_500.pt: {tot} common tensors, {nbad} not bitwise equal, max abs diff over float diffs {mx:.3e}")
def curve(path, n=500):
    r = []; e = []; it = None
    for l in open(path, errors="ignore"):
        m = re.search(r"Learning iteration (\d+)/", l)
        if m: it = int(m.group(1))
        if "Mean reward:" in l: r.append((it, l.split(":")[-1].strip()))
        if "Mean episode length:" in l: e.append((it, l.split(":")[-1].strip()))
    return r[:n], e[:n]
ra, ea = curve(I + "runs/_console/go2w_r18lsc_s1.log"); rb, eb = curve(I + "runs/_console/go2w_r18lsc_drift_s1.log")
m = min(len(ra), len(rb), 500)
dr = sum(1 for i in range(m) if ra[i] != rb[i]); de = sum(1 for i in range(m) if ea[i] != eb[i])
first = next((i for i in range(m) if ra[i] != rb[i] or ea[i] != eb[i]), None)
print(f"log lines compared (iterations 0..{m-1}): mean-reward lines differing {dr}, mean-episode-length lines differing {de}, first differing index {first}")
if first is not None: print("first diff old", ra[first], ea[first], "new", rb[first], eb[first])
