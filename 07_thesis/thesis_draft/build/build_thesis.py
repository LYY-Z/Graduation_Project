# -*- coding: utf-8 -*-
"""
毕业论文合稿脚本：把某个源稿目录下的各章 Markdown 合成符合 FORMAT_SPEC.md 的 docx。

用法:
    python build_thesis.py --template <范例.docx> [--src 源稿目录] [--out 文件名.docx] [--no-word]
    （也可以用环境变量 THESIS_TEMPLATE 给出范例路径。范例含学校名称，放在仓库外。）

依赖: Python 3.7+, python-docx, lxml, Pillow, pandoc（LaTeX 公式转 Word 公式）,
      本机 Word（更新目录与页码、检查表格跨页、导出 PDF；--no-word 时跳过）。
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
SRC = ROOT                                        # 源稿目录，--src 覆盖
FIG_DIRS = []                                     # 找图顺序: <src>/figs, thesis_draft/figs, --fig-dir
TITLE_CN = '机器人自适应运动控制方法研究与实现'
TITLE_EN = 'Research and Implementation of Adaptive Motion Control Methods for Robots'
PLACEHOLDER = '（待填）'
AUTHOR = 'author'                                 # docx/PDF 元数据里的作者名
TABLE_SPLITS = {}                                 # 表序号 -> 续表起始行（由 Word 排版结果回填）
TABLE_ROWS = {}                                   # 表序号 -> 行数（含表头）
TABLE_NUMS = {}                                   # 表序号 -> 表号文字
TABLE_CAPS = {}                                   # 表序号 -> 表题全文
FIG_USED = []                                     # 正文插图源文件（按出现顺序）


def restore_picture_resolution(pdf, first_page=8):
    """Word 导出 PDF 时把插图降到 200 dpi；按顺序换回源图。宽高比对不上的不换并告警。"""
    import fitz
    from PIL import Image
    done = 0
    with fitz.open(pdf) as d:
        slots = []
        for n in range(first_page, len(d)):
            infos = d[n].get_image_info(xrefs=True)
            slots += [(n, i) for i in sorted(infos, key=lambda i: i['bbox'][1])]
        if len(slots) != len(FIG_USED):
            log('WARN PDF 插图数 %d 与源图数 %d 不符，未替换' % (len(slots), len(FIG_USED)))
            return
        for (n, info), src in zip(slots, FIG_USED):
            w, h = Image.open(src).size
            x0, y0, x1, y1 = info['bbox']
            if abs((x1 - x0) / (y1 - y0) / (w / float(h)) - 1) > 0.02:
                log('WARN 插图宽高比对不上，未替换: %s' % os.path.basename(src))
                continue
            d[n].replace_image(info['xref'], filename=src)
            done += 1
        tmp = pdf + '.tmp'
        d.save(tmp, garbage=3, deflate=True)
    os.replace(tmp, pdf)
    log('PDF 插图换回源分辨率 %d 幅' % done)


def cont_page(pdf, num_text):
    """“续表”题注所在的 PDF 页号（找不到为 None）。整表被同页约束带到下一页时它会后移。"""
    import fitz
    return text_page(pdf, '续' + num_text)


def text_page(pdf, key, first_after=8):
    """正文中含该文字（忽略空白与连字符差异）的首个 PDF 页号；跳过前置部分。"""
    import fitz
    norm = lambda s: re.sub(r'[\s$\\{}]', '', s).replace('\u2011', '-').replace('\u2010', '-')
    key = norm(key)
    with fitz.open(pdf) as d:
        for n, page in enumerate(d):
            if n >= first_after and key in norm(page.get_text()):
                return n
    return None
ALG_SPLITS = {}                                   # 算法编号 -> 续框起始行（同上）


def src_path(name):
    """源稿目录里没有的公共文件（refs、致谢、附录）退回到 thesis_draft/。章节文件不回退。"""
    p = os.path.join(SRC, name)
    if os.path.exists(p) or name.startswith('ch'):
        return p
    q = os.path.join(ROOT, name)
    if os.path.exists(q):
        log('INFO %s 不在源稿目录，使用 thesis_draft/ 下的版本' % name)
        return q
    return p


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
            after_pt=None, keep_next=False, page_break_before=False, left_chars=0, outline=None, keep_lines=False):
    ppr = p._p.get_or_add_pPr()
    for tag in ('w:spacing', 'w:ind', 'w:jc', 'w:keepNext', 'w:pageBreakBefore', 'w:numPr',
                'w:snapToGrid', 'w:outlineLvl', 'w:tabs', 'w:widowControl', 'w:adjustRightInd',
                'w:textAlignment', 'w:keepLines', 'w:overflowPunct'):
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
    if keep_lines:
        els.append(OxmlElement('w:keepLines'))
    if page_break_before:
        els.append(OxmlElement('w:pageBreakBefore'))
    wc = OxmlElement('w:widowControl'); wc.set(qn('w:val'), '1')
    els.append(wc)
    op = OxmlElement('w:overflowPunct'); op.set(qn('w:val'), '0')     # 行末标点不允许越出右边界
    els += [num, op, sp, ind, jc]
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
RE_TODO = re.compile(r'【(?:待补|待核对|待填|未核对)[^】]*】')


def strip_manual_number(level, text):
    """去掉手写编号。只有一级标题去“第 N 章”；二级以下的“第 5 章用到的规则”是正文内容。"""
    if level == 1:
        text = re.sub(r'^第\s*[0-9一二三四五六七八九十]+\s*章\s*', '', text)
    pat = {1: r'^\d+\.\s+', 2: r'^\d+\.\d+\s+', 3: r'^\d+\.\d+\.\d+\s+', 4: r'^[（(]\d+[)）]\s*'}[level]
    return re.sub(pat, '', text).strip()


HAN = re.compile(r'[\u4e00-\u9fff]')
CJK_CLASS = r'[\u2018\u2019\u201c\u201d\u2014\u2026\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]'


def tidy_spaces(text):
    """删去汉字/中文标点与西文、数字、公式、引用之间手敲的空格（Word 会自动加中西文间距）。
    纯西文段落不动；$...$ 内部不动；数字与单位之间的空格保留。"""
    if not HAN.search(text):
        return text
    keep = []

    def stash(m):
        keep.append(m.group(0))
        return '\x00%d\x00' % (len(keep) - 1)

    text = re.sub(r'(?<=%s)[ \t]*(\$\\times\$)[ \t]*' % CJK_CLASS, r'\1', text)
    t = re.sub(r'\$[^$\n]+?\$', stash, text)
    t = re.sub(r'([。：]\*\*)[ \t]+', r'\1', t)
    t = re.sub(r'(?<=%s)[ \t]+' % CJK_CLASS, '', t)
    t = re.sub(r'[ \t]+(?=%s)' % CJK_CLASS, '', t)
    return re.sub(r'\x00(\d+)\x00', lambda m: keep[int(m.group(1))], t)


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
        if st.startswith('```'):
            flush()
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith('```'):
                buf.append(lines[i].rstrip()); i += 1
            i += 1
            blocks.append(('code', buf)); continue
        m = RE_HEADING.match(st)
        if m:
            flush(); blocks.append(('h', len(m.group(1)), m.group(2))); i += 1; continue
        m = re.match(r'^\*\*(算法\s*[0-9A-Z]+-\d+)\*\*\s*(.*)$', st)
        if m:
            flush()
            i += 1
            body = []
            while i < len(lines) and (not lines[i].strip() or lines[i].strip().startswith('>')):
                t = lines[i].strip().lstrip('>').strip()
                if t:
                    body.append(t)
                i += 1
            if body:
                blocks.append(('alg', m.group(1), m.group(2), body)); continue
            para.append(st); continue
        m = RE_IMG.match(st)
        if m:
            flush(); ms = re.search(r'scale=([0-9.]+)', st)
            blocks.append(('img', m.group(1), m.group(2), m.group(4), float(ms.group(1)) if ms else 1.0)); i += 1; continue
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
    # 行内公式里的 | （如绝对值 $|x|$）不作分列符
    row = re.sub(r'\$[^$\n]+?\$', lambda m: re.sub(r'(?<!\\)\|', '\x00', m.group(0)), row)
    cells = re.split(r'(?<!\\)\|', row)
    return [c.strip().replace('\\|', '|').replace('\x00', '|') for c in cells]


RE_INLINE = re.compile(
    r'(\$[^$\n]+?\$)'                                  # 行内公式
    r'|(\[@[^\]]+\])'                                  # 引用
    r'|(@(?:fig|tbl|eq):[A-Za-z0-9_\-]+)'              # 图表公式引用
    r'|(\*\*.+?\*\*)'                                  # 加粗
    r'|(`[^`]+`)'                                      # 代码
    r'|(<sup>.*?</sup>)'
    r'|(<sub>.*?</sub>)'
    r'|(【(?:待补|待核对|待填|未核对)[^】]*】)'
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
        self.omml = {}          # latex -> oMath 元素（行内）
        self.disp = []          # 独立公式
        self.omml_disp = {}     # latex -> oMath 元素（独立公式样式）
        self.ntable = 0         # 正文数据表计数
        self.bid = 100

    def cite_num(self, key):
        if key not in self.cite_order:
            self.cite_order.append(key)
        return self.cite_order.index(key) + 1


def load_refs(ctx):
    for fn in ('refs.md', 'refs_extra.md'):
        path = src_path(fn)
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
            elif b[0] == 'alg':
                scan_inline(ctx, b[2])
                for ln in b[3]:
                    scan_inline(ctx, ln)
            elif b[0] == 'eq':
                ne += 1
                ctx.disp.append(b[1])
                if b[2]:
                    ctx.labels[b[2]] = '式 (%s-%d)' % (num, ne)


def _pandoc_math(exprs, delim):
    """返回 {latex: oMath 元素}。delim 为 '$'（行内）或 '$$'（独立公式：上下限在上下、分式不缩小）。"""
    uniq = []
    for m in exprs:
        if m not in uniq:
            uniq.append(m)
    result = {}
    if not uniq:
        return result
    tmp = tempfile.mkdtemp(prefix='thesis_math_')
    src = os.path.join(tmp, 'm.md')
    out = os.path.join(tmp, 'm.docx')
    with io.open(src, 'w', encoding='utf-8') as f:
        for m in uniq:
            t = re.sub(r'\s+', ' ', m)                      # 数集、区间的逗号后加窄空格
            t = re.sub(r'(?<=[0-9]),(?=[0-9])|(?<=[0-9]),(?=\\dots)|(?<=\\dots),(?=[0-9])|(?<=\\pi),(?=\\pi)', r',\\,', t)
            f.write('%s%s%s\n\n' % (delim, t, delim))
    try:
        subprocess.check_call(['pandoc', '-f', 'markdown', '-t', 'docx', '-o', out, src])
    except Exception as ex:
        log('WARN pandoc 公式转换失败，公式将以文本输出: %r' % ex)
        return result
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
            result[m] = om[0]
        else:
            log('WARN 公式未能转换: %s' % m)
    return result


def convert_math(ctx):
    ctx.omml = _pandoc_math(ctx.math, '$')
    ctx.omml_disp = _pandoc_math(ctx.disp, '$$')


M_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/math'


def _m(tag):
    return '{%s}%s' % (M_NS, tag)


def _math_rpr(size):
    half = str(int(round(size * 2)))
    return parse_xml('<w:rPr %s><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" w:eastAsia="宋体"/>'
                     '<w:sz w:val="%s"/><w:szCs w:val="%s"/></w:rPr>' % (nsdecls('w'), half, half))


def sized_math(om, size):
    """复制 oMath，给每个 m:r 和结构控制符写入字号（否则沿用样式 Normal 的 10.5 磅）。"""
    om = copy.deepcopy(om)
    for r in om.iter(_m('r')):
        for old in r.findall(qn('w:rPr')):
            r.remove(old)
        mrpr = r.find(_m('rPr'))
        r.insert(0 if mrpr is None else 1, _math_rpr(size))
    for name in ('f', 'd', 'nary', 'sSub', 'sSup', 'sSubSup', 'func', 'rad', 'limLow', 'limUpp', 'acc', 'bar',
                 'groupChr', 'eqArr', 'm'):
        for el in om.iter(_m(name)):
            pr = el.find(_m(name + 'Pr'))
            if pr is None:
                pr = el.makeelement(_m(name + 'Pr'), {})
                el.insert(0, pr)
            for old in pr.findall(_m('ctrlPr')):
                pr.remove(old)
            ctrl = pr.makeelement(_m('ctrlPr'), {})
            ctrl.append(_math_rpr(size))
            pr.append(ctrl)
    return om


def no_break(om):
    """短公式（如 k=4）放进不可断行的 m:box，避免在等号处换行。"""
    text = ''.join(t.text or '' for t in om.iter(_m('t')))
    if len(text) <= 18 and re.search('[=<>≤≥∈]', text):
        box = parse_xml('<m:box xmlns:m="%s"><m:boxPr><m:noBreak m:val="1"/></m:boxPr><m:e/></m:box>' % M_NS)
        for el in list(om):
            box[1].append(el)
        om.append(box)
    return om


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


RE_PM_TIMES = re.compile(r'(?<=[0-9A-Za-z\u4e00-\u9fff])[ \u00a0]*([±×])[ \u00a0]*(?=[0-9])')


def add_text(p, val, cn, size, bold, italic):
    """中文段落里的引号、破折号、省略号单独成 run，用中文字体渲染。"""
    if cn == 'Times New Roman':
        set_run_font(p.add_run(val), cn=cn, size=size, bold=bold, italic=italic)
        return
    val = re.sub(r'%(?=[\u4e00-\u9fff])', '%\u2009', val)
    val = RE_PM_TIMES.sub('\u2009\\1\u2009', val)                  # 表内、表注、正文的 ± × 两侧同为窄空格
    val = re.sub(r'(?<=[\u4e00-\u9fff])(?=[+\u2212±][0-9])', '\u2009', val)
    for k, part in enumerate(re.split(r'([\u2018\u2019\u201c\u201d\u2014\u2026]+)', val)):
        if not part:
            continue
        if k % 2:
            run = set_run_font(p.add_run(part), cn=cn, en=cn, size=size, bold=bold, italic=italic)
            run._r.rPr.find(qn('w:rFonts')).set(qn('w:hint'), 'eastAsia')
        else:
            set_run_font(p.add_run(part), cn=cn, size=size, bold=bold, italic=italic)


GREEK = {'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ', 'epsilon': 'ε', 'eta': 'η',
         'theta': 'θ', 'kappa': 'κ', 'lambda': 'λ', 'mu': 'μ', 'pi': 'π', 'sigma': 'σ', 'phi': 'φ'}


TEX_LETTER = dict(GREEK, rho='ρ', tau='τ', omega='ω', nu='ν', xi='ξ', zeta='ζ', chi='χ', psi='ψ',
                  varepsilon='ε', varphi='φ')
TEX_UPPER = {'Delta': 'Δ', 'Sigma': 'Σ', 'Omega': 'Ω', 'Theta': 'Θ', 'Phi': 'Φ', 'Gamma': 'Γ', 'Lambda': 'Λ'}
TEX_BINARY = {'=': '=', '<': '<', '>': '>', '+': '+', '-': '\u2212', 'times': '×', 'pm': '±', 'le': '≤', 'leq': '≤',
              'ge': '≥', 'geq': '≥', 'approx': '≈', 'in': '∈', 'ne': '≠', 'neq': '≠', 'to': '→', 'sim': '∼',
              'leftarrow': '←', 'rightarrow': '→', 'cdot': '·', 'subseteq': '⊆', 'll': '≪', 'gg': '≫'}
TEX_OTHER = {'infty': '∞', 'dots': '…', 'ldots': '…', 'cdots': '⋯', '{': '{', '}': '}', '%': '%', ',': '\u2009',
             ';': '\u2009', ' ': ' ', 'mid': ' | ', '|': '‖'}
RE_TEX = re.compile(r'\\[A-Za-z]+|\\.|[0-9]+(?:\.[0-9]+)?|\s+|.', re.S)


def tex_runs(latex):
    '''简单公式 -> [(文字, 斜体, 上下标)]；分式、求和、帽号、上下标叠放等返回 None（仍用公式对象）。'''
    toks = [t for t in RE_TEX.findall(latex) if not t.isspace()]
    pos = [0]

    def group(vert, upright):
        out = []
        while pos[0] < len(toks) and toks[pos[0]] != '}':
            if not atom(out, vert, upright):
                return None
        return out

    def atom(out, vert, upright):
        t = toks[pos[0]]
        pos[0] += 1
        name = t[1:] if t.startswith('\\') else None
        if t == '{':
            g = group(vert, upright)
            if g is None or pos[0] >= len(toks):
                return False
            pos[0] += 1
            out.extend(g)
        elif t in ('_', '^'):
            if vert or pos[0] >= len(toks) or not out or out[-1][2]:     # 嵌套或叠放的上下标
                return False
            return atom(out, 'sub' if t == '_' else 'sup', upright)
        elif name in ('mathrm', 'text', 'operatorname', 'textrm'):
            return pos[0] < len(toks) and atom(out, vert, True)
        elif name in ('left', 'right'):
            return True
        elif name == 'hat':                       # 只处理有预组合字形的 ĉ、Â
            arg = []
            if pos[0] >= len(toks) or not atom(arg, vert, upright) or len(arg) != 1 or arg[0][0] not in ('c', 'A'):
                return False
            out.append(({'c': '\u0109', 'A': '\u00c2'}[arg[0][0]], True, vert))
        elif name == 'mathcal':
            arg = []
            return False                          # 花体统一用公式对象，避免同一符号两种字形
        elif name in TEX_LETTER:
            out.append((TEX_LETTER[name], True, vert))
        elif name in TEX_UPPER:
            out.append((TEX_UPPER[name], False, vert))
        elif t in TEX_BINARY or name in TEX_BINARY:
            op = TEX_BINARY[name if name in TEX_BINARY else t]
            prev = out[-1][0].rstrip('\u00a0 ') if out else ''
            unary = not prev or prev[-1] in '([{,=<>+\u2212×±≤≥≈∈≠→∼←'
            sp = '' if vert or unary else '\u00a0'
            out.append((sp + op + sp, False, vert))
        elif name in TEX_OTHER:
            out.append((TEX_OTHER[name], False, vert))
        elif name is not None:
            return False
        elif t == ',':
            out.append((',' if vert else ', ', False, vert))
        elif t == "'":
            out.append(('′', False, vert))
        elif re.match(r'[A-Za-z]$', t):
            out.append((t, not upright, vert))
        elif re.match(r'[0-9.()\[\]|/:!*]+$', t):
            out.append((t, False, vert))
        else:
            return False
        return True

    res = group(None, False)
    if res is None or pos[0] != len(toks):
        return None
    # 同一底数先下标后上标（或相反）即为叠放
    for a, b in zip(res, res[1:]):
        if a[2] and b[2] and a[2] != b[2]:
            return None
    return res


def emit_inline(ctx, p, text, cn='宋体', size=PT_XIAOSI, bold=None, italic=None, tidy=True, plain=False):
    text = fix_quotes(text)
    if tidy:
        text = tidy_spaces(text)
    toks = tokenize_inline(text)
    for ti, (kind, val) in enumerate(toks):
        if kind == 'text':
            if ti and toks[ti - 1][0] == 'math':
                op = toks[ti - 1][1].strip() in ('\\times', '\\pm')
                val = val.lstrip(' ') if op else re.sub(r'^ (?=[A-Za-z])', '\u2009', val)   # 公式后 Word 另加间距
            if ti + 1 < len(toks) and toks[ti + 1][0] == 'math' and toks[ti + 1][1].strip() in ('\\times', '\\pm'):
                val = val.rstrip(' ')
            if val:
                add_text(p, val, cn, size, bold, italic)
        elif kind == 'math' and val.strip() in ('\\times', '\\pm'):       # 单独的运算符：普通文字，两侧各一个窄空格
            set_run_font(p.add_run('\u2009%s\u2009' % ('×' if 'times' in val else '±')), cn=cn, size=size)
        elif kind == 'math':
            om = ctx.omml.get(val)
            runs = tex_runs(val) if plain else None
            if runs is not None:
                merged = []
                for t, it, vert in runs:
                    if merged and merged[-1][1:] == [it, vert]:
                        merged[-1][0] += t
                    else:
                        merged.append([t, it, vert])
                for t, it, vert in merged:
                    r = set_run_font(p.add_run(t), cn=cn, size=size, bold=bold, italic=True if it else italic)
                    if vert:
                        r.font.subscript, r.font.superscript = vert == 'sub', vert == 'sup'
            elif om is not None:
                # 公式对象与汉字之间 Word 不加自动间距，补一个窄空格
                before = ''.join(t.text or '' for t in p._p.iter(qn('w:t')))[-1:]
                after = toks[ti + 1][1][:1] if ti + 1 < len(toks) and toks[ti + 1][0] == 'text' else ''
                if HAN.match(before):
                    set_run_font(p.add_run('\u2009'), cn=cn, size=size)
                p._p.append(no_break(sized_math(om, size)))
                if HAN.match(after):
                    set_run_font(p.add_run('\u2009'), cn=cn, size=size)
            else:
                set_run_font(p.add_run(val), cn=cn, size=size, italic=True)
        elif kind == 'cite':
            nums = []
            for k in val:
                if k not in ctx.refs:
                    log('WARN 引用了未定义的文献 key: %s' % k)
                nums.append(ctx.cite_num(k))
            set_run_font(p.add_run('\u200d[%s]' % compress_nums(nums)), cn=cn, size=size, sup=True)
        elif kind == 'ref':
            lab = ctx.labels.get(val)
            if lab is None:
                log('WARN 未定义的图表公式标签: %s' % val)
                set_run_font(p.add_run('【待核对：未定义标签 %s】' % val), cn=cn, size=size, highlight='yellow')
            else:
                lab = lab.replace(' ', '')
                before = ''.join(t.text or '' for t in p._p.iter(qn('w:t'))).rstrip()
                if before and before[-1] == lab[0]:      # 源稿手写的“式”“图”“表”不再重复
                    lab = lab[1:]
                set_run_font(p.add_run(lab), cn=cn, size=size, bold=bold)
        elif kind == 'bold':
            emit_inline(ctx, p, val, cn=cn, size=size, bold=True, italic=italic, tidy=False, plain=plain)
        elif kind == 'italic':
            emit_inline(ctx, p, val, cn=cn, size=size, bold=bold, italic=True, tidy=False, plain=plain)
        elif kind == 'code':
            set_run_font(p.add_run(val), cn=cn, size=size, bold=bold)
        elif kind == 'sup':
            set_run_font(p.add_run(val), cn=cn, size=size, sup=True)
        elif kind == 'sub':
            r = set_run_font(p.add_run(val), cn=cn, size=size); r.font.subscript = True
        elif kind == 'todo':
            val = re.sub(r'@((?:fig|tbl|eq):[A-Za-z0-9_\-]+)', lambda m: ctx.labels.get(m.group(1), m.group(1)), val)
            # 标记内的简单公式（如 $\sigma$）按普通文字输出
            val = re.sub(r'\$([^$]+)\$', lambda m: re.sub(r'\\([A-Za-z]+)',
                         lambda g: GREEK.get(g.group(1), g.group(1)), m.group(1)), val)
            set_run_font(p.add_run(val), cn=cn, size=size, bold=bold, highlight='yellow')


# ----------------------------------------------------------------------------
# 输出各类块
# ----------------------------------------------------------------------------
def add_heading(doc, ctx, level, text, numbered_prefix='', page_break=False):
    style = {1: 'Heading 1', 2: 'Heading 2', 3: 'Heading 3'}.get(level)
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    size = {1: PT_XIAOER, 2: PT_SAN, 3: PT_XIAOSAN, 4: PT_XIAOSI}[level]
    fmt_par(p, align='center' if level == 1 else 'justify', indent_chars=2 if level == 4 else 0,
            keep_next=True, keep_lines=True, page_break_before=page_break)
    if numbered_prefix:          # 编号也用黑体
        set_run_font(p.add_run(numbered_prefix + '\u2002'), cn='黑体', en='黑体', size=size, bold=True)
    emit_inline(ctx, p, text, cn='黑体', size=size, bold=True)
    if style:                    # 标题内的西文与编号同用黑体；写在样式里，目录条目才不会继承
        srpr = doc.styles[style].element.get_or_add_rPr()
        for el in srpr.findall(qn('w:rFonts')):
            srpr.remove(el)
        srpr.insert(0, parse_xml('<w:rFonts %s w:ascii="黑体" w:hAnsi="黑体" w:eastAsia="黑体" w:cs="黑体"/>'
                                 % nsdecls('w')))
        for rpr in list(p._p.iter(qn('w:rPr'))):
            for el in rpr.findall(qn('w:rFonts')):
                rpr.remove(el)
    return p


RE_RUNIN = re.compile(r'^\s*\*\*[^*]{1,30}\*\*\s*[。：]?\s*$')     # 独占一段的加粗小标题


BODY_PITCH = 468          # 正文一行的实测高度（23.4 磅），单位缇


RE_TALL = re.compile(r'\\hat|\\mathcal|\\tilde|\\dot|_\{?(?:j|p\b|f\b|\\varphi|\\theta)|\\mathrm\{cmd\}|\\kappa')


def fix_line_height(p, text):
    """正文一律 1.5 倍行距；只有含帽号、下伸下标等会撑高行距的公式的段落改用等高的固定值。"""
    if not any(RE_TALL.search(m) for m in re.findall(r'\$([^$\n]+)\$', text)):
        return
    om = p._p.findall(_m('oMath'))
    if om and not any(e for o in om for t in ('f', 'nary', 'eqArr', 'm', 'limLow', 'limUpp', 'rad')
                      for e in [next(o.iter(_m(t)), None)] if e is not None):
        sp = p._p.pPr.find(qn('w:spacing'))
        sp.set(qn('w:line'), str(BODY_PITCH))
        sp.set(qn('w:lineRule'), 'exact')


def all_plain(text):
    return all(tex_runs(m) is not None for m in re.findall(r'\$([^$\n]+)\$', text))


def add_body_par(doc, ctx, text, indent=2, keep_next=False):
    keep_next = keep_next or bool(RE_RUNIN.match(text))           # 小标题不单独落在页末
    p = doc.add_paragraph()
    fmt_par(p, align='justify', indent_chars=indent, keep_next=keep_next)
    emit_inline(ctx, p, text)
    fix_line_height(p, text)
    return p


RE_NOTE = re.compile(r'^\s*(\*\*)?注\s*[0-9]*\s*[:：]')


def is_note(b):
    return b is not None and b[0] == 'p' and bool(RE_NOTE.match(b[1]))


def add_note(doc, ctx, text, keep_next=False):
    """图、表下方的“注：……”：五号宋体，不缩进。"""
    p = doc.add_paragraph()
    fmt_par(p, align='justify', indent_chars=0, half_line_space=False, before_pt=0, after_pt=6, keep_next=keep_next)
    emit_inline(ctx, p, text, size=PT_WU)


def add_code(doc, lines):
    for k, ln in enumerate(lines):
        p = doc.add_paragraph()
        fmt_par(p, align='left', indent_chars=0, line=1.0, half_line_space=False, before_pt=0, after_pt=0,
                keep_next=k < len(lines) - 1)
        set_run_font(p.add_run(ln), en='Consolas', size=PT_WU)


def find_fig(path):
    base = os.path.basename(path)
    cands = [path] if os.path.isabs(path) else [os.path.join(SRC, path)]
    cands += [os.path.join(d, base) for d in FIG_DIRS]
    for c in cands:
        if os.path.exists(c):
            return c
    return None


def add_figure(doc, ctx, caption, path, label, num_text, note_follows=False, scale=1.0):
    fp = find_fig(path)
    p = doc.add_paragraph()
    fmt_par(p, align='center', indent_chars=0, line=1.0, half_line_space=False, before_pt=6, after_pt=0,
            keep_next=True)
    if fp:
        FIG_USED.append(fp)
        from PIL import Image
        im = Image.open(fp)
        w, h = im.size
        dpi = im.info.get('dpi', (0, 0))[0]
        max_w, max_h = 14.0, 19.0
        # 按图的设计尺寸 1:1 插入（图内字号即纸面字号），超出版心才缩小
        width = min(max_w, w / float(dpi) * 2.54) if dpi and dpi > 150 else max_w
        if h / float(w) * width > max_h:
            width = max_h * w / float(h)
        width *= scale
        p.add_run().add_picture(fp, width=Cm(width))
    else:
        log('WARN 找不到图片: %s' % path)
        set_run_font(p.add_run('【待补：图片 %s】' % os.path.basename(path)), highlight='yellow')
    c = doc.add_paragraph()
    fmt_par(c, align='center', indent_chars=0, line=1.5, half_line_space=False, before_pt=3,
            after_pt=1 if note_follows else 6,
            keep_next=note_follows, keep_lines=True)
    emit_inline(ctx, c, '%s\u3000%s' % (num_text, caption), size=PT_WU)


def set_cell_border(cell, **kw):
    tcpr = cell._tc.get_or_add_tcPr()
    b = tcpr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders')
        anchor = None
        for tag in ('w:shd', 'w:noWrap', 'w:tcMar', 'w:textDirection', 'w:tcFitText', 'w:vAlign', 'w:hideMark'):
            anchor = tcpr.find(qn(tag))
            if anchor is not None:
                break
        if anchor is not None:
            anchor.addprevious(b)
        else:
            tcpr.append(b)
    for edge, sz in kw.items():
        el = b.find(qn('w:' + edge))
        if el is None:
            el = OxmlElement('w:' + edge); b.append(el)
        if sz:
            el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), str(sz)); el.set(qn('w:color'), '000000')
            el.set(qn('w:space'), '0')
        else:
            el.set(qn('w:val'), 'nil')


def _disp(text, ctx):
    """估算排版宽度用的可见文字。"""
    # 未填的占位按填好后的数值估宽，使版面与定稿一致
    text = re.sub(r'【待填:[^】]*】', '0.000', text)
    text = tidy_spaces(text)
    text = re.sub(r'@((?:fig|tbl|eq):[A-Za-z0-9_\-]+)', lambda m: ctx.labels.get(m.group(1), m.group(1)), text)
    text = re.sub(r'\[@[^\]]+\]', '[00]', text)

    def math(m):
        t = m.group(1)
        t = re.sub(r'\\(mathrm|mathbf|mathbb|mathcal|hat|bar|dot|tilde|operatorname|text)', '', t)
        t = re.sub(r'\\times(?![A-Za-z])', '+++', t)          # 乘号两侧留空，渲染比字符数宽
        t = re.sub(r'\\(cdot|pm|le|ge|to|in)(?![A-Za-z])', '+', t)
        t = re.sub(r'\\[,;!]', '', t)
        t = re.sub(r'\\[A-Za-z]+', 'x', t)
        return re.sub(r'[{}^_\\]', '', t)

    text = re.sub(r'\$([^$]+)\$', math, text)
    return text.replace('**', '').replace('<sup>', '').replace('</sup>', '').replace('<sub>', '').replace('</sub>', '')


def _width(s):
    """五号字下的宽度（twips）：汉字与全角 210，西文约 115。"""
    s = RE_PM_TIMES.sub('\u2009\\1\u2009', s)
    return sum(210 if ord(c) > 0x2E7F or c in '“”‘’—…' else 40 if c == '\u2009' else 115 for c in s)


def _min_width(data, ci, ctx):
    """一列不宜再窄的宽度：最长的不可断西文或数值，以及至少四个汉字。"""
    cells = [_disp(r[ci], ctx) if ci < len(r) else '' for r in data]
    tokens = [t for c in cells if len(c) <= 16 for t in re.findall(
        r'(?:[图表式]\s?)?[A-Za-z0-9_\-.+−–±×()\[\]⁻]+(?:\[00\])?', c)]
    han = max([len(c) for c in cells if HAN.search(c)] + [0])
    return max([420, min(han, 4) * 210] + [int(_width(t) * 1.08) for t in tokens])


def column_widths(data, ncol, ctx, total=None, pad=240):
    total = total or TEXT_WIDTH_TWIPS
    nat, mins = [], []
    for ci in range(ncol):
        cells = [_disp(r[ci], ctx) if ci < len(r) else '' for r in data]
        nat.append(max(_width(c) for c in cells) + pad)
        mins.append(_min_width(data, ci, ctx) + pad)
    if sum(nat) <= total:
        return [int(n * total / float(sum(nat))) for n in nat]
    fixed = {}
    while True:
        rest = [i for i in range(ncol) if i not in fixed]
        share = (total - sum(fixed.values())) / float(len(rest))
        small = [i for i in rest if nat[i] <= share]
        if not small:
            break
        for i in small:
            fixed[i] = nat[i]
    rest = [i for i in range(ncol) if i not in fixed]
    left = total - sum(fixed.values())
    base = sum(mins[i] for i in rest)
    extra = sum(max(nat[i] - mins[i], 1) for i in rest)
    widths = [0] * ncol
    for i in range(ncol):
        if i in fixed:
            widths[i] = fixed[i]
        else:
            widths[i] = mins[i] + (left - base) * max(nat[i] - mins[i], 1) / float(extra)
    if sum(widths) > total or min(widths) <= 0 or left < base:
        widths = [w * total / float(sum(widths)) for w in widths]
    return [int(w) for w in widths]


def _tblpr_set(t, widths, title=None, margins=None):
    """固定列宽；写入 tblCaption 供 Word 端识别数据表。"""
    tblpr = t._tbl.tblPr
    for tag in ('w:tblStyle', 'w:tblW', 'w:jc', 'w:tblBorders', 'w:tblLayout', 'w:tblCellMar', 'w:tblLook',
                'w:tblCaption'):
        for el in tblpr.findall(qn(tag)):
            tblpr.remove(el)
    els = ['<w:tblW %s w:type="dxa" w:w="%d"/>' % (nsdecls('w'), sum(widths)),
           '<w:jc %s w:val="center"/>' % nsdecls('w'),
           '<w:tblBorders %s>%s</w:tblBorders>' % (nsdecls('w'), ''.join(
               '<w:%s w:val="nil"/>' % e for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'))),
           '<w:tblLayout %s w:type="fixed"/>' % nsdecls('w')]
    if margins is not None:
        els.append('<w:tblCellMar %s><w:left w:w="%d" w:type="dxa"/><w:right w:w="%d" w:type="dxa"/></w:tblCellMar>'
                   % (nsdecls('w'), margins, margins))
    if title:
        els.append('<w:tblCaption %s w:val="%s"/>' % (nsdecls('w'), title))
    for x in els:
        tblpr.append(parse_xml(x))
    grid = t._tbl.tblGrid.findall(qn('w:gridCol'))
    for g, w in zip(grid, widths):
        g.set(qn('w:w'), str(w))
    for tr in t._tbl.findall(qn('w:tr')):
        for tc, w in zip(tr.findall(qn('w:tc')), widths):
            tcw = tc.get_or_add_tcPr().get_or_add_tcW()
            tcw.set(qn('w:type'), 'dxa'); tcw.set(qn('w:w'), str(w))


def _row_flags(row, header):
    trpr = row._tr.get_or_add_trPr()
    trpr.append(OxmlElement('w:cantSplit'))
    if header:
        trpr.append(OxmlElement('w:tblHeader'))


def _build_table(doc, ctx, data, ncol, widths, title, keep_after, margins=None):
    t = doc.add_table(rows=len(data), cols=ncol)
    long = len(data) >= 18                        # 长表可跨页（首尾各几行不拆开），跨页后生成续表
    for ri, row in enumerate(data):
        _row_flags(t.rows[ri], ri == 0)
        for ci in range(ncol):
            cell = t.cell(ri, ci)
            txt = row[ci] if ci < len(row) else ''
            p = cell.paragraphs[0]
            fmt_par(p, align='center', indent_chars=0, line=1.0, half_line_space=False, before_pt=2, after_pt=2,
                    keep_next=(ri < len(data) - 1 and (not long or ri < 5 or ri >= len(data) - 4))
                    or (ri == len(data) - 1 and keep_after))
            # 占位键在表内缩小字号，避免撑高表格
            emit_inline(ctx, p, txt, size=6 if '【待填:' in txt else PT_WU)
            cell.vertical_alignment = docx.enum.table.WD_CELL_VERTICAL_ALIGNMENT.CENTER
    _tblpr_set(t, widths, title=title, margins=margins)
    for ci in range(ncol):                        # 三线表：顶、底 1.5 磅，表头下 0.75 磅
        set_cell_border(t.cell(0, ci), top=12, bottom=6)
        set_cell_border(t.cell(len(data) - 1, ci), bottom=12)
    return t


RE_GROUP_HEAD = re.compile(r'^(\S+?)\s*\$k\s*=\s*([0-9])\$$')


def header_groups(head):
    """表头为“名称 $k=2$、名称 $k=3$”成对时返回 [(名称, k1, k2), ...]，否则 None。"""
    m = [RE_GROUP_HEAD.match(c.strip()) for c in head[1:]]
    if len(m) < 4 or len(m) % 2 or not all(m):
        return None
    pairs = list(zip(m[0::2], m[1::2]))
    if any(a.group(1) != b.group(1) for a, b in pairs):
        return None
    return [(a.group(1), a.group(2), b.group(2)) for a, b in pairs]


def two_level_header(ctx, t, groups, label):
    """上层写网络名（跨两列，下加短横线），下层写 k 值。"""
    first = t.rows[0]._tr
    second = copy.deepcopy(first)
    first.addnext(second)

    def put(cell, text):
        p = cell.paragraphs[0]
        for el in list(p._p):
            if el.tag != qn('w:pPr'):
                p._p.remove(el)
        p.paragraph_format.keep_with_next = True
        if text:
            emit_inline(ctx, p, text, size=PT_WU)

    n = len(t.columns)
    for ci in range(n):
        for row, edge in ((1, 'w:top'), (0, 'w:bottom')):     # 复制出的行带着顶线，两层之间不画整行线
            borders = t.cell(row, ci)._tc.get_or_add_tcPr().find(qn('w:tcBorders'))
            if borders is not None and borders.find(qn(edge)) is not None:
                borders.remove(borders.find(qn(edge)))
        set_cell_border(t.cell(1, ci), bottom=6)
        put(t.cell(0, ci), '')
    put(t.cell(1, 0), '')
    for gi, (name, k1, k2) in enumerate(groups):
        put(t.cell(1, 1 + 2 * gi), '$k=%s$' % k1)
        put(t.cell(1, 2 + 2 * gi), '$k=%s$' % k2)
    for gi, (name, k1, k2) in enumerate(groups):
        c = t.cell(0, 1 + 2 * gi).merge(t.cell(0, 2 + 2 * gi))
        for extra in c.paragraphs[1:]:
            extra._p.getparent().remove(extra._p)
        put(c, name + '网络')
        set_cell_border(c, bottom=4)
    first.tc_lst[0].vMerge = 'restart'
    put(t.cell(0, 0), label)
    second.tc_lst[0].vMerge = 'continue'


def add_table(doc, ctx, caption, rows, num_text, note_follows=False):
    data = [split_row(r) for r in rows]
    data = [r for r in data if not all(re.match(r'^:?-{2,}:?$', c or '--') for c in r)]
    if not data:
        return
    ncol = max(len(r) for r in data)
    ctx.ntable += 1
    idx = ctx.ntable
    if caption is not None:
        c = doc.add_paragraph()
        fmt_par(c, align='center', indent_chars=0, line=1.5, half_line_space=False, before_pt=6, after_pt=3,
                keep_next=True, keep_lines=True)
        emit_inline(ctx, c, '%s\u3000%s' % (num_text, caption), size=PT_WU)
    # 列多时缩小单元格左右边距（默认左右各 108）
    margins = 40 if ncol >= 6 else None
    widths = column_widths(data, ncol, ctx, pad=110 if margins else 240)
    if margins is None and sum(_min_width(data, ci, ctx) + 240 for ci in range(ncol)) > TEXT_WIDTH_TWIPS:
        margins = 40
        widths = column_widths(data, ncol, ctx, pad=110)
    TABLE_ROWS[idx] = len(data)
    TABLE_NUMS[idx] = num_text
    TABLE_CAPS[idx] = None if caption is None else '%s %s' % (num_text, caption)
    groups = header_groups(data[0])
    cuts = sorted(TABLE_SPLITS.get(idx, []))      # 跨页处（原表行号，0 起）
    starts = [1] + cuts
    ends = cuts + [len(data)]
    for k, (a, b) in enumerate(zip(starts, ends)):
        if k:
            c = doc.add_paragraph()
            fmt_par(c, align='center', indent_chars=0, line=1.5, half_line_space=False, before_pt=0, after_pt=3,
                    keep_next=True, page_break_before=True)
            emit_inline(ctx, c, '续%s' % num_text, size=PT_WU)
        t = _build_table(doc, ctx, [data[0]] + data[a:b], ncol, widths,
                         'data:%d:%d' % (idx, a), note_follows and b == len(data), margins)
        if groups and len(starts) == 1:
            two_level_header(ctx, t, groups, data[0][0])
    if not note_follows:
        add_gap(doc)


def add_gap(doc):
    """表后留一点空。"""
    sp = doc.add_paragraph()
    fmt_par(sp, indent_chars=0, line=1.0, half_line_space=False, before_pt=0, after_pt=0)
    set_run_font(sp.add_run(''), size=2)
    el = sp._p.pPr.find(qn('w:spacing'))
    el.set(qn('w:line'), '100'); el.set(qn('w:lineRule'), 'exact')


def add_algorithm(doc, ctx, number, title, lines):
    """算法框：上、下粗线，标题下细线；单倍行距。跨页时拆成两框，续框标题加“（续）”。"""
    key = re.sub(r'[^0-9A-Z\-.]', '', number)
    cut = ALG_SPLITS.get(key)
    if not cut or not 0 < cut < len(lines):
        _algorithm_box(doc, ctx, number, title, lines, 'alg:' + key)
        return
    _algorithm_box(doc, ctx, number, title, lines[:cut], 'alg:' + key)
    brk = doc.paragraphs[-1]            # 就用框后的空段分页，再加一段会多出空白页
    brk.paragraph_format.page_break_before = True
    _algorithm_box(doc, ctx, number, title + '（续）', lines[cut:], 'algc')


def _algorithm_box(doc, ctx, number, title, lines, tbl_title):
    """单个算法框。行首的 \\quad 个数作缩进层级。"""
    t = doc.add_table(rows=2, cols=1)
    _row_flags(t.rows[0], True)
    head = t.cell(0, 0).paragraphs[0]
    fmt_par(head, align='left', indent_chars=0, line=1.0, half_line_space=False, before_pt=2, after_pt=2,
            keep_next=True)
    set_run_font(head.add_run(number + ' '), cn='黑体', size=PT_WU, bold=True)
    emit_inline(ctx, head, title, size=PT_WU)
    cell = t.cell(1, 0)
    for k, ln in enumerate(lines):
        level = 0
        m = re.match(r'^\$((?:\\quad)+)\$\s*', ln)
        if m:
            level = m.group(1).count('quad')
            ln = ln[m.end():]
        p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
        fmt_par(p, align='left', indent_chars=0, line=1.0, half_line_space=False, before_pt=1, after_pt=2,
                keep_next=k < len(lines) - 1)      # 整框同页
        if level:
            p.paragraph_format.left_indent = Pt(level * 2 * PT_WU)
        emit_inline(ctx, p, ln, size=PT_WU)
    _tblpr_set(t, [TEXT_WIDTH_TWIPS], title=tbl_title)
    set_cell_border(t.cell(0, 0), top=12, bottom=6)
    set_cell_border(t.cell(1, 0), bottom=12)
    add_gap(doc)


def add_equation(doc, ctx, latex, num_text):
    """无框三栏表：公式按独立公式样式居中，编号右对齐；公式过长时在中栏内换行，编号不折行。"""
    side = 760
    widths = [side, TEXT_WIDTH_TWIPS - 2 * side, side]
    t = doc.add_table(rows=1, cols=3)
    _row_flags(t.rows[0], False)
    for ci in range(3):
        cell = t.cell(0, ci)
        cell.vertical_alignment = docx.enum.table.WD_CELL_VERTICAL_ALIGNMENT.CENTER
        fmt_par(cell.paragraphs[0], align='right' if ci == 2 else 'center', indent_chars=0, line=1.0)
    om = ctx.omml_disp.get(latex)
    p = t.cell(0, 1).paragraphs[0]
    if om is not None:
        para = parse_xml('<m:oMathPara xmlns:m="%s"><m:oMathParaPr><m:jc m:val="center"/></m:oMathParaPr>'
                         '</m:oMathPara>' % M_NS)
        para.append(sized_math(om, PT_XIAOSI))
        p._p.append(para)
    else:
        set_run_font(p.add_run(latex), italic=True)
    set_run_font(t.cell(0, 2).paragraphs[0].add_run(num_text), size=PT_WU)      # 编号五号，同学校范例
    _tblpr_set(t, widths, title='eq', margins=0)


def merge_runins(blocks):
    """独占一段的加粗小标题并到下一段段首，全文只留“段首加粗”一种写法。"""
    out = []
    head = None
    for b in blocks:
        if head is not None:
            if b[0] == 'p' and not is_note(b) and not RE_RUNIN.match(b[1]):
                b = ('p', head[1].strip() + b[1].lstrip())
            else:
                out.append(head)
            head = None
        if b[0] == 'p' and RE_RUNIN.match(b[1]):
            head = b
        else:
            out.append(b)
    return out + ([head] if head is not None else [])


def emit_blocks(doc, ctx, num, blocks, dot_eq=None):
    """输出一章（或附录）的内容。"""
    blocks = merge_runins(blocks)
    h2 = h3 = h4 = 0
    nf = nt = ne = 0
    prev = None
    for i, b in enumerate(blocks):
        kind = b[0]
        nxt = blocks[i + 1] if i + 1 < len(blocks) else None
        if kind == 'h':
            level = b[1]
            text = strip_manual_number(level, b[2])
            if level == 1:
                continue
            if num.isalpha():
                m = re.match(r'^([A-Z](?:\.\d+)+)\s*(.*)$', b[2])
                if m:
                    add_heading(doc, ctx, min(level, 3), m.group(2), m.group(1))
                else:
                    add_heading(doc, ctx, min(level, 3), b[2])
            elif level == 2:
                h2 += 1; h3 = 0; h4 = 0
                add_heading(doc, ctx, 2, text, '%s.%d' % (num, h2))
            elif level == 3:
                h3 += 1; h4 = 0
                add_heading(doc, ctx, 3, text, '%s.%d.%d' % (num, h2, h3))
            else:
                h4 += 1
                add_heading(doc, ctx, 4, text, '（%d）' % h4)
        elif kind == 'p':
            if is_note(b) and prev in ('img', 'tbl', 'note'):
                add_note(doc, ctx, b[1], keep_next=is_note(nxt))
                prev = 'note'
                continue
            # 公式后的“其中 / 式中”顶格接排
            flush_left = prev == 'eq' and re.match(r'^\s*(其中|式中)', b[1])
            add_body_par(doc, ctx, b[1], indent=0 if flush_left else 2,
                         keep_next=bool(nxt) and nxt[0] == 'eq' and b[1].rstrip().endswith('：'))
        elif kind == 'list':
            for k, it in enumerate(b[2]):
                add_body_par(doc, ctx, ('（%d）' % (k + 1) if b[1] else '') + it)
        elif kind == 'code':
            add_code(doc, b[1])
        elif kind == 'img':
            nf += 1
            add_figure(doc, ctx, b[1], b[2], b[3], '图 %s-%d' % (num, nf), note_follows=is_note(nxt), scale=b[4])
        elif kind == 'tbl':
            if b[1] is not None:
                nt += 1
            else:
                log('WARN %s 章有无表题的表格' % num)
            add_table(doc, ctx, b[1], b[3], '表 %s-%d' % (num, nt), note_follows=is_note(nxt))
        elif kind == 'alg':
            if prev == 'tbl':                      # 紧接在表后时与表的底线拉开
                add_gap(doc)
                doc.paragraphs[-1]._p.pPr.find(qn('w:spacing')).set(qn('w:line'), '180')
            add_algorithm(doc, ctx, b[1], b[2], b[3])
        elif kind == 'eq':
            ne += 1
            add_equation(doc, ctx, b[1], '(%s-%d)' % (num, ne))
        prev = kind


def emit_chapter(doc, ctx, num, title, blocks):
    add_heading(doc, ctx, 1, title, '%s.' % num, page_break=True)
    emit_blocks(doc, ctx, num, blocks)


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
    # 各栏统一居中、无首行缩进
    ppr = p.find(qn('w:pPr'))
    if ppr is None:
        ppr = OxmlElement('w:pPr'); p.insert(0, ppr)
    for tag in ('w:ind', 'w:jc'):
        for el in ppr.findall(qn(tag)):
            ppr.remove(el)
    new = [parse_xml('<w:ind %s w:leftChars="0" w:left="0" w:firstLineChars="0" w:firstLine="0"/>' % nsdecls('w')),
           parse_xml('<w:jc %s w:val="center"/>' % nsdecls('w'))]
    mark = ppr.find(qn('w:rPr'))
    for el in new:
        if mark is not None:
            mark.addprevious(el)
        else:
            ppr.append(el)


def fit_declaration(body, front):
    """AI 工具使用声明排在一页内：“承诺与责任”之后去掉签名与填写说明之间的空段，行距略收。"""
    texts = [''.join(t.text or '' for t in k.iter(qn('w:t'))) for k in front]
    a = next((i for i, t in enumerate(texts) if '承诺与责任' in t), None)
    b = next((i for i, t in enumerate(texts) if t.startswith('填写说明')), None)
    if a is None or b is None:
        log('WARN 声明页结构与预期不符，未做收紧')
        return
    for i in range(a, b + 1):
        k = front[i]
        if k.tag != qn('w:p'):
            continue
        if not texts[i] and i > a and k.find('.//' + qn('w:sectPr')) is None and not k.xpath('.//w:drawing|.//w:pict'):
            body.remove(k)
            continue
        sp = k.find(qn('w:pPr') + '/' + qn('w:spacing'))
        if sp is not None and sp.get(qn('w:line')) == '288':
            sp.set(qn('w:line'), '245')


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
    fit_declaration(body, front)                  # 须在删红字之后：版式范例的红字段此时才为空
    front = [k for k in body if k.tag != qn('w:sectPr')]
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
            closed = False                        # 去掉“》”与后文之间的空格
            for r in runs:
                t = run_text(r)
                if '》' in t:
                    closed = True
                    t = re.sub(r'》\s+', '》', t)
                    set_r_text(r, t)
                    if not t.endswith('》'):
                        break
                elif closed and t:
                    set_r_text(r, t.lstrip())
                    if t.strip():
                        break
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
        fill_cell(tcs[1], PLACEHOLDER, proto)
        for p in tcs[1].findall(qn('w:p')):        # 各栏行距、段落标记字号一致：删掉占位再输入时仍为三号
            ppr = p.find(qn('w:pPr'))
            sp = ppr.find(qn('w:spacing'))
            sp.set(qn('w:line'), '600')
            sp.set(qn('w:lineRule'), 'exact')
            mark = ppr.find(qn('w:rPr'))
            for tag in ('w:sz', 'w:szCs'):
                for el in mark.findall(qn(tag)):
                    if tag == 'w:sz':
                        el.set(qn('w:val'), '32')
                    else:
                        mark.remove(el)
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
        # 不贴文档网格：行距仍为 1.5 倍，但按字体行高计算，否则两页多的目录会多出一页零几行
        ppr.append(parse_xml('<w:snapToGrid %s w:val="0"/>' % nsdecls('w')))
        ppr.append(parse_xml('<w:spacing %s w:before="0" w:after="0" w:line="360" w:lineRule="auto"/>' % nsdecls('w')))
        ppr.append(parse_xml('<w:ind %s w:left="%d" w:firstLineChars="0" w:firstLine="0"/>'
                             % (nsdecls('w'), left * 280)))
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
    return q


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
    body = [re.sub(r'(?<=[a-z]\.)(?=[A-Z][a-z])', ' ', x) for x in body]   # 拼接处漏掉的句间空格
    body = [re.sub(r'(?<=[A-Za-z])--(?=[A-Za-z])', '\u2013', x) for x in body]   # 摘要不经 pandoc，连接号在此转换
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


def keep_dates(p):
    """YYYY-MM-DD 中的连字符换成 Word 的不间断连字符，日期不在行末拆开。"""
    for t in list(p._p.iter(qn('w:t'))):
        parts = re.split(r'(?<=\d{4})-(?=\d\d-\d\d)|(?<=\d{4}-\d\d)-(?=\d\d)', t.text or '')
        if len(parts) < 2:
            continue
        t.text = parts[0]
        last = t
        for part in parts[1:]:
            h = OxmlElement('w:noBreakHyphen')
            last.addnext(h)
            nt = OxmlElement('w:t')
            nt.set(qn('xml:space'), 'preserve')
            nt.text = part
            h.addnext(nt)
            last = nt


def url_breaks(head, url):
    """按 Times New Roman 五号估算：网址接在 head 后面是否超出本行。"""
    from PIL import ImageFont
    font = ImageFont.truetype('times.ttf', 210)                  # 放大 20 倍，宽度单位即缇
    line, room = 0.0, TEXT_WIDTH_TWIPS
    space = font.getlength(' ')
    for w in head.split(' '):
        n = sum(210 if ord(c) > 0x2E7F else font.getlength(c) for c in w)
        line = n if line and line + space + n > room else line + (space if line else 0) + n
    return line + space + font.getlength(url) > room


def add_references(doc, ctx):
    add_heading(doc, ctx, 1, '参考文献', page_break=True)
    for i, key in enumerate(ctx.cite_order):
        entry = ctx.refs.get(key, '【待补：文献 %s 的著录信息】' % key)
        p = doc.add_paragraph()
        fmt_par(p, align='justify', indent_chars=0, half_line_space=False, before_pt=3, after_pt=3)
        entry = '[%d]%s' % (i + 1, entry)
        m = re.search(r'\s(?=https?://)', entry)
        if m and url_breaks(entry[:m.start()], entry[m.end():]):   # 网址在本行放不下：只允许在路径的“/”后换行
            url = re.sub(r'(?<=[^/:]/)(?=[^/])', '\u200b', entry[m.end():])
            if url_breaks('', entry[m.end():]):                    # 比整行还长的网址：“https://”后也可换行，避免前一行被拉开
                url = url.replace('://', '://\u200b', 1)
            entry = entry[:m.end()] + url
        emit_inline(ctx, p, entry, cn='楷体', size=PT_WU, tidy=False)
        keep_dates(p)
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
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    text = re.sub(r'!\[.*?\]\(.*?\)(\{.*?\})?', '', text)
    text = re.sub(r'\[@[^\]]+\]|\{#[^}]+\}|@(?:fig|tbl|eq):[\w\-]+', '', text)
    text = re.sub(r'\$[^$]*\$', '式', text)
    cjk = len(re.findall(r'[\u4e00-\u9fff]', text))
    latin = len(re.findall(r'[A-Za-z0-9][A-Za-z0-9\.\-]*', text))
    return cjk, latin


def collect_todos(ctx, files):
    """从源稿（带行号）和被引用的文献条目汇总待补、待核对标记。"""
    out = []
    for path in files:
        if not os.path.exists(path):
            continue
        md = re.sub(r'<!--.*?-->', lambda m: '\n' * m.group(0).count('\n'), read(path), flags=re.S)
        for n, ln in enumerate(md.split('\n'), 1):
            for t in RE_TODO.findall(ln):
                out.append('%s:%d  %s' % (os.path.basename(path), n, t))
    for fn in ('refs.md', 'refs_extra.md'):
        path = src_path(fn)
        if not os.path.exists(path):
            continue
        for n, ln in enumerate(read(path).split('\n'), 1):
            m = re.match(r'^-\s*\[@([^\]]+)\]', ln)
            if m and m.group(1).strip() in ctx.cite_order:
                for t in RE_TODO.findall(ln):
                    out.append('%s:%d  %s' % (fn, n, t))
    for k in ctx.cite_order:
        if k not in ctx.refs:
            out.append('refs.md  【待补：文献 %s 的著录信息】' % k)
    return out


def scrub_metadata(path):
    """作者、最后修改者写成 AUTHOR，清掉单位等字段（Word 保存时会写入本机用户名）。"""
    zin = zipfile.ZipFile(path)
    items = [(i, zin.read(i.filename)) for i in zin.infolist()]
    zin.close()
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for info, data in items:
            if info.filename == 'docProps/core.xml':
                t = data.decode('utf-8')
                for tag, val in (('dc:creator', AUTHOR), ('cp:lastModifiedBy', AUTHOR), ('dc:title', TITLE_CN),
                                 ('dc:subject', ''), ('cp:keywords', ''), ('dc:description', ''), ('cp:category', '')):
                    t = re.sub(r'<%s(\s[^>]*)?(/>|>.*?</%s>)' % (tag, tag),
                               lambda m: '<%s>%s</%s>' % (tag, val, tag), t, flags=re.S)
                data = t.encode('utf-8')
            elif info.filename == 'docProps/app.xml':
                t = data.decode('utf-8')
                t = re.sub(r'<(Company|Manager)>.*?</\1>', r'<\1></\1>', t, flags=re.S)
                data = t.encode('utf-8')
            elif info.filename == 'docProps/custom.xml':      # 范例模板带来的 WPS 用户号、设备号
                t = data.decode('utf-8')
                t = re.sub(r'<property\b[^>]*name="(?:KSO|ICV)[^"]*".*?</property>', '', t, flags=re.S)
                data = t.encode('utf-8')
            elif info.filename == 'word/settings.xml':
                t = data.decode('utf-8')
                t = re.sub(r'<w:docVars>.*?</w:docVars>|<w:docVars\s*/>', '', t, flags=re.S)
                data = t.encode('utf-8')
            elif re.match(r'word/(document|header\d*|footer\d*)\.xml$', info.filename):
                t = data.decode('utf-8')
                t = re.sub(r'<w:tblCaption\b[^>]*/>', '', t)          # 供 Word 步骤识别表格的标记
                t = re.sub(r'\sdescr="[^"]*[:\\][^"]*"', ' descr=""', t)   # 本机路径
                data = t.encode('utf-8')
            z.writestr(info, data)


RE_PEND_H = re.compile(r'【待填:H\.[^】]*】')              # 整句待填
RE_PEND = re.compile(r'【待填[:：][^】]*】')                 # 单个数值待填
RE_TABLE_BLOCK = re.compile(r'^Table:[^\n]*?\{#(tbl:[\w\-]+)\}[^\n]*\n\s*\n((?:\|[^\n]*\n?)+)(?:\s*\n注[:：][^\n]*)?', re.M)


def hide_pending_tables(mds):
    """待填单元格超过数据单元格一半的表整张删去（连表题和表注），引用处改为“（略）”。"""
    hidden = []

    def drop(m):
        rows = [r for r in m.group(2).strip().split('\n')[2:]]
        cells = [c for r in rows for c in r.strip().strip('|').split('|')[1:]]
        if cells and sum(bool(RE_PEND.search(c)) for c in cells) * 2 > len(cells):
            hidden.append(m.group(1))
            return ''
        return m.group(0)

    mds = [RE_TABLE_BLOCK.sub(drop, t) for t in mds]
    for label in hidden:
        mds = [re.sub(r'表?\s*@%s(?![\w\-])' % label, '表（略）', t) for t in mds]
    return mds, hidden


def apply_placeholder_mode(mds, mode):
    """定稿版面预览：整句待填删去，数值待填写成“—”（普通文字，无底色）。"""
    if mode == 'mark':
        return mds
    mds = [t.replace('\r\n', '\n') for t in mds]
    if mode == 'hide-table':
        mds, hidden = hide_pending_tables(mds)
        log('INFO 占位模式 hide-table：隐藏表 %s' % (', '.join(hidden) or '无'))
    mds = [re.sub(r'<!--.*?-->', '', t, flags=re.S) for t in mds]
    return [RE_PEND.sub('—', RE_PEND_H.sub('', t)) for t in mds]


def restore_front_headers(path, pristine):
    """用 Word 处理前的 docx 还原正文节之前各节的页眉页脚。"""
    saved, orig = docx.Document(path), docx.Document(io.BytesIO(pristine))
    names = {s.style_id: s.name for s in orig.styles}
    ids = {s.name.lower(): s.style_id for s in saved.styles}
    for i in range(len(orig.sections) - 1):
        for attr in ('header', 'first_page_header', 'even_page_header', 'footer', 'first_page_footer',
                     'even_page_footer'):
            src = getattr(orig.sections[i], attr)
            if src.is_linked_to_previous:
                continue
            dst = getattr(saved.sections[i], attr)._element
            for child in list(dst):
                dst.remove(child)
            for child in src._element:
                c = copy.deepcopy(child)
                for st in c.iter(qn('w:pStyle'), qn('w:rStyle')):     # Word 另存时会改样式编号，按样式名对应
                    name = names.get(st.get(qn('w:val')), '').lower()
                    if name in ids:
                        st.set(qn('w:val'), ids[name])
                dst.append(c)
    saved.save(path)


def run_word(out, pdf):
    """更新域、导出 PDF；返回跨页数据表 {表序号: 续表起始行}。"""
    ps1 = os.path.join(HERE, 'docx2pdf.ps1')
    splits = {}
    cmd = ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ps1,
           '-In', out, '-Out', pdf, '-UpdateFields']
    with open(out, 'rb') as f:
        pristine = f.read()
    first = subprocess.check_output(cmd + ['-Float'], stderr=subprocess.STDOUT).decode('mbcs', 'replace')
    restore_front_headers(out, pristine)        # Word 移动段落时会把封面、目录、摘要节的页眉改掉
    text = subprocess.check_output(cmd, stderr=subprocess.STDOUT).decode('mbcs', 'replace')
    text += ''.join(m.group(0) + '\n' for m in re.finditer(r'(float|refs-tight)=[^\r\n]*', first))
    for m in re.finditer(r'split=data:(\d+):(\d+) row=(\d+)', text):
        idx, start, row = int(m.group(1)), int(m.group(2)), int(m.group(3))
        cut = start + row - 2          # 该段表第 row 行（含表头，1 起）对应的原表行号
        cut -= 3                       # 给表题 / “续表”行留出位置
        if cut > start:
            splits.setdefault(idx, cut)
    for m in re.finditer(r'split=alg:([^ ]+) para=(\d+)', text):
        key, cut = m.group(1), int(m.group(2)) - 1
        if 0 < cut < ALG_SPLITS.get(key, 10 ** 6):
            splits[key] = cut
    for m in re.finditer(r'(?:wordpid|WARN)[^\r\n]*', first + text):
        log('INFO docx2pdf: %s' % m.group(0))
    for m in re.finditer(r'(float|refs-tight)=([^\r\n]*)', text):
        log('INFO 版面回填 %s: %s' % (m.group(1), m.group(2)))
    m = re.search(r'pages=(\d+)', text)
    log('Word: 共 %s 页' % (m.group(1) if m else '?'))
    return splits


def set_kinsoku(doc):
    """自定义避头字符：默认中文标点之外加入 “[”，使上角标引用不出现在行首。"""
    chars = ('!%),.:;>?]}¢¨°·ˇˉ―‖’”…‰′″›℃∶、。〃々〉》」』】〕〗〞︶︺︾﹀﹄﹘﹚﹜！＂％＇），．：；？］｀｜｝～￠[')
    root = doc.settings.element
    for el in root.findall(qn('w:noLineBreaksBefore')):
        root.remove(el)
    el = OxmlElement('w:noLineBreaksBefore')
    el.set(qn('w:lang'), 'zh-CN')
    el.set(qn('w:val'), chars)
    anchor = root.find(qn('w:noLineBreaksAfter'))
    if anchor is None:
        anchor = root.find(qn('w:characterSpacingControl'))
    if anchor is not None:
        anchor.addnext(el)


RE_NB_SPACE = re.compile(r'(?<=[0-9]) (?=(?:s|ms|m/s|m|cm|mm|rad/s|rad|kg|N|Hz|dB|GB)(?![A-Za-z]))'
                         r'|(?<=图) (?=[0-9])|(?<=表) (?=[0-9])|(?<=式) (?=[0-9（(])|(?<=算法) (?=[0-9])'
                         r'|(?<=第) (?=[0-9])'
                         r'|(?<=\]) (?=(?:rad|m|s|kg)(?![A-Za-z]))'
                         r'|(?<=[0-9…],) (?=[0-9…][0-9,… ]{0,12}\})|(?<=\{[0-9],) (?=[0-9…])')
RE_NB_HYPHEN = re.compile(r'(?:(?<=[图表法]\xa0[0-9])|(?<=[图表法] [0-9])|(?<=[图表法][0-9])|(?<=[（(][0-9]))-(?=[0-9])|(?<=Go2)-(?=W)')
RE_NB_GLUE = re.compile(r'(?:(?<=图)|(?<=表)|(?<=算法))(?=[0-9]+-[0-9])|(?<=第)(?=[0-9])|(?<=式)(?=\([0-9]-)')   # Word 自动加的中西文间距处可换行


RE_NB_SUB = re.compile(r'(?<=[0-9]-[0-9])(?=（[a-c]）)')


def keep_tokens_together(doc):
    """数值与单位、图表号与“图 / 表”之间用不间断空格；图表号里的连字符用不间断连字符。"""
    for p in doc.element.body.iter(qn('w:p')):
        nodes = [t for t in p.iter(qn('w:t'))]
        text = ''.join(t.text or '' for t in nodes)
        glue = [m.start() for m in RE_NB_GLUE.finditer(text)]
        for at in reversed(glue):                  # 在“图 / 表”与编号之间补不间断空格
            pos = 0
            for t in nodes:
                n = len(t.text or '')
                if pos < at <= pos + n:
                    t.text = t.text[:at - pos] + '\u00a0' + t.text[at - pos:]
                    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
                    break
                pos += n
        for t in nodes:                            # 子图号不与图号分行
            if t.text and RE_NB_SUB.search(t.text):
                t.text = RE_NB_SUB.sub('\u2060', t.text)
        tail = ''                                  # 图号与“（a）”分在几个文本节点时
        for k, t in enumerate(nodes):
            rest = ''.join(x.text or '' for x in nodes[k:k + 3])
            if t.text and re.match(r'（[a-c]）', rest) and re.search(r'[图表]\u00a0?[0-9]+[-\u2011]?[0-9]+$', tail):
                t.text = '\u2060' + t.text
            tail = (tail + (t.text or ''))[-8:]
        text = ''.join(t.text or '' for t in nodes)
        if not text:
            continue
        spaces = {m.start() for m in RE_NB_SPACE.finditer(text)}
        chars = list(text)
        for i in spaces:
            chars[i] = '\u00a0'
        text = ''.join(chars)
        hyph = {m.start() for m in RE_NB_HYPHEN.finditer(text)}
        if not spaces and not hyph:
            continue
        pos = 0
        for t in nodes:
            n = len(t.text or '')
            seg = text[pos:pos + n]
            cuts = sorted(i - pos for i in hyph if pos <= i < pos + n)
            pos += n
            if not cuts:
                if t.text != seg:
                    t.text = seg
                    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
                continue
            parts, last = [], 0
            for c in cuts:
                parts.append(seg[last:c]); last = c + 1
            parts.append(seg[last:])
            t.text = parts[0]
            t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            anchor = t
            for part in parts[1:]:
                h = OxmlElement('w:noBreakHyphen')
                anchor.addnext(h)
                nt = OxmlElement('w:t')
                nt.text = part
                nt.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
                h.addnext(nt)
                anchor = nt


def use_local_fangsong(doc):
    """范例声明页指定“仿宋_GB2312”，本机没有时 Word 会换成雅黑；改用本机的“仿宋”。"""
    roots = [doc.element.body, doc.styles.element]
    for root in roots:
        for f in root.iter(qn('w:rFonts')):
            for k, v in list(f.attrib.items()):
                if v == '仿宋_GB2312':
                    f.set(k, '仿宋')


def keep_picture_resolution(doc):
    """不让 Word 压缩插图（导出 PDF 时默认降到 200 dpi）。"""
    root = doc.settings.element
    if root.find(qn('w:doNotAutoCompressPictures')) is None:
        root.append(OxmlElement('w:doNotAutoCompressPictures'))


def build(args, chapters_in):
    """组装一次 docx。返回 (ctx, chapters, stats, 摘要, 致谢)。"""
    chapters, stats, abs_md, ack_md, app_md = chapters_in
    ctx = Ctx()
    del FIG_USED[:]
    load_refs(ctx)
    scan_inline(ctx, abs_md)
    del ctx.cite_order[:]            # 摘要不引文献；引用顺序从正文起算
    first_pass(ctx, chapters)
    apps = [(chr(ord('A') + i), parse_blocks(m)) for i, m in enumerate(x for x in app_md if x.strip())]
    for letter, blocks in apps:
        first_pass(ctx, [(letter, '附录', blocks)])
    scan_inline(ctx, ack_md)
    convert_math(ctx)

    doc = docx.Document(args.template)
    sect1, sect2 = prepare_front(doc)
    style_toc(doc)
    # 分节符直接挂在目录域末段上：另起空段会在目录恰好排满时多出一张空白页
    add_toc(doc, ctx)._p.get_or_add_pPr().append(sect1)
    add_abstracts(doc, ctx, abs_md)
    end_section(doc, sect2)
    for num, title, blocks in chapters:
        emit_chapter(doc, ctx, num, title, blocks)
    add_references(doc, ctx)
    add_heading(doc, ctx, 1, '致谢', page_break=True)
    for b in parse_blocks(ack_md):
        if b[0] == 'p':
            add_body_par(doc, ctx, b[1])
    for letter, blocks in apps:
        title = '附录 ' + letter
        for b in blocks:
            if b[0] == 'h' and b[1] == 1:
                title = b[2]; break
        m = re.match(r'^(附录\s*[A-Z])\s*(.*)$', title)
        add_heading(doc, ctx, 1, m.group(2) if m else title, m.group(1) if m else '', page_break=True)
        emit_blocks(doc, ctx, letter, blocks)
    fix_body_footer(doc)
    set_kinsoku(doc)
    keep_tokens_together(doc)
    use_local_fangsong(doc)
    keep_picture_resolution(doc)
    doc.core_properties.author = AUTHOR
    doc.core_properties.last_modified_by = AUTHOR
    doc.core_properties.title = TITLE_CN
    doc.save(args.out_path)
    return ctx


def main():
    global SRC
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=ROOT, help='源稿目录（默认 thesis_draft/）')
    ap.add_argument('--template', default=os.environ.get('THESIS_TEMPLATE'),
                    help='学校格式范例 docx；也可用环境变量 THESIS_TEMPLATE')
    ap.add_argument('--out', default='thesis_draft.docx', help='文件名（写到 build/out/）或完整路径')
    ap.add_argument('--fig-dir', action='append', default=[], help='额外的找图目录，可重复')
    ap.add_argument('--no-word', action='store_true', help='不调用 Word 更新目录和导出 PDF')
    ap.add_argument('--placeholder', choices=('mark', 'dash', 'hide-table'), default='mark',
                    help='待填项：mark 黄底标记（默认）；dash 数值写“—”、整句待填删去；hide-table 另隐藏多数未填的表')
    ap.add_argument('--pdf', help='PDF 输出路径（默认与 docx 同名同目录）')
    args = ap.parse_args()
    if not args.template:
        sys.exit('错误：没有给出范例模板。用 --template <范例.docx> 或设置环境变量 THESIS_TEMPLATE。')
    args.template = os.path.abspath(args.template)
    if not os.path.isfile(args.template):
        sys.exit('错误：找不到范例模板: %s' % args.template)
    SRC = os.path.abspath(args.src)
    if not os.path.isdir(SRC):
        sys.exit('错误：源稿目录不存在: %s' % SRC)
    FIG_DIRS[:] = [os.path.join(SRC, 'figs'), os.path.join(ROOT, 'figs')] + [os.path.abspath(d) for d in args.fig_dir]
    args.out_path = os.path.abspath(args.out if os.path.dirname(args.out) else os.path.join(OUT_DIR, args.out))
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)

    # 读各章
    chapters = []
    stats = []
    names = [fn for fn, _, _ in CHAPTERS if os.path.exists(os.path.join(SRC, fn))]
    pending = dict(zip(names, apply_placeholder_mode([read(os.path.join(SRC, fn)) for fn in names], args.placeholder)))
    for idx, (fn, default_title, outline) in enumerate(CHAPTERS):
        num = str(idx + 1)
        path = os.path.join(SRC, fn)
        if os.path.exists(path):
            md = pending[fn]
            blocks = parse_blocks(md)
            title = default_title
            for b in blocks:
                if b[0] == 'h' and b[1] == 1:
                    title = strip_manual_number(1, b[2]); break
            stats.append((fn, count_words(md)))
        else:
            log('WARN 缺少 %s，用占位大纲代替' % fn)
            title = default_title
            blocks = []
            for h in outline:
                blocks.append(('h', 2, h))
                blocks.append(('p', '【待补：本节尚无源稿】'))
            stats.append((fn + '（占位）', (0, 0)))
        chapters.append((num, title, blocks))

    def opt(name):
        path = src_path(name) if not name.startswith('ch') else os.path.join(SRC, name)
        return read(path) if os.path.exists(path) else ''

    abs_md, ack_md = opt('ch0_abstract.md'), opt('ack.md')
    abs_md = re.sub(r'<!--.*?-->', '', abs_md, flags=re.S)   # 填数标记不进正文
    abs_md = apply_placeholder_mode([abs_md], args.placeholder)[0]
    # 附录：appendix.md，或 appendix_a.md、appendix_b.md ……（各自一个附录，编号 A、B）
    app_files = [os.path.join(SRC, n) for n in sorted(os.listdir(SRC)) if re.match(r'^appendix(_[a-z])?\.md$', n)]
    app_md = [read(p) for p in app_files]
    inputs = (chapters, stats, abs_md, ack_md, app_md)

    TABLE_SPLITS.clear()
    ALG_SPLITS.clear()
    ctx = build(args, inputs)
    word_failed = False
    if args.no_word:
        log('WARN 使用了 --no-word：目录和页码域未更新，本 docx 不能作为交付件')
    else:
        pdf = os.path.abspath(args.pdf) if args.pdf else os.path.splitext(args.out_path)[0] + '.pdf'
        try:
            for attempt in range(6):
                splits = run_word(args.out_path, pdf)
                alg = {k: v for k, v in splits.items() if isinstance(k, str)}
                new = [(k, v) for k, v in splits.items() if k not in alg and v not in TABLE_SPLITS.get(k, [])]
                if not new and not alg:
                    break
                if new:                    # 数据表断开会改变分页，算法框的断点作废、下一轮重新测
                    alg = {}
                    ALG_SPLITS.clear()
                for k, v in alg.items():
                    ALG_SPLITS[k] = v
                    log('INFO 算法 %s 跨页，在第 %d 行前断开，续框标题加“（续）”' % (k, v + 1))
                for k, v in new:
                    TABLE_SPLITS.setdefault(k, []).append(v)
                    log('INFO 第 %d 个数据表一页放不下，在原表第 %d 行处断开并加“续表”' % (k, v))
                ctx = build(args, inputs)
            # 续表断点回推：断点是按断开前的版面测的，可能偏早、在前页留下空行。
            # 从“续表留 2 行”起向前试排，取第一个不使任何框表跨页、续表所在页不后移的断点。
            for k in sorted(TABLE_SPLITS):
                if len(TABLE_SPLITS[k]) != 1:
                    continue
                # 先试取消断表：整表能放回表题所在页就不加续表
                cap = TABLE_CAPS.get(k)
                before = cap and text_page(pdf, cap)
                if before is not None:
                    saved_cut = TABLE_SPLITS[k]
                    TABLE_SPLITS[k] = []
                    ctx = build(args, inputs)
                    if not run_word(args.out_path, pdf) and text_page(pdf, cap) == before:
                        log('INFO 第 %d 个数据表放得下，取消续表' % k)
                        continue
                    TABLE_SPLITS[k] = saved_cut
                    ctx = build(args, inputs)
                    run_word(args.out_path, pdf)
                orig, page0 = TABLE_SPLITS[k][0], cont_page(pdf, TABLE_NUMS[k])
                dirty = False
                for cut in range(TABLE_ROWS[k] - 2, orig, -1):
                    TABLE_SPLITS[k][0] = cut
                    ctx = build(args, inputs)
                    dirty = bool(run_word(args.out_path, pdf)) or cont_page(pdf, TABLE_NUMS[k]) != page0
                    if not dirty:
                        log('INFO 第 %d 个数据表续表断点后移到原表第 %d 行' % (k, cut))
                        break
                if dirty:                  # 没有可用的后移位置：退回原断点重排
                    TABLE_SPLITS[k][0] = orig
                    ctx = build(args, inputs)
                    run_word(args.out_path, pdf)
            with zipfile.ZipFile(args.out_path) as z:
                if '目录将在 Word 更新域后生成' in z.read('word/document.xml').decode('utf-8'):
                    raise RuntimeError('目录域未更新')
            restore_picture_resolution(pdf)
            log('已导出 %s' % os.path.basename(pdf))
        except Exception as ex:
            word_failed = True
            log('WARN 调用 Word 失败（目录需在 Word 中手工按 Ctrl+A、F9 更新）: %r' % ex)
            if hasattr(ex, 'output'):
                log(ex.output.decode('mbcs', 'replace'))
    scrub_metadata(args.out_path)
    log('已生成 %s' % os.path.basename(args.out_path))

    TODOS[:] = collect_todos(ctx, [os.path.join(SRC, 'ch0_abstract.md')]
                             + [os.path.join(SRC, c[0]) for c in CHAPTERS]
                             + app_files + [src_path('ack.md')])
    TODOS.append('封面与声明页  %s栏由作者本人填写、手签' % PLACEHOLDER)
    stem = os.path.splitext(os.path.basename(args.out_path))[0]
    todo_path = os.path.join(HERE, 'todo_list.txt') if SRC == ROOT else os.path.join(OUT_DIR, 'todo_list_%s.txt' % stem)
    with io.open(todo_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(TODOS) + '\n')
    log('待补清单 %d 条: %s' % (len(TODOS), todo_path))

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
    report = os.path.join(OUT_DIR, 'build_report_%s.md' % stem)
    with io.open(report, 'w', encoding='utf-8') as f:
        f.write('\n'.join(rep) + '\n')
    log('构建报告: %s' % report)
    if word_failed:
        sys.exit('错误：Word 步骤失败，docx 的域未更新、PDF 可能缺失')


if __name__ == '__main__':
    main()
