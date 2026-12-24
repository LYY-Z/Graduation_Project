# -*- coding: utf-8 -*-
"""把作者填好的 docx 导出为 PDF，不改 docx，插图保持源分辨率。

用法（在 thesis_draft/ 下）:
    python build/export_pdf.py <填好的.docx> [输出.pdf]

docx 以只读方式打开；目录页码沿用合稿时的值。若改动影响了正文分页，
先在 Word 里右键目录选“更新域 → 只更新页码”并保存，再运行本脚本。
"""
import io
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

from lxml import etree

import build_thesis as bt

NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}


def body_images(docx_path, folder):
    """按文档顺序取出正文插图。"""
    paths = []
    with zipfile.ZipFile(docx_path) as z:
        rels = etree.fromstring(z.read('word/_rels/document.xml.rels'))
        target = {r.get('Id'): r.get('Target') for r in rels}
        doc = etree.fromstring(z.read('word/document.xml'))
        for k, blip in enumerate(doc.iterfind('.//a:blip', NS)):
            name = target[blip.get('{%s}embed' % NS['r'])].lstrip('/')
            name = name if name.startswith('word/') else 'word/' + name
            out = os.path.join(folder, '%02d_%s' % (k, os.path.basename(name)))
            with open(out, 'wb') as f:
                f.write(z.read(name))
            paths.append(out)
    return paths


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = os.path.abspath(sys.argv[1])
    pdf = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + '.pdf')
    ps1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docx2pdf.ps1')
    subprocess.check_call(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ps1,
                           '-In', src, '-Out', pdf])
    folder = tempfile.mkdtemp()
    try:
        images = body_images(src, folder)
        import fitz
        with fitz.open(pdf) as d:
            n = sum(len(d[i].get_image_info()) for i in range(8, len(d)))
        bt.FIG_USED[:] = images[-n:] if n else []
        bt.restore_picture_resolution(pdf, first_page=8)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    print('已导出 %s' % pdf)


if __name__ == '__main__':
    main()
