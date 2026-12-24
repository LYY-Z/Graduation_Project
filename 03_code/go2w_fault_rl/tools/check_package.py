#!/usr/bin/env python3
"""发布包自检（只读）：MANIFEST 与实际文件一一对应、本机 md5 一致、敏感字样为零、无大文件与权重、无缓存与空目录、.py 可编译。
用法: python tools/check_package.py [--pattern-file <每行一个额外敏感正则>]     退出码 0 = 全部通过"""
import hashlib, os, py_compile, re, sys, tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAT = [r"/data\d", r"/home/[A-Za-z0-9_]", r"(?<![A-Za-z0-9])[A-Za-z]:[\\/](?!/)", r"[A-Za-z0-9._-]+@[A-Za-z0-9-]+\.[a-z]{2,}", r"passw", "密码", r"\bssh\b.*@",
       r"\b(?!127\.0\.0\.1\b)(?!4\.1\.0\.0\b)\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"]
# 本包自己的说明与工具里会出现这些词本身（讲的是规则，不是泄露），按文件豁免
ALLOW = {"docs/SANITIZATION.md": ("密码",), "tools/check_package.py": ("passw", "密码", "/home/"), "README.md": ("密码",),
         "configs/environment/train_env_packages.txt": ("1,3}",),   # 四段式软件版本号与 IP 同形，已人工核对
         "scripts/sim2sim/render_video.py": ("A-Za-z]:",)}   # Windows 系统字体目录，不含用户信息
BIN_EXT = (".pt", ".pth", ".onnx", ".npz", ".npy", ".usd", ".usda", ".usdc", ".stl", ".dae", ".obj", ".mp4", ".png", ".jpg", ".zip", ".tgz", ".gz", ".pkl", ".pyc")


def main():
    extra = [l.strip() for l in open(sys.argv[2], encoding="utf-8") if l.strip()] if len(sys.argv) > 2 and sys.argv[1] == "--pattern-file" else []
    pats = [re.compile(p) for p in PAT + extra]
    rows = {}
    for l in open(os.path.join(HERE, "MANIFEST.md"), encoding="utf-8"):
        c = [x.strip() for x in l.split("|")]
        if len(c) > 6 and c[1].startswith("`"):
            rows[c[1].strip("`")] = c[5]
    files, err = [], 0
    for dp, dn, fs in os.walk(HERE):
        rel = os.path.relpath(dp, HERE).replace("\\", "/")
        if "__pycache__" in dn:
            err += 1; dn.remove("__pycache__"); print("CACHE", rel + "/__pycache__")
        elif not dn and not fs:
            err += 1; print("EMPTY DIR", rel)
        for f in fs:
            files.append(os.path.relpath(os.path.join(dp, f), HERE).replace("\\", "/"))
    for f in sorted(set(files) - set(rows) - {"MANIFEST.md"}):
        err += 1; print("NOT IN MANIFEST", f)
    for f in sorted(set(rows) - set(files)):
        err += 1; print("MISSING FILE", f)
    td = tempfile.mkdtemp(); tot = 0; big = []
    for f in sorted(files):
        p = os.path.join(HERE, f); b = open(p, "rb").read(); tot += len(b)
        if f in rows and hashlib.md5(b).hexdigest() != rows[f]:
            err += 1; print("MD5 DIFF", f)
        if f.lower().endswith(BIN_EXT):
            err += 1; print("BINARY/WEIGHT", f)
        if len(b) > 700 * 1024:
            big.append((len(b), f))
        t = b.decode("utf-8", "replace")
        for i, line in enumerate(t.split("\n"), 1):
            for q in pats:
                if q.search(line) and not any(w in q.pattern for w in ALLOW.get(f, ())):
                    err += 1; print("SENSITIVE", f, i, q.pattern); break
        if f.endswith(".py"):
            try:
                py_compile.compile(p, cfile=os.path.join(td, "x.pyc"), doraise=True)
            except Exception as e:
                err += 1; print("PY_COMPILE", f, str(e)[:120])
    for s, f in big:
        err += 1; print("LARGE", s, f)
    print(f"{len(files)} files, {tot / 1e6:.2f} MB, manifest rows {len(rows)}, problems {err}")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
