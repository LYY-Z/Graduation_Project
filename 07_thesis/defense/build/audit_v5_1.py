# -*- coding: utf-8 -*-
"""检查 v5.1：小于 18 pt 的文字、每页正文汉字数、视频嵌入与时间线。用法：python audit_v5.py"""
import os, re, sys, zipfile
from lxml import etree
sys.stdout.reconfigure(encoding="utf-8")
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", u"答辩PPT_v5.1.pptx")
A, PN = "{http://schemas.openxmlformats.org/drawingml/2006/main}", "{http://schemas.openxmlformats.org/presentationml/2006/main}"
z = zipfile.ZipFile(P); names = z.namelist()
num = lambda n: int(re.search(r"(\d+)\.xml$", n).group(1))
bad = nosz = 0
for part in sorted((n for n in names if re.match(r"ppt/(slides/slide|slideLayouts/slideLayout|charts/chart)\d+\.xml$", n)), key=lambda n: (n.split("/")[1], num(n))):
    r = etree.fromstring(z.read(part)); body = 0; vid = ""
    for t in r.iter(A + "r", A + "fld"):
        txt = "".join(t.itertext()).strip()
        if not txt:
            continue
        rp = t.find(A + "rPr"); sz = int(rp.get("sz")) if rp is not None and rp.get("sz") else None
        ph = [e for e in t.iterancestors(PN + "sp")]
        isph = bool(ph) and ph[0].find(".//" + PN + "ph") is not None
        if not isph or "slides/" in part and (ph[0].find(".//" + PN + "ph").get("type") == "body"):
            body += len(re.findall(u"[\u4e00-\u9fff]", txt))
        if sz is None and not isph:
            nosz += 1; print("未写字号:", part, txt)
        if sz is not None and sz < 1800:
            bad += 1; print("<18pt:", part, sz / 100, txt)
    for e in r.iter(A + "defRPr"):          # 图表与版式默认字号
        if e.get("sz") and int(e.get("sz")) < 1800:
            print("<18pt 默认字号:", part, int(e.get("sz")) / 100)
    if "slides/" in part:
        x = z.read(part).decode("utf8")
        if "videoFile" in x:
            rel = z.read("ppt/slides/_rels/%s.rels" % os.path.basename(part)).decode("utf8"); m = re.search(r'media/(media[^"]+mp4)"', rel).group(1)
            vid = "  视频 %s %.1f MB 触发 %s" % (m, z.getinfo("ppt/media/" + m).file_size / 1e6, re.search(r'presetClass="mediacall"[^>]*nodeType="(\w+)"', x).group(1))
        print("第 %2d 页 正文汉字 %d%s" % (num(part), body, vid))
print("小于 18 pt 的文字段:", bad, " 未写字号:", nosz, " 文件 %.1f MB" % (os.path.getsize(P) / 1e6))
