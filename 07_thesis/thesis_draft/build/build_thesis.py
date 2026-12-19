# -*- coding: utf-8 -*-
"""
毕业论文合稿脚本：把 thesis_draft/ 下各章 Markdown 合成符合 FORMAT_SPEC.md 的 docx。

用法（在任意目录）:
    python build_thesis.py [--out 文件名.docx] [--no-word]

依赖: Python 3.7+, python-docx, lxml, pandoc（只用来把 LaTeX 公式转成 Word 公式）,
      本机 Word（更新目录与页码、导出 PDF；--no-word 时跳过）。
样式底板: 学校范例 docx（封面、诚信声明、AI 工具使用声明原样保留）。
"""
from __future__ import unicode_literals
import argparse
import copy
import io
import os
import re
import subprocess
import sys
import tempfile
import zipfile

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.shared import Pt, Cm, Emu
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # thesis_draft/
OUT_DIR = os.path.join(HERE, 'out')

# ----------------------------------------------------------------------------
# 配置
# ----------------------------------------------------------------------------
TEMPLATE = os.path.join(os.path.dirname(ROOT), '毕业论文', '6.本科毕业论文格式范例.docx')
FIG_DIRS = [os.path.join(ROOT, 'figs'),
            r'D:\LYY\Graduation_Project\06_reports\figs_2026-12-19']
TITLE_CN = '机器人自适应运动控制方法研究与实现'
TITLE_EN = 'Research and Implementation of Adaptive Motion Control Methods for Robots'
PLACEHOLDER = '（待填）'

# 章文件与缺稿时的占位大纲（章标题, [节标题...]）
CHAPTERS = [
    ('ch1.md', '绪论', []),
    ('ch2.md', '相关技术与平台基础', []),
    ('ch3.md', '多电机失驱问题的建模与评测方法',
     ['问题定义与失驱建模', '失驱组合的枚举与镜像类', '评测集与成功判据', '评测流程与噪声界', '本章小结']),
    ('ch4.md', '四腿共用与观测对齐的控制策略设计',
     ['总体结构', '观测对齐', '四腿共用网络', '对照网络与配平', '训练设置', '本章小结']),
    ('ch5.md', '实验结果与分析',
     ['实验设置', '能力地图', '三种网络的对比', '长训练结果', '未见失驱组合的试探', '讨论', '本章小结']),
    ('ch6.md', '总结与展望', []),
]

# 字号（磅）
PT_XIAOER, PT_SAN, PT_XIAOSAN, PT_SI, PT_XIAOSI, PT_WU, PT_XIAOWU, PT_ER = 18, 16, 15, 14, 12, 10.5, 9, 22
TEXT_WIDTH_TWIPS = 11906 - 2 * 1797

LOG = []
TODOS = []


def log(msg):
    LOG.append(msg)
    try:
        print(msg)
    except Exception:
        print(msg.encode('utf-8', 'replace'))


def read(path):
    with io.open(path, 'r', encoding='utf-8-sig') as f:
        return f.read()


# ----------------------------------------------------------------------------
# 底层排版工具
# ----------------------------------------------------------------------------
def set_run_font(run, cn='宋体', en='Times New Roman', size=PT_XIAOSI, bold=None, italic=None,
                 sup=False, highlight=None):
    rpr = run._r.get_or_add_rPr()
    fonts = rpr.find(qn('w:rFonts'))
    if fonts is None:
        fonts = OxmlElement('w:rFonts')
        rpr.insert(0, fonts)
    fonts.set(qn('w:ascii'), en)
    fonts.set(qn('w:hAnsi'), en)
    fonts.set(qn('w:cs'), en)
    fonts.set(qn('w:eastAsia'), cn)
    for hint in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
        if fonts.get(qn(hint)) is not None:
            del fonts.attrib[qn(hint)]
    run.font.size = Pt(size)
    szcs = rpr.find(qn('w:szCs'))
    if szcs is None:
        szcs = OxmlElement('w:szCs')
        rpr.append(szcs)
    szcs.set(qn('w:val'), str(int(round(size * 2))))
    if bold is not None:
        run.font.bold = bold
        bcs = rpr.find(qn('w:bCs'))
        if bcs is None:
            bcs = OxmlElement('w:bCs')
            rpr.append(bcs)
        bcs.set(qn('w:val'), '1' if bold else '0')
    if italic is not None:
        run.font.italic = italic
    if sup:
        run.font.superscript = True
    if highlight:
        h = OxmlElement('w:highlight')
        h.set(qn('w:val'), highlight)
        rpr.append(h)
    run.font.color.rgb = docx.shared.RGBColor(0, 0, 0)
    return run


