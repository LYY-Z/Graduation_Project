#!/usr/bin/env python3
"""把发布包里脱敏后的文件还原成服务器上的原始字节，用于核对 MANIFEST.md 的"服务器 md5"。

脱敏只做了固定字符串替换（规则见 docs/SANITIZATION.md）。真实字符串不写在仓库里，运行时由参数给出：

    python tools/desanitize.py --user <服务器账号名> --data /<数据盘挂载点> --ws <工作区目录名> \
        --env <conda 环境名> --host <主机名> [--out <输出目录>] [--check]

  --check  不写文件，只把还原后的 md5 与 MANIFEST.md 的"原始 md5"列逐个比较并报告。
  --out    把还原后的整包写到该目录（默认不写）。
只读本包；不联网；不改本包内任何文件。
"""
import argparse, hashlib, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rules(a):
    # (原始, 占位)；与打包时的替换顺序一致
    return [(f"{a.data}/{a.user}/{a.ws}", "/path/to/ws"), (f"/home/{a.user}/{a.ws}", "/path/to/home_ws"), (f"/home/{a.user}", "/path/to/home"),
            (a.data, "/path/to/datadisk"), (a.user, "SERVER_USER"), (a.env, "gram_py311_env"), (a.host, "SERVER_HOST"), (a.ws, "ws_dir")]


def desan(b, rs):
    for orig, ph in sorted(rs, key=lambda r: -len(r[1])):
        b = b.replace(ph.encode(), orig.encode())
    return b


def manifest():
    rows = {}
    for l in open(os.path.join(HERE, "MANIFEST.md"), encoding="utf-8"):
        c = [x.strip() for x in l.split("|")]
        if len(c) > 6 and c[1].startswith("`") and re.fullmatch(r"[0-9a-f]{32}", c[4] or ""):
            rows[c[1].strip("`")] = c[4]
    return rows


def main():
    p = argparse.ArgumentParser()
    for k in ("user", "data", "ws", "env", "host"):
        p.add_argument("--" + k, required=True)
    p.add_argument("--out"); p.add_argument("--check", action="store_true")
    a = p.parse_args(); rs = rules(a); rows = manifest(); bad = 0
    for rel, want in sorted(rows.items()):
        b = desan(open(os.path.join(HERE, rel), "rb").read(), rs)
        got = hashlib.md5(b).hexdigest()
        if a.check and got != want:
            bad += 1; print("DIFF", rel, got, want)
        if a.out:
            d = os.path.join(a.out, rel); os.makedirs(os.path.dirname(d), exist_ok=True); open(d, "wb").write(b)
    if a.check:
        print(f"{len(rows)} files checked, {bad} differ"); sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
