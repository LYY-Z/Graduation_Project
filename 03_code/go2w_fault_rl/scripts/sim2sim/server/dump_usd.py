import sys
from pxr import Usd, UsdPhysics
st = Usd.Stage.Open(sys.argv[1])
for p in Usd.PrimRange(st.GetPseudoRoot(), Usd.TraverseInstanceProxies()):
    api = p.GetAppliedSchemas()
    d = {}
    for a in p.GetAttributes():
        n = a.GetName()
        if (n.startswith(("physics:", "physx", "drive:")) and a.HasAuthoredValue()): d[n] = a.Get()
    rel = [r for r in p.GetRelationships() if r.GetName().startswith("physics:body")]
    if d or "Physics" in str(api) or "Joint" in p.GetTypeName():
        print(p.GetPath(), p.GetTypeName(), {k:(str(v)[:60]) for k,v in d.items()}, [str(r.GetTargets()) for r in rel])