def fmt_par(p, align='justify', line=1.5, half_line_space=True, indent_chars=2, before_pt=None,
            after_pt=None, keep_next=False, page_break_before=False, left_chars=0, outline=None):
    ppr = p._p.get_or_add_pPr()
    for tag in ('w:spacing', 'w:ind', 'w:jc', 'w:keepNext', 'w:pageBreakBefore', 'w:numPr',
                'w:snapToGrid', 'w:outlineLvl', 'w:tabs', 'w:widowControl', 'w:adjustRightInd',
                'w:textAlignment'):
        for el in ppr.findall(qn(tag)):
            ppr.remove(el)
    # 取消样式里可能带的自动编号
    num = OxmlElement('w:numPr')
    ilvl = OxmlElement('w:ilvl'); ilvl.set(qn('w:val'), '0')
    numid = OxmlElement('w:numId'); numid.set(qn('w:val'), '0')
    num.append(ilvl); num.append(numid)
    sp = OxmlElement('w:spacing')
    if half_line_space:
        sp.set(qn('w:beforeLines'), '50'); sp.set(qn('w:before'), '156')
        sp.set(qn('w:afterLines'), '50'); sp.set(qn('w:after'), '156')
    else:
        sp.set(qn('w:beforeLines'), '0'); sp.set(qn('w:afterLines'), '0')
        sp.set(qn('w:before'), str(int((before_pt or 0) * 20)))
        sp.set(qn('w:after'), str(int((after_pt or 0) * 20)))
    sp.set(qn('w:line'), str(int(240 * line)))
    sp.set(qn('w:lineRule'), 'auto')
    ind = OxmlElement('w:ind')
    if left_chars:
        ind.set(qn('w:leftChars'), str(left_chars * 100)); ind.set(qn('w:left'), str(left_chars * 240))
    else:
        ind.set(qn('w:leftChars'), '0'); ind.set(qn('w:left'), '0')
    if indent_chars:
        ind.set(qn('w:firstLineChars'), str(indent_chars * 100))
        ind.set(qn('w:firstLine'), str(indent_chars * 240))
    else:
        ind.set(qn('w:firstLineChars'), '0'); ind.set(qn('w:firstLine'), '0')
    jc = OxmlElement('w:jc')
    jc.set(qn('w:val'), {'justify': 'both', 'center': 'center', 'left': 'left', 'right': 'right',
                         'distribute': 'distribute'}[align])
    els = []
    if keep_next:
        els.append(OxmlElement('w:keepNext'))
    if page_break_before:
        els.append(OxmlElement('w:pageBreakBefore'))
    els += [num, sp, ind, jc]
    if outline is not None:
        o = OxmlElement('w:outlineLvl'); o.set(qn('w:val'), str(outline)); els.append(o)
    # pPr 子元素有顺序要求：pStyle, keepNext, pageBreakBefore, numPr, spacing, ind, jc, outlineLvl, rPr, sectPr
    anchor = None
    for tag in ('w:rPr', 'w:sectPr'):
        anchor = ppr.find(qn(tag))
        if anchor is not None:
            break
    for el in els:
        if anchor is not None:
            anchor.addprevious(el)
        else:
            ppr.append(el)
    return p


def add_field(p, instr, cn='宋体', size=PT_XIAOSI, placeholder='1', bold=None):
    def _r(child):
        r = p.add_run()
        set_run_font(r, cn=cn, size=size, bold=bold)
        r._r.append(child)
        return r
    b = OxmlElement('w:fldChar'); b.set(qn('w:fldCharType'), 'begin'); _r(b)
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = instr; _r(it)
    s = OxmlElement('w:fldChar'); s.set(qn('w:fldCharType'), 'separate'); _r(s)
    r = p.add_run(placeholder); set_run_font(r, cn=cn, size=size, bold=bold)
    e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), 'end'); _r(e)


def add_bookmark(p, name, bid):
    s = OxmlElement('w:bookmarkStart'); s.set(qn('w:id'), str(bid)); s.set(qn('w:name'), name)
    e = OxmlElement('w:bookmarkEnd'); e.set(qn('w:id'), str(bid))
    p._p.append(s); p._p.append(e)


# ----------------------------------------------------------------------------
# Markdown 解析
# ----------------------------------------------------------------------------
RE_HEADING = re.compile(r'^(#{1,4})\s+(.*?)\s*$')
RE_IMG = re.compile(r'^!\[(.*?)\]\((.*?)\)\s*(\{#(fig:[^}\s]+)[^}]*\})?\s*$')
RE_TBLCAP = re.compile(r'^Table:\s*(.*?)\s*(\{#(tbl:[^}\s]+)\})?\s*$')
RE_EQ_ONE = re.compile(r'^\$\$(.+?)\$\$\s*(\{#(eq:[^}\s]+)\})?\s*$')
RE_LIST = re.compile(r'^\s*(?:([-*+])|(\d+)[.)])\s+(.*)$')
RE_TODO = re.compile(r'【待(?:补|核对)[^】]*】')


def strip_manual_number(level, text):
    text = re.sub(r'^第\s*[0-9一二三四五六七八九十]+\s*章\s*', '', text)
    pat = {1: r'^\d+\.\s+', 2: r'^\d+\.\d+\s+', 3: r'^\d+\.\d+\.\d+\s+', 4: r'^[（(]\d+[)）]\s*'}[level]
    return re.sub(pat, '', text).strip()


def parse_blocks(md):
    """把 Markdown 切成块: (type, payload...)"""
    md = re.sub(r'<!--.*?-->', '', md, flags=re.S)
    lines = md.replace('\r\n', '\n').split('\n')
    blocks = []
    i = 0
    para = []

    def flush():
        if para:
            blocks.append(('p', ' '.join(s.strip() for s in para)))
            del para[:]

    while i < len(lines):
        ln = lines[i]
        st = ln.strip()
        if not st:
            flush(); i += 1; continue
        if re.match(r'^(-{3,}|\*{3,}|_{3,})$', st):
            flush(); i += 1; continue
        m = RE_HEADING.match(st)
        if m:
            flush(); blocks.append(('h', len(m.group(1)), m.group(2))); i += 1; continue
        m = RE_IMG.match(st)
        if m:
            flush(); blocks.append(('img', m.group(1), m.group(2), m.group(4))); i += 1; continue
        m = RE_TBLCAP.match(st)
        if m:
            flush()
            cap, label = m.group(1), m.group(3)
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                rows.append(lines[i].strip()); i += 1
            blocks.append(('tbl', cap, label, rows)); continue
        if st.startswith('|') and i + 1 < len(lines) and re.match(r'^\|?\s*:?-{2,}', lines[i + 1].strip()):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                rows.append(lines[i].strip()); i += 1
            blocks.append(('tbl', None, None, rows)); continue
        m = RE_EQ_ONE.match(st)
        if m:
            flush(); blocks.append(('eq', m.group(1).strip(), m.group(3))); i += 1; continue
        if st.startswith('$$'):
            flush()
            buf = [st[2:]]
            i += 1
            label = None
            while i < len(lines):
                s2 = lines[i].strip()
                i += 1
                if '$$' in s2:
                    head, tail = s2.split('$$', 1)
                    buf.append(head)
                    ml = re.search(r'\{#(eq:[^}\s]+)\}', tail)
                    label = ml.group(1) if ml else None
                    break
                buf.append(s2)
            blocks.append(('eq', ' '.join(buf).strip(), label)); continue
        m = RE_LIST.match(ln)
        if m and not para:
            ordered = m.group(2) is not None
            items = []
            while i < len(lines):
                m2 = RE_LIST.match(lines[i])
                if m2:
                    items.append(m2.group(3).strip()); i += 1
                elif lines[i].strip() and lines[i].startswith((' ', '\t')) and items:
                    items[-1] += ' ' + lines[i].strip(); i += 1
                else:
                    break
            blocks.append(('list', ordered, items)); continue
        if st.startswith('>'):
            st = st.lstrip('>').strip()
            if not st:
                flush(); i += 1; continue
        para.append(st); i += 1
    flush()
    return blocks


