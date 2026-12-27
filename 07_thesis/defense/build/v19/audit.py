# -*- coding: utf-8 -*-
"""逐页列出小于 16 pt 的文字、越出页面的对象、橙/红强调文字的数目。用法：python audit.py 文件.pptx"""
import re, sys, zipfile
from lxml import etree
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"; PN = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
z = zipfile.ZipFile(sys.argv[1])
for n in sorted((n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)), key=lambda n: int(re.search(r"\d+", n).group())):
    r = etree.fromstring(z.read(n)); small, out, acc, sizes = [], [], [], {}
    for e in r.iter("{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"):
        e.getparent().remove(e)
    for t in r.iter(A + "r"):
        txt = "".join(t.itertext()).strip(); rp = t.find(A + "rPr")
        if not txt or rp is None or not rp.get("sz"):
            continue
        sz = int(rp.get("sz")) / 100.; sizes[sz] = sizes.get(sz, 0) + 1
        if sz < 16:
            small.append((sz, txt))
        c = rp.find(A + "solidFill/" + A + "schemeClr")
        if c is not None and c.get("val") in ("accent2", "accent3"):
            acc.append(txt)
    for x in r.iter(A + "xfrm"):
        o, e = x.find(A + "off"), x.find(A + "ext")
        if o is not None and (int(o.get("x")) < 0 or int(o.get("y")) < 0 or int(o.get("x")) + int(e.get("cx")) > 12192000 + 2000 or int(o.get("y")) + int(e.get("cy")) > 6858000 + 2000):
            out.append((x.getparent().getparent().tag.split("}")[1], o.attrib, e.attrib))
    print("%s  字号 %s" % (n.split("/")[-1], sorted(sizes.items())))
    print("   小于 16 pt:", small, " 越界:", out)
    print("   橙/红文字 %d 段: %s" % (len(acc), acc))