def split_row(row):
    row = row.strip()
    if row.startswith('|'):
        row = row[1:]
    if row.endswith('|'):
        row = row[:-1]
    cells = re.split(r'(?<!\\)\|', row)
    return [c.strip().replace('\\|', '|') for c in cells]


RE_INLINE = re.compile(
    r'(\$[^$\n]+?\$)'                                  # 行内公式
    r'|(\[@[^\]]+\])'                                  # 引用
    r'|(@(?:fig|tbl|eq):[A-Za-z0-9_\-]+)'              # 图表公式引用
    r'|(\*\*.+?\*\*)'                                  # 加粗
    r'|(`[^`]+`)'                                      # 代码
    r'|(<sup>.*?</sup>)'
    r'|(<sub>.*?</sub>)'
    r'|(【待(?:补|核对)[^】]*】)'
    r'|((?<![\*\w])\*[^\*\s][^\*]*?\*(?![\*\w]))'      # 斜体
)


def tokenize_inline(text):
    toks = []
    pos = 0
    for m in RE_INLINE.finditer(text):
        if m.start() > pos:
            toks.append(('text', text[pos:m.start()]))
        g = m.group(0)
        if m.group(1):
            toks.append(('math', g[1:-1].strip()))
        elif m.group(2):
            keys = [k.strip().lstrip('@') for k in g[1:-1].split(';') if k.strip()]
            toks.append(('cite', keys))
        elif m.group(3):
            toks.append(('ref', g[1:]))
        elif m.group(4):
            toks.append(('bold', g[2:-2]))
        elif m.group(5):
            toks.append(('code', g[1:-1]))
        elif m.group(6):
            toks.append(('sup', g[5:-6]))
        elif m.group(7):
            toks.append(('sub', g[5:-6]))
        elif m.group(8):
            toks.append(('todo', g))
        elif m.group(9):
            toks.append(('italic', g[1:-1]))
        pos = m.end()
    if pos < len(text):
        toks.append(('text', text[pos:]))
    return toks


# ----------------------------------------------------------------------------
# 文档模型：两遍处理
# ----------------------------------------------------------------------------
class Ctx(object):
    def __init__(self):
        self.labels = {}        # label -> 显示文本
        self.cite_order = []    # key 顺序
        self.refs = {}          # key -> 条目文本
        self.math = []          # 全部公式（去重前的顺序）
        self.omml = {}          # latex -> oMath 元素
        self.bid = 100

    def cite_num(self, key):
        if key not in self.cite_order:
            self.cite_order.append(key)
        return self.cite_order.index(key) + 1


def load_refs(ctx):
    for fn in ('refs.md', 'refs_extra.md'):
        path = os.path.join(ROOT, fn)
        if not os.path.exists(path):
            continue
        for ln in read(path).split('\n'):
            m = re.match(r'^-\s*\[@([^\]]+)\]\s*(.+?)\s*$', ln)
            if m:
                key = m.group(1).strip()
                if key in ctx.refs:
                    log('WARN 参考文献 key 重复: %s (%s)' % (key, fn))
                ctx.refs[key] = m.group(2)


def scan_inline(ctx, text):
    for kind, val in tokenize_inline(text):
        if kind == 'math':
            ctx.math.append(val)
        elif kind == 'cite':
            for k in val:
                ctx.cite_num(k)
        elif kind in ('bold', 'italic'):
            scan_inline(ctx, val)
    for t in RE_TODO.findall(text):
        TODOS.append(t)


def first_pass(ctx, chapters):
    """chapters: [(num, title, blocks)]  分配图表公式编号、引用顺序"""
    for num, title, blocks in chapters:
        nf = nt = ne = 0
        for b in blocks:
            if b[0] == 'h':
                scan_inline(ctx, b[2])
            elif b[0] == 'p':
                scan_inline(ctx, b[1])
            elif b[0] == 'list':
                for it in b[2]:
                    scan_inline(ctx, it)
            elif b[0] == 'img':
                nf += 1
                if b[3]:
                    ctx.labels[b[3]] = '图 %s-%d' % (num, nf)
                scan_inline(ctx, b[1])
            elif b[0] == 'tbl':
                if b[1] is not None:
                    nt += 1
                    if b[2]:
                        ctx.labels[b[2]] = '表 %s-%d' % (num, nt)
                    scan_inline(ctx, b[1])
                for r in b[3]:
                    scan_inline(ctx, r)
            elif b[0] == 'eq':
                ne += 1
                ctx.math.append(b[1])
                if b[2]:
                    ctx.labels[b[2]] = '式 (%s-%d)' % (num, ne)


def convert_math(ctx):
    uniq = []
    for m in ctx.math:
        if m not in uniq:
            uniq.append(m)
    if not uniq:
        return
    tmp = tempfile.mkdtemp(prefix='thesis_math_')
    src = os.path.join(tmp, 'm.md')
    out = os.path.join(tmp, 'm.docx')
    with io.open(src, 'w', encoding='utf-8') as f:
        for m in uniq:
            f.write('$%s$\n\n' % re.sub(r'\s+', ' ', m))
    try:
        subprocess.check_call(['pandoc', '-f', 'markdown', '-t', 'docx', '-o', out, src])
    except Exception as ex:
        log('WARN pandoc 公式转换失败，公式将以文本输出: %r' % ex)
        return
    xml = zipfile.ZipFile(out).read('word/document.xml')
    tree = etree.fromstring(xml)
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
          'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math'}
    paras = tree.xpath('//w:body/w:p', namespaces=ns)
    if len(paras) != len(uniq):
        log('WARN 公式数与 pandoc 输出段落数不一致: %d vs %d' % (len(uniq), len(paras)))
    for m, p in zip(uniq, paras):
        om = p.xpath('.//m:oMath', namespaces=ns)
        if om:
            ctx.omml[m] = om[0]
        else:
            log('WARN 公式未能转换: %s' % m)


def compress_nums(nums):
    nums = sorted(set(nums))
    parts = []
    i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        if j - i >= 2:
            parts.append('%d-%d' % (nums[i], nums[j]))
        else:
            parts += [str(n) for n in nums[i:j + 1]]
        i = j + 1
    return ','.join(parts)


def fix_quotes(text):
    """中文段落里的半角双引号换成“ ”（按出现顺序交替）。"""
    if '"' not in text or not re.search(r'[\u4e00-\u9fff]', text):
        return text
    out = []
    n = 0
    for ch in text:
        if ch == '"':
            out.append('\u201c' if n % 2 == 0 else '\u201d')
            n += 1
        else:
            out.append(ch)
    return ''.join(out)


def emit_inline(ctx, p, text, cn='宋体', size=PT_XIAOSI, bold=None, italic=None):
    text = fix_quotes(text)
    for kind, val in tokenize_inline(text):
        if kind == 'text':
            if val:
                set_run_font(p.add_run(val), cn=cn, size=size, bold=bold, italic=italic)
        elif kind == 'math':
            om = ctx.omml.get(val)
            if om is not None:
                p._p.append(copy.deepcopy(om))
            else:
                set_run_font(p.add_run(val), cn=cn, size=size, italic=True)
        elif kind == 'cite':
            nums = []
            for k in val:
                if k not in ctx.refs:
                    log('WARN 引用了未定义的文献 key: %s' % k)
                nums.append(ctx.cite_num(k))
            set_run_font(p.add_run('[%s]' % compress_nums(nums)), cn=cn, size=size, sup=True)
        elif kind == 'ref':
            lab = ctx.labels.get(val)
            if lab is None:
                log('WARN 未定义的图表公式标签: %s' % val)
                set_run_font(p.add_run('【待核对：未定义标签 %s】' % val), cn=cn, size=size, highlight='yellow')
            else:
                set_run_font(p.add_run(lab), cn=cn, size=size, bold=bold)
        elif kind == 'bold':
            emit_inline(ctx, p, val, cn=cn, size=size, bold=True, italic=italic)
        elif kind == 'italic':
            emit_inline(ctx, p, val, cn=cn, size=size, bold=bold, italic=True)
        elif kind == 'code':
            set_run_font(p.add_run(val), cn=cn, size=size, bold=bold)
        elif kind == 'sup':
            set_run_font(p.add_run(val), cn=cn, size=size, sup=True)
        elif kind == 'sub':
            r = set_run_font(p.add_run(val), cn=cn, size=size); r.font.subscript = True
        elif kind == 'todo':
            set_run_font(p.add_run(val), cn=cn, size=size, bold=bold, highlight='yellow')


# ----------------------------------------------------------------------------
# 输出各类块
# ----------------------------------------------------------------------------
def add_heading(doc, ctx, level, text, numbered_prefix='', page_break=False):
    style = {1: 'Heading 1', 2: 'Heading 2', 3: 'Heading 3'}.get(level)
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    size = {1: PT_XIAOER, 2: PT_SAN, 3: PT_XIAOSAN, 4: PT_XIAOSI}[level]
    fmt_par(p, align='center' if level == 1 else 'left', indent_chars=2 if level == 4 else 0,
            keep_next=True, page_break_before=page_break)
    full = (numbered_prefix + ' ' + text) if numbered_prefix else text
    emit_inline(ctx, p, full, cn='黑体', size=size, bold=True)
    return p


def add_body_par(doc, ctx, text, indent=2):
    p = doc.add_paragraph()
    fmt_par(p, align='justify', indent_chars=indent)
    emit_inline(ctx, p, text)
    return p


def find_fig(path):
    cands = [path] if os.path.isabs(path) else []
    base = os.path.basename(path)
    cands += [os.path.join(ROOT, path)] + [os.path.join(d, base) for d in FIG_DIRS]
    for c in cands:
        if os.path.exists(c):
            return c
    return None


def add_figure(doc, ctx, caption, path, label, num_text):
    fp = find_fig(path)
    p = doc.add_paragraph()
    fmt_par(p, align='center', indent_chars=0, line=1.0, half_line_space=False, before_pt=6, after_pt=0,
            keep_next=True)
    if fp:
        from PIL import Image
        w, h = Image.open(fp).size
        max_w, max_h = 14.0, 19.0
        width = max_w
        if h / float(w) * width > max_h:
            width = max_h * w / float(h)
        p.add_run().add_picture(fp, width=Cm(width))
    else:
        log('WARN 找不到图片: %s' % path)
        set_run_font(p.add_run('【待补：图片 %s】' % path), highlight='yellow')
        TODOS.append('【待补：图片 %s】' % path)
    c = doc.add_paragraph()
    fmt_par(c, align='center', indent_chars=0, line=1.5, half_line_space=False, before_pt=3, after_pt=6)
    emit_inline(ctx, c, '%s %s' % (num_text, caption), size=PT_WU)


def set_cell_border(cell, **kw):
    tcpr = cell._tc.get_or_add_tcPr()
    b = tcpr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders'); tcpr.append(b)
    for edge, sz in kw.items():
        el = b.find(qn('w:' + edge))
        if el is None:
            el = OxmlElement('w:' + edge); b.append(el)
        if sz:
            el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), str(sz)); el.set(qn('w:color'), '000000')
            el.set(qn('w:space'), '0')
        else:
            el.set(qn('w:val'), 'nil')


def add_table(doc, ctx, caption, rows, num_text):
    data = [split_row(r) for r in rows]
    data = [r for r in data if not all(re.match(r'^:?-{2,}:?$', c or '--') for c in r)]
    if not data:
        return
    ncol = max(len(r) for r in data)
    if caption is not None:
        c = doc.add_paragraph()
        fmt_par(c, align='center', indent_chars=0, line=1.5, half_line_space=False, before_pt=6, after_pt=3,
                keep_next=True)
        emit_inline(ctx, c, '%s %s' % (num_text, caption), size=PT_WU)
    t = doc.add_table(rows=len(data), cols=ncol)
    t.alignment = docx.enum.table.WD_TABLE_ALIGNMENT.CENTER
    tblpr = t._tbl.tblPr
    for el in tblpr.findall(qn('w:tblStyle')):
        tblpr.remove(el)
    tw = tblpr.find(qn('w:tblW'))
    if tw is None:
        tw = OxmlElement('w:tblW'); tblpr.append(tw)
    tw.set(qn('w:type'), 'pct'); tw.set(qn('w:w'), '5000')
    borders = parse_xml(
        '<w:tblBorders %s><w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '<w:left w:val="nil"/><w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>' % nsdecls('w'))
    for el in tblpr.findall(qn('w:tblBorders')):
        tblpr.remove(el)
    tblpr.append(borders)
    for ri, row in enumerate(data):
        for ci in range(ncol):
            cell = t.cell(ri, ci)
            txt = row[ci] if ci < len(row) else ''
            p = cell.paragraphs[0]
            fmt_par(p, align='center', indent_chars=0, line=1.0, half_line_space=False, before_pt=2, after_pt=2)
            emit_inline(ctx, p, txt, size=PT_WU)
            cell.vertical_alignment = docx.enum.table.WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if ri == 0:
                set_cell_border(cell, top=12, bottom=6)
            if ri == len(data) - 1:
                set_cell_border(cell, bottom=12)
    # 表后留一点空
    sp = doc.add_paragraph()
    fmt_par(sp, indent_chars=0, line=1.0, half_line_space=False, before_pt=0, after_pt=0)
    set_run_font(sp.add_run(''), size=5)


def add_equation(doc, ctx, latex, num_text):
    p = doc.add_paragraph()
    fmt_par(p, align='left', indent_chars=0)
    ppr = p._p.get_or_add_pPr()
    tabs = parse_xml('<w:tabs %s><w:tab w:val="center" w:pos="%d"/><w:tab w:val="right" w:pos="%d"/></w:tabs>'
                     % (nsdecls('w'), TEXT_WIDTH_TWIPS // 2, TEXT_WIDTH_TWIPS))
    sp = ppr.find(qn('w:spacing'))
    sp.addprevious(tabs)
    set_run_font(p.add_run('\t'))
    om = ctx.omml.get(latex)
    if om is not None:
        p._p.append(copy.deepcopy(om))
    else:
        set_run_font(p.add_run(latex), italic=True)
    set_run_font(p.add_run('\t' + num_text))


def emit_chapter(doc, ctx, num, title, blocks):
    add_heading(doc, ctx, 1, title, '%s.' % num, page_break=True)
    h2 = h3 = h4 = 0
    nf = nt = ne = 0
    for b in blocks:
        kind = b[0]
        if kind == 'h':
            level = b[1]
            text = strip_manual_number(level, b[2])
            if level == 1:
                continue
            if level == 2:
                h2 += 1; h3 = 0; h4 = 0
                add_heading(doc, ctx, 2, text, '%s.%d' % (num, h2))
            elif level == 3:
                h3 += 1; h4 = 0
                add_heading(doc, ctx, 3, text, '%s.%d.%d' % (num, h2, h3))
            else:
                h4 += 1
                add_heading(doc, ctx, 4, text, '（%d）' % h4)
        elif kind == 'p':
            add_body_par(doc, ctx, b[1])
        elif kind == 'list':
            for k, it in enumerate(b[2]):
                add_body_par(doc, ctx, ('（%d）' % (k + 1) if b[1] else '') + it)
        elif kind == 'img':
            nf += 1
            add_figure(doc, ctx, b[1], b[2], b[3], '图 %s-%d' % (num, nf))
        elif kind == 'tbl':
            if b[1] is not None:
                nt += 1
            else:
                log('WARN 第 %s 章有无表题的表格' % num)
            add_table(doc, ctx, b[1], b[3], '表 %s-%d' % (num, nt))
        elif kind == 'eq':
            ne += 1
            add_equation(doc, ctx, b[1], '(%s-%d)' % (num, ne))


# ----------------------------------------------------------------------------
# 前置部分：封面、声明（保留范例原页，只填题目与占位）
# ----------------------------------------------------------------------------
def ptext(el):
    """元素内的可见文字；跳过 mc:Fallback 里的重复内容。"""
    out = []
    for t in el.iter(qn('w:t')):
        a = t.getparent()
        skip = False
        while a is not None and a is not el:
            if a.tag.endswith('}Fallback'):
                skip = True
                break
            a = a.getparent()
        if not skip:
            out.append(t.text or '')
    return ''.join(out)


def run_text(r):
    return ''.join(t.text or '' for t in r.iter(qn('w:t')))


def is_note_run(r):
    rpr = r.find(qn('w:rPr'))
    if rpr is None:
        return False
    c = rpr.find(qn('w:color'))
    return c is not None and (c.get(qn('w:val')) or '').upper() in ('C00000', 'FF0000')


def set_r_text(r, text):
    ts = list(r.iter(qn('w:t')))
    if not ts:
        t = OxmlElement('w:t'); r.append(t); ts = [t]
    ts[0].text = text
    ts[0].set(qn('xml:space'), 'preserve')
    for t in ts[1:]:
        t.text = ''


def fill_cell(tc, text, proto_r):
    """在表格单元格第一个段落里写入 text，字体沿用 proto_r 的 rPr。"""
    p = tc.find(qn('w:p'))
    for r in list(p.findall(qn('w:r'))):
        p.remove(r)
    r = OxmlElement('w:r')
    if proto_r is not None and proto_r.find(qn('w:rPr')) is not None:
        r.append(copy.deepcopy(proto_r.find(qn('w:rPr'))))
    t = OxmlElement('w:t'); t.text = text; t.set(qn('xml:space'), 'preserve')
    r.append(t)
    p.append(r)


def prepare_front(doc):
    body = doc.element.body
    kids = list(body)
    toc_idx = None
    for i, k in enumerate(kids):
        if k.tag == qn('w:p') and ptext(k).strip() == '目录':
            toc_idx = i
            break
    if toc_idx is None:
        raise RuntimeError('范例中找不到"目录"段落')
    # 取出三个节的 sectPr
    all_sect = [x for x in body.iter(qn('w:sectPr')) if x.getparent() is not body]
    if len(all_sect) < 2:
        raise RuntimeError('范例的分节结构与预期不符')
    sect1 = copy.deepcopy(all_sect[0])
    sect2 = copy.deepcopy(all_sect[1])
    # 删除"目录"及其后的全部内容（保留文末 sectPr）
    for k in kids[toc_idx:]:
        if k.tag != qn('w:sectPr'):
            body.remove(k)
    # 删除"目录"前用来占位的连续空段落
    kids = list(body)
    j = len(kids) - 2
    while j >= 0:
        k = kids[j]
        if k.tag == qn('w:p') and not ptext(k).strip() and not k.xpath('.//w:drawing|.//w:pict'):
            body.remove(k); j -= 1
        else:
            break
    front = [k for k in body if k.tag != qn('w:sectPr')]
    # 删除红字格式说明
    for k in front:
        for r in list(k.iter(qn('w:r'))):
            if is_note_run(r):
                r.getparent().remove(r)
    # 封面、声明页的标题不进目录：去掉标题样式与大纲级别
    for k in front:
        if k.tag != qn('w:p'):
            continue
        ppr = k.find(qn('w:pPr'))
        if ppr is None:
            continue
        for ol in ppr.findall(qn('w:outlineLvl')):
            ppr.remove(ol)
        ps = ppr.find(qn('w:pStyle'))
        if ps is not None:
            nm = [st.name for st in doc.styles if st.style_id == ps.get(qn('w:val'))]
            if nm and nm[0].lower().startswith('heading'):
                ppr.remove(ps)
    tables = [k for k in front if k.tag == qn('w:tbl')]
    for k in front:
        if k.tag != qn('w:p'):
            continue
        txt = ptext(k)
        runs = list(k.iter(qn('w:r')))
        if txt.startswith('题目') and '双旋转' in txt:
            for r in runs:
                if '双旋转' in run_text(r):
                    set_r_text(r, TITLE_CN)
        elif '本人郑重声明' in txt:
            started = False
            done = False
            for r in runs:
                t = run_text(r)
                if '题目《' in t:
                    started = True; continue
                if '》' in t:
                    break
                if started:
                    set_r_text(r, '' if done else TITLE_CN)
                    done = True
            if not done:
                log('WARN 诚信声明中未能填入题目')
    # 封面信息表
    cover = tables[0]
    rows = cover.findall(qn('w:tr'))
    proto = None
    for tr in rows:
        tcs = tr.findall(qn('w:tc'))
        if '学院' in ptext(tcs[0]):
            rr = [r for r in tcs[1].iter(qn('w:r')) if run_text(r).strip()]
            proto = rr[-1] if rr else None
    for tr in rows:
        tcs = tr.findall(qn('w:tc'))
        lab = ptext(tcs[0]).replace(' ', '').replace('\u3000', '')
        if '日期' in lab:
            fill_cell(tcs[1], PLACEHOLDER, proto)
            continue
        fill_cell(tcs[1], PLACEHOLDER, proto)
    # AI 声明基本信息表
    info = tables[1]
    for tr in info.findall(qn('w:tr')):
        tcs = tr.findall(qn('w:tc'))
        for a in range(0, len(tcs) - 1, 2):
            lab_runs = [r for r in tcs[a].iter(qn('w:r')) if run_text(r).strip()]
            lab = ptext(tcs[a])
            fill_cell(tcs[a + 1], TITLE_CN if '题目' in lab else PLACEHOLDER, lab_runs[0] if lab_runs else None)
    return sect1, sect2


def end_section(doc, sectpr):
    p = doc.add_paragraph()
    fmt_par(p, indent_chars=0, line=1.0, half_line_space=False)
    p._p.get_or_add_pPr().append(sectpr)
    return p


def style_toc(doc):
    for lvl, left in ((1, 0), (2, 2), (3, 4)):
        try:
            st = doc.styles['toc %d' % lvl]
        except KeyError:
            st = doc.styles.add_style('toc %d' % lvl, docx.enum.style.WD_STYLE_TYPE.PARAGRAPH)
        ppr = st.element.get_or_add_pPr()
        for el in list(ppr):
            ppr.remove(el)
        ppr.append(parse_xml('<w:tabs %s><w:tab w:val="right" w:leader="dot" w:pos="%d"/></w:tabs>'
                             % (nsdecls('w'), TEXT_WIDTH_TWIPS)))
        ppr.append(parse_xml('<w:spacing %s w:before="40" w:after="40" w:line="360" w:lineRule="auto"/>' % nsdecls('w')))
        ppr.append(parse_xml('<w:ind %s w:leftChars="%d" w:left="%d" w:firstLineChars="0" w:firstLine="0"/>'
                             % (nsdecls('w'), left * 100, left * 280)))
        ppr.append(parse_xml('<w:jc %s w:val="distribute"/>' % nsdecls('w')))
        rpr = st.element.get_or_add_rPr()
        for el in list(rpr):
            rpr.remove(el)
        rpr.append(parse_xml('<w:rFonts %s w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
                             'w:eastAsia="宋体" w:cs="Times New Roman"/>' % nsdecls('w')))
        rpr.append(parse_xml('<w:sz %s w:val="28"/>' % nsdecls('w')))
        rpr.append(parse_xml('<w:szCs %s w:val="28"/>' % nsdecls('w')))


def add_toc(doc, ctx):
    p = doc.add_paragraph()
    fmt_par(p, align='center', indent_chars=0, half_line_space=False, before_pt=0, after_pt=18,
            page_break_before=True)
    set_run_font(p.add_run('目录'), cn='黑体', size=PT_XIAOER, bold=True)
    for name, bm in (('摘要', 'bm_abs_cn'), ('Abstract', 'bm_abs_en')):
        q = doc.add_paragraph(style='toc 1')
        set_run_font(q.add_run(name + '\t'), size=PT_SI)
        add_field(q, ' PAGEREF %s \\h ' % bm, size=PT_SI, placeholder='I')
    q = doc.add_paragraph(style='toc 1')
    add_field(q, ' TOC \\o "1-3" \\h \\z \\u ', size=PT_SI, placeholder='（目录将在 Word 更新域后生成）')


def add_abstracts(doc, ctx, md):
    parts = re.split(r'^#\s+.*$', md, flags=re.M)
    heads = re.findall(r'^#\s+(.*)$', md, flags=re.M)
    sec = dict((h.strip(), s.strip()) for h, s in zip(heads, parts[1:]))
    cn = sec.get('中文摘要', '')
    en = sec.get('Abstract', '')
    def split_kw(txt, pat):
        paras = [s.strip() for s in re.split(r'\n\s*\n', txt) if s.strip()]
        kw = ''
        body = []
        title = None
        for s in paras:
            m = re.match(pat, s, flags=re.I)
            mt = re.match(r'^Title\s*[:：]\s*(.*)$', s, flags=re.I)
            if m:
                kw = m.group(1).strip()
            elif mt:
                title = mt.group(1).strip()
            else:
                body.append(re.sub(r'\s*\n\s*', ' ', s))
        return body, kw, title

    # 中文
    body, kw, _ = split_kw(cn, r'^关键词\s*[:：]\s*(.*)$')
    p = doc.add_paragraph()
    fmt_par(p, align='center', indent_chars=0, half_line_space=False)
    set_run_font(p.add_run(TITLE_CN), cn='华文中宋', size=PT_ER, bold=True)
    add_bookmark(p, 'bm_abs_cn', 1)
    for i, s in enumerate(body):
        q = doc.add_paragraph()
        fmt_par(q, align='justify', indent_chars=0 if i == 0 else 2)
        if i == 0:
            set_run_font(q.add_run('【摘要】'), cn='楷体', size=PT_SI, bold=True)
        emit_inline(ctx, q, s, cn='楷体')
    q = doc.add_paragraph()
    fmt_par(q, align='justify', indent_chars=0)
    set_run_font(q.add_run('【关键词】'), cn='楷体', size=PT_SI, bold=True)
    emit_inline(ctx, q, kw, cn='楷体')
    # 英文
    body, kw, title = split_kw(en, r'^Key\s*words\s*[:：]\s*(.*)$')
    p = doc.add_paragraph()
    fmt_par(p, align='center', indent_chars=0, half_line_space=False, page_break_before=True)
    set_run_font(p.add_run(title or TITLE_EN), cn='Times New Roman', size=PT_ER, bold=True)
    add_bookmark(p, 'bm_abs_en', 2)
    for i, s in enumerate(body):
        q = doc.add_paragraph()
        fmt_par(q, align='justify', indent_chars=0 if i == 0 else 2)
        if i == 0:
            set_run_font(q.add_run('【Abstract】'), cn='Times New Roman', size=PT_SI, bold=True)
        emit_inline(ctx, q, s, cn='Times New Roman')
    q = doc.add_paragraph()
    fmt_par(q, align='justify', indent_chars=0)
    set_run_font(q.add_run('【Key words】'), cn='Times New Roman', size=PT_SI, bold=True)
    emit_inline(ctx, q, kw, cn='Times New Roman')


def add_references(doc, ctx):
    add_heading(doc, ctx, 1, '参考文献', page_break=True)
    for i, key in enumerate(ctx.cite_order):
        entry = ctx.refs.get(key, '【待补：文献 %s 的著录信息】' % key)
        if key not in ctx.refs:
            TODOS.append('【待补：文献 %s 的著录信息】' % key)
        p = doc.add_paragraph()
        fmt_par(p, align='justify', indent_chars=0, half_line_space=False, before_pt=3, after_pt=3)
        emit_inline(ctx, p, '[%d]%s' % (i + 1, entry), cn='楷体', size=PT_WU)
    unused = [k for k in ctx.refs if k not in ctx.cite_order]
    if unused:
        log('INFO 文献表中未被正文引用（不输出）的条目 %d 条: %s' % (len(unused), ', '.join(unused)))


def fix_body_footer(doc):
    sec = doc.sections[-1]
    ftr = sec.footer
    el = ftr._element
    for child in list(el):
        el.remove(child)
    p = ftr.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(p.add_run('第 '), size=PT_XIAOWU)
    add_field(p, ' PAGE ', size=PT_XIAOWU)
    set_run_font(p.add_run(' 页 共 '), size=PT_XIAOWU)
    add_field(p, ' SECTIONPAGES ', size=PT_XIAOWU)
    set_run_font(p.add_run(' 页'), size=PT_XIAOWU)


def count_words(text):
    text = re.sub(r'!\[.*?\]\(.*?\)(\{.*?\})?', '', text)
    text = re.sub(r'\[@[^\]]+\]|\{#[^}]+\}|@(?:fig|tbl|eq):[\w\-]+', '', text)
    text = re.sub(r'\$[^$]*\$', '式', text)
    cjk = len(re.findall(r'[\u4e00-\u9fff]', text))
    latin = len(re.findall(r'[A-Za-z0-9][A-Za-z0-9\.\-]*', text))
    return cjk, latin


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='thesis_draft_v0.docx')
    ap.add_argument('--no-word', action='store_true', help='不调用 Word 更新目录和导出 PDF')
    args = ap.parse_args()
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)

    ctx = Ctx()
    load_refs(ctx)

    # 读各章
    chapters = []
    stats = []
    for idx, (fn, default_title, outline) in enumerate(CHAPTERS):
        num = str(idx + 1)
        path = os.path.join(ROOT, fn)
        if os.path.exists(path):
            md = read(path)
            blocks = parse_blocks(md)
            title = default_title
            for b in blocks:
                if b[0] == 'h' and b[1] == 1:
                    title = strip_manual_number(1, b[2]); break
            stats.append((fn, count_words(md)))
        else:
            log('INFO 缺少 %s，用占位大纲代替' % fn)
            title = default_title
            blocks = []
            for s in outline:
                blocks.append(('h', 2, s))
                blocks.append(('p', '【待补：本节由另一位主笔撰写，合稿时替换】'))
            stats.append((fn + '（占位）', (0, 0)))
        chapters.append((num, title, blocks))

    abs_md = read(os.path.join(ROOT, 'ch0_abstract.md')) if os.path.exists(os.path.join(ROOT, 'ch0_abstract.md')) else ''
    ack_md = read(os.path.join(ROOT, 'ack.md')) if os.path.exists(os.path.join(ROOT, 'ack.md')) else ''
    app_md = read(os.path.join(ROOT, 'appendix.md')) if os.path.exists(os.path.join(ROOT, 'appendix.md')) else ''

    scan_inline(ctx, abs_md)
    del ctx.cite_order[:]            # 摘要不引文献；引用顺序从正文起算
    first_pass(ctx, chapters)
    app_blocks = parse_blocks(app_md) if app_md.strip() else []
    if app_blocks:
        first_pass(ctx, [('A', '附录', app_blocks)])
    scan_inline(ctx, ack_md)
    convert_math(ctx)

    # 组装
    doc = docx.Document(TEMPLATE)
    sect1, sect2 = prepare_front(doc)
    style_toc(doc)
    add_toc(doc, ctx)
    end_section(doc, sect1)
    add_abstracts(doc, ctx, abs_md)
    end_section(doc, sect2)
    first = True
    for num, title, blocks in chapters:
        emit_chapter(doc, ctx, num, title, blocks)
        first = False
    add_references(doc, ctx)
    add_heading(doc, ctx, 1, '致谢', page_break=True)
    for b in parse_blocks(ack_md):
        if b[0] == 'p':
            add_body_par(doc, ctx, b[1])
    if app_blocks:
        title = '附录'
        for b in app_blocks:
            if b[0] == 'h' and b[1] == 1:
                title = b[2]; break
        add_heading(doc, ctx, 1, title, page_break=True)
        nf = nt = ne = 0
        for b in app_blocks:
            if b[0] == 'h' and b[1] > 1:
                add_heading(doc, ctx, min(b[1], 3), b[2])
            elif b[0] == 'p':
                add_body_par(doc, ctx, b[1])
            elif b[0] == 'img':
                nf += 1; add_figure(doc, ctx, b[1], b[2], b[3], '图 A-%d' % nf)
            elif b[0] == 'tbl':
                nt += 1; add_table(doc, ctx, b[1], b[3], '表 A-%d' % nt)
            elif b[0] == 'eq':
                ne += 1; add_equation(doc, ctx, b[1], '(A-%d)' % ne)
    fix_body_footer(doc)
    # 首章不需要 pageBreakBefore（分节符已换页）——保留也无害：Word 不会产生空页

    out = os.path.join(OUT_DIR, args.out)
    doc.save(out)
    log('已生成 %s' % out)

    # 用 Word 更新目录、页码并导出 PDF
    if not args.no_word:
        pdf = os.path.splitext(out)[0] + '.pdf'
        ps1 = os.path.join(HERE, 'docx2pdf.ps1')
        try:
            r = subprocess.check_output(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ps1,
                                         '-In', out, '-Out', pdf, '-UpdateFields'], stderr=subprocess.STDOUT)
            log('Word: ' + r.decode('mbcs', 'replace').strip())
            log('已导出 %s' % pdf)
        except Exception as ex:
            log('WARN 调用 Word 失败（目录需在 Word 中手工按 Ctrl+A、F9 更新）: %r' % ex)

    # 构建报告
    rep = ['# 构建报告', '']
    total_c = total_l = 0
    rep.append('## 字数（中文字 / 西文词；不含图表公式标记）')
    extra = [('ch0_abstract.md', count_words(abs_md)), ('ack.md', count_words(ack_md))]
    for fn, (c, l) in stats + extra:
        rep.append('- %s: 中文 %d 字，西文 %d 词' % (fn, c, l))
        if fn.startswith('ch') and not fn.startswith('ch0'):
            total_c += c; total_l += l
    rep.append('- 正文 6 章合计: 中文 %d 字，西文 %d 词' % (total_c, total_l))
    rep += ['', '## 参考文献', '- 正文引用 %d 条' % len(ctx.cite_order)]
    cn_refs = sum(1 for k in ctx.cite_order if re.search(r'[\u4e00-\u9fff]', ctx.refs.get(k, '').split('[')[0]))
    rep.append('- 其中中文 %d 条，外文 %d 条' % (cn_refs, len(ctx.cite_order) - cn_refs))
    rep.append('- 预印本（[EB/OL]） %d 条' % sum(1 for k in ctx.cite_order if '[EB/OL]' in ctx.refs.get(k, '')))
    rep += ['', '## 待补与待核对（%d 处）' % len(TODOS)] + ['- ' + t for t in TODOS]
    rep += ['', '## 构建日志'] + ['- ' + l for l in LOG]
    with io.open(os.path.join(OUT_DIR, 'build_report.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(rep) + '\n')
    with io.open(os.path.join(OUT_DIR, 'todo_list.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(TODOS) + '\n')
    log('构建报告: %s' % os.path.join(OUT_DIR, 'build_report.md'))


if __name__ == '__main__':
    main()
