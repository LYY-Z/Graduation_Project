# -*- coding: utf-8 -*-
"""按 v4_staging/FILL_MAP.csv 把读数结果填进源稿副本。不改 v4_staging。

    python build/fill_results.py [--readout <读数目录>] [--sim sim2sim_report.json]
           [--choices v4_staging/FILL_CHOICES.json] [--out v4_filled] [--dryrun]

输出：<out>/*.md（章节副本）、<out>/figs/（fig_data.json 与重画的 fig5-1、5-2、5-3）、<out>/FILL_REPORT.md。
缺数据的键原样保留。
读数目录默认取 05_experiments/final_results/LATEST.txt 所指目录。
人工句的标记内可以再套数值键的标记：先填内层数值，再处理外层选择；外层未选定或缺数时保留其现有文字和内层已填的数。
下列情况视为错误（写入报告“错误”一节并以非零码退出）：上述情形之外的标记嵌套、标记不配对、未登记的键、填完后残留的花括号、
图与表同一量不一致。键类型“固定文字”直接用 altA（为空时用 source）作为填入内容。人工句只在 choices 里给了 "A"/"B"/"C"/"D" 时才替换，脚本不替主线程判断方向。
合稿：python build/build_thesis.py --src <out> --template <范例> --out <名称>.docx
"""
import argparse
import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STG = os.path.join(ROOT, 'v4_staging')
PEND = '待数据'
REPO = os.path.dirname(os.path.dirname(ROOT))
FINAL = os.path.join(REPO, '05_experiments', 'final_results')
P34 = os.path.join(REPO, '05_experiments', 'capability_map', 'p34_results_2026-12-18')
TYPES = ('数值', '数值(旧数替换)', '数值(句内)', '数值(表格)', '自动句', '注记', '人工句', '固定文字')
RE_MARK = re.compile(r'<!--F:([^>]+?)-->|<!--/F-->')
RE_MATH = re.compile(r'\$\$.*?\$\$|\$[^$\n]+?\$', re.S)
CHAPTER_FILES = ['ch0_abstract.md'] + ['ch%d.md' % i for i in range(1, 7)] + ['appendix_a.md', 'appendix_b.md', 'refs.md']
RE_PH = re.compile(r'【待填:([^】]+)】')
RE_REF = re.compile(r'\{\{([^}]+)\}\}')
RE_DIRECT = re.compile(r'\{\{([A-Za-z]+[.\w]*)\}\}')
CN = {1: '一', 2: '两', 3: '三', 4: '四', 5: '五'}
EN = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five'}
CAT = {'更高': '高于', '读不出差别': '差异未超过阈值', '较低': '低于', '未定': '未定'}
NETS = {'plain': '普通网络', 'sym': '普通加对称', 'leg': '四腿共用'}


class Missing(Exception):
    pass


class Data(object):
    def __init__(self, readout, sim):
        self.dir = readout
        self.sim = None
        if sim:
            with io.open(sim, encoding='utf-8') as f:
                self.sim = json.load(f)
        self.cache = {}

    def table(self, name):
        if name not in self.cache:
            p = os.path.join(self.dir, name + '.csv')
            if not os.path.exists(p):
                raise Missing('没有表 ' + name)
            with io.open(p, encoding='utf-8-sig', newline='') as f:
                self.cache[name] = list(csv.DictReader(f))
            for r in self.cache[name]:          # 无效运行表没有“种子”列，从运行名补出
                m = re.search(r'_s(\d+)$', r.get('运行') or '')
                if m and '种子' not in r:
                    r['种子'] = m.group(1)
        return self.cache[name]

    def select(self, name, filt):
        cond = dict(c.split('=', 1) for c in filt.split('&')) if filt else {}
        rows = self.table(name)
        if rows:
            bad = [k for k in cond if k not in rows[0]]
            if bad:
                raise KeyError('表 %s 没有列 %s' % (name, bad))
        loose = {k: v for k, v in cond.items() if k not in ('指标', '状态')}
        if any(PEND in str(c) for r in rows if all(r[k] == v for k, v in loose.items()) for c in r.values()):
            raise Missing('%s 中有待数据' % name)
        sel = [r for r in rows if all(r[k] == v for k, v in cond.items())]
        if not sel:
            raise Missing('%s 中没有匹配行 %s' % (name, filt))
        return sel

    def seeds(self, name, filt, col):
        sel = [r for r in self.select(name, filt) if str(r.get('种子', '')).isdigit()]
        if not sel:
            raise Missing('%s 中没有逐种子行' % name)
        try:
            return [float(r[col]) for r in sel]
        except ValueError:
            raise Missing('%s 列 %s 为空' % (name, col))

    def checkpoints(self, filt):
        """{seed: [评测检查点]}，取自模型键名。"""
        out = {}
        for r in self.select('T00_manifest', filt):
            if r['状态'] == 'invalid':
                continue
            if r['状态'] != 'ok':
                raise Missing('运行状态 %s' % r['状态'])
            key, seed = r['键'], r['种子']
            tail = key.split('S' + seed)[-1] if ('S' + seed) in key else re.search(r'(\d+)$', key).group(1)
            out.setdefault(seed, []).append(int(tail))
        if not out:
            raise Missing('清单中没有可用运行')
        return {s: sorted(v) for s, v in out.items()}


def f3(x, sign=False):
    """全表统一的舍入：四舍五入到三位小数（先取 6 位消去浮点误差，0.5425 -> 0.543）。"""
    d = Decimal(repr(round(float(x), 6))).quantize(Decimal('0.001'), rounding=ROUND_HALF_UP)
    return ('%+.3f' if sign else '%.3f') % d


def pm(vals):
    return '%s±%s' % (f3(np.mean(vals)), f3(np.std(vals, ddof=1))) if len(vals) > 1 else f3(vals[0])


def resolve(data, source, fmt):
    parts = source.split('|')
    fn = parts[0]
    if fn in ('sim', 'simpm'):       # simpm：均值±标准差，取 report.json 的逐种子值
        _, _, net, k, who = parts
        if not data.sim:
            raise Missing('未给换仿真器结果 json')
        for row in data.sim['table']:
            if row['net'] == net and int(row['k']) == int(k) and who in row:
                return pm(list(row[who + '_seeds'].values())) if fn == 'simpm' else f3(row[who])
        raise Missing('换仿真器结果中没有 %s k=%s %s' % (net, k, who))
    if fn == 'ref_at_time':          # 判无效时所用的参照均值，记录在表的说明文字里
        table, seed = parts[1], parts[2].split('=', 1)[1]
        path = os.path.join(data.dir, table + '.md')
        if not os.path.exists(path):
            raise Missing('没有 ' + table + '.md')
        with io.open(path, encoding='utf-8-sig') as f:
            m = re.search(r'_s%s key=\S+ none_class=[\d.]+ \(n=\d+\) ref_plain_mean=([\d.]+)' % seed, f.read())
        if not m:
            raise Missing('没有种子 %s 的参照记录' % seed)
        return f3(m.group(1))
    table, filt, col = parts[1], parts[2], parts[3]
    if fn in ('iters', 'maxiter'):
        ck = data.checkpoints(filt)
        if fn == 'maxiter':
            m = max(max(v) for v in ck.values())
            return str(m + 1 if m % 500 == 499 else m)
        lists = {', '.join(map(str, v)) for v in ck.values()}
        if len(lists) == 1:
            return lists.pop()
        return '；'.join('种子 %s：%s' % (s, ', '.join(map(str, ck[s]))) for s in sorted(ck))
    if fn in ('cell', 'neg'):
        rows = data.table(table)
        if rows and col not in rows[0] and re.match(r'k\d$', col) and '该臂值' in rows[0]:   # 长表：一行一个 k
            filt, col = '%s&k=%s' % (filt, col), '该臂值'
        sel = data.select(table, filt)
        if len(sel) != 1:
            raise Missing('%s 匹配到 %d 行' % (table, len(sel)))
        v = sel[0][col]
        if v == '':
            raise Missing('%s 单元格为空' % table)
        if fmt == 'str':
            return v
        if fmt == 'cat':
            return CAT[v] if v in CAT else v
        x = float(v) * (-1 if fn == 'neg' else 1)
        return f3(x, fmt == 'sf3')
    vals = data.seeds(table, filt, col)
    if fn == 'nseed':
        return {'cn': CN, 'en': EN}[fmt][len(vals)] if fmt in ('cn', 'en') else str(len(vals))
    if fn == 'mean':
        return f3(np.mean(vals))
    if fn == 'meanpm':
        return pm(vals)
    if fn == 'range':
        return '%s–%s' % (f3(min(vals)), f3(max(vals)))
    if fn in ('max', 'min'):
        return f3({'max': max, 'min': min}[fn](vals))
    raise KeyError('未知取数函数 ' + fn)


def fig_python():
    """画图需要 matplotlib >= 3.6：环境变量 FIG_PYTHON，其次当前解释器，其次 py -3.12 / -3.11 / -3、各 conda 环境。"""
    cands = [[os.environ['FIG_PYTHON']]] if os.environ.get('FIG_PYTHON') else []
    cands += [[sys.executable], ['py', '-3.12'], ['py', '-3.11'], ['py', '-3']]
    try:   # conda 环境里可能有版本合适的
        r = subprocess.run('conda env list', shell=True, capture_output=True)
        for line in r.stdout.decode('utf-8', 'replace').split('\n'):
            if line.strip() and not line.startswith('#'):
                p = os.path.join(line.split()[-1], 'python.exe')
                if os.path.exists(p):
                    cands.append([p])
    except OSError:
        pass
    test = 'import sys, matplotlib; sys.exit(tuple(map(int, matplotlib.__version__.split(".")[:2])) < (3, 6))'
    for c in cands:
        try:
            if subprocess.run(c + ['-c', test], capture_output=True).returncode == 0:
                return c
        except OSError:
            pass
    return [sys.executable]


def probe_data():
    """图 5-5、5-6 的数据直接从试探实验的读数原件解析（这组实验不在最终读数目录内）。"""
    text = ''
    for n in (1, 2):
        path = os.path.join(P34, 'p34_read_batch%d.txt' % n)
        if not os.path.exists(path):
            raise Missing('没有 ' + path)
        with io.open(path, encoding='utf-8', errors='replace') as f:
            text += f.read() + '\n'

    def one(pat):
        m = re.search(pat, text)
        if not m:
            raise Missing('试探读数中找不到 ' + pat)
        return m.groups()

    def raw(run):
        a, b = one(r'raw %s \S+ \(trained on [AB]\): seen [AB] all ([\d.]+).*?unseen [AB] all ([\d.]+)' % run)
        return [float(a), float(b)]

    def dev(run):
        return [float(x) for x in one(r'validity %s \S+: .*?none ([+-][\d.]+) k1 ([+-][\d.]+) k2 ([+-][\d.]+) '
                                      r'\(k3 ([+-][\d.]+), k4 ([+-][\d.]+)' % run)]

    dx = one(r'ali cross-over d_X: all 256 ([+-][\d.]+)')[0]
    dx_sym = one(r'mirror cross-over d_X_msym: all 256 ([+-][\d.]+) \(bound ([\d.]+)\)')
    bound = one(r'bounds: LSC all ([\d.]+)')[0]
    mech = {k: one(r'\[%s\]\s+mechanism \(a\) unseen success U_ali ([\d.]+) - U_fix ([\d.]+) = ([+-][\d.]+)'
                   r'.*?d_X - d_X_fix = ([+-][\d.]+)' % k) for k in ('all', 'prim')}
    five = {'_source': 'p34_read_batch1.txt、p34_read_batch2.txt',
            'leg': {'diff': dx, 'bound': bound, 'B': raw('aliA'), 'A': raw('aliB')},
            'sym': {'diff': dx_sym[0], 'bound': dx_sym[1], 'B': raw('msymA'), 'A': raw('msymB')},
            'fix': {'diff': '%+.3f' % (float(dx) - float(mech['all'][3])), 'bound': bound,
                    'B': raw('fixA'), 'A': raw('fixB')}}
    six = {'_source': 'p34_read_batch1.txt、p34_read_batch2.txt',
           'unseen_aligned': [float(mech['all'][0]), float(mech['prim'][0])],
           'unseen_fixed': [float(mech['all'][1]), float(mech['prim'][1])],
           'unseen_diff': [mech['all'][2], mech['prim'][2]], 'bound': float(bound),
           'dev_diff': {'aligned_B': dev('aliA'), 'aligned_A': dev('aliB'),
                        'fixed_B': dev('fixA'), 'fixed_A': dev('fixB')}}
    return five, six


def figures(data, outdir):
    """从读数目录更新 fig_data.json 并重画结果图 5-1、5-2、5-3、5-5、5-6。返回已更新的图名与说明。"""
    figdir = os.path.join(outdir, 'figs')
    os.makedirs(figdir, exist_ok=True)
    with io.open(os.path.join(ROOT, 'figs', 'fig_data.json'), encoding='utf-8') as f:
        d = json.load(f)
    for k in [k for k in d if k.startswith('fig5_')]:
        del d[k]                      # 结果数据一律现取，不沿用文件里的旧值
    done, notes = [], []
    cols = ('none', 'k1', 'k2', 'k3', 'k4')

    def per_seed(net, rp, table):
        """逐种子逐行取数：某一行待数据只丢这一行，不丢整组。"""
        out = []
        for r in data.table(table):
            if r['网络'] != NETS[net] or r['读点'] != rp or r['指标'] != 'D0.5' or not r['种子'].isdigit():
                continue
            try:
                out.append((int(r['种子']), {c: float(r[c]) for c in cols}))
            except ValueError:
                notes.append('图数据缺一行：%s %s 次 种子 %s（%s）' % (NETS[net], rp, r['种子'], r['状态']))
        return sorted(out, key=lambda x: x[0])

    try:
        rows = {n: per_seed(n, '10000', 'T01_main10000_values') for n in NETS}
        if not all(rows.values()):
            raise Missing('第 10000 次读数缺某种网络')
        d['fig5_1_capability'] = {'_source': 'T01_main10000_values.csv'}
        d['fig5_2_bars'] = {'_source': 'T01_main10000_values.csv'}
        for n in NETS:
            d['fig5_1_capability'][n] = [[r[c] for c in cols] for _, r in rows[n]]
        for k in ('k2', 'k3'):
            seeds = {n: [r[k] for _, r in rows[n]] for n in NETS}
            mean = {n: float(np.mean(v)) for n, v in seeds.items()}
            d['fig5_2_bars'][k] = {'seeds': seeds, 'mean': {n: '%.3f' % v for n, v in mean.items()},
                                   'diff': '%+.3f' % (mean['leg'] - mean['sym'])}
        done += ['fig5_1', 'fig5_2']
    except Missing as ex:
        notes.append('图 5-1、5-2 未更新：%s' % ex)
    try:
        iters = [5000, 10000, 14500, 19000, 23499]
        new = {'_source': 'T03_long_values.csv', 'iters': iters, 'k2': {}, 'k3': {}}
        for n in NETS:
            for i, rp in enumerate(('5000', '10000', '14500', '19000', '23499')):
                for seed, r in per_seed(n, rp, 'T03_long_values'):
                    for k in ('k2', 'k3'):
                        new[k].setdefault('%s_s%d' % (n, seed), [None] * len(iters))[i] = r[k]
        if not new['k2']:
            raise Missing('长训练表为空')
        d['fig5_3_longrun'] = new
        done.append('fig5_3')
    except Missing as ex:
        notes.append('图 5-3 未更新：%s' % ex)
    try:          # 备用图：存活率与行驶成功率分解
        new = {'_source': 'T05_b1_values.csv'}
        for k in ('k2', 'k3'):
            new[k] = {n: {m: data.seeds('T05_b1_values', '网络=%s&读点=10000&指标=%s' % (NETS[n], col), k)
                          for m, col in (('S', 'S'), ('D', 'D0.5'))} for n in NETS}
        d['fig5_7_survival'] = new
        done.append('fig5_7')
    except Missing as ex:
        notes.append('备用图 5-7 未更新：%s' % ex)
    try:          # 备用图：失效标志延迟（种子均值）
        conds = ('无变化(d=0，即主评测)', '标志晚 2 步(0.04 s)', '晚 5 步(0.1 s)', '晚 10 步(0.2 s)')
        new = {'_source': 'T12_b4_values.csv', 'delay_s': [0, 0.04, 0.1, 0.2]}
        for k in ('k2', 'k3'):
            new[k] = {n: [float(np.mean(data.seeds('T12_b4_values', '条件=%s&网络=%s' % (c, NETS[n]), k)))
                          for c in conds] for n in NETS}
        d['fig5_8_delay'] = new
        done.append('fig5_8')
    except Missing as ex:
        notes.append('备用图 5-8 未更新：%s' % ex)
    try:
        d['fig5_5_probe'], d['fig5_6_align'] = probe_data()
        done += ['fig5_5', 'fig5_6']
    except Missing as ex:
        notes.append('图 5-5、5-6 未更新：%s' % ex)
    path = os.path.join(figdir, 'fig_data.json')
    with io.open(path, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    if done:
        env = dict(os.environ, FIG_DATA=os.path.abspath(path), FIG_OUT=os.path.abspath(figdir), PYTHONIOENCODING='utf-8')
        r = subprocess.run(fig_python() + [os.path.join(ROOT, 'figs', 'make_ch345_figs.py')] +
                           [x.replace('_', '-') for x in done], env=env, capture_output=True)
        out = (r.stdout + r.stderr).decode('utf-8', 'replace')
        if r.returncode:
            notes.append('重画失败：' + out[-800:])
            done = []
        else:
            notes += [l for l in out.split('\n') if 'WARN' in l]
    return done, sorted(set(notes)), d


def minus(text):
    """数值前的连字符换成减号（公式内由排版处理，保持原样）。"""
    keep = []

    def stash(m):
        keep.append(m.group(0))
        return '\x00%d\x00' % (len(keep) - 1)

    t = RE_MATH.sub(stash, text)
    t = re.sub(r'(?<![A-Za-z0-9_.\-])-(?=\d+\.\d)', '\u2212', t)
    return re.sub('\x00(\\d+)\x00', lambda m: keep[int(m.group(1))], t)


def where(text, pos):
    return text.count('\n', 0, pos) + 1


def parse_marks(text):
    """按栈解析填数标记（结束标记不带键名）。返回 (顶层节点, 问题列表)。

    节点为 dict：key、start（开始标记起点）、body（内容起点）、close（结束标记起点）、end、children。
    问题为 (类别, 位置, 键, 外层键)，类别是 nest / stray / unclosed。没有结束标记的节点丢弃，其子节点并入上一层。
    """
    roots, stack, issues = [], [], []
    for m in RE_MARK.finditer(text):
        if m.group(1):
            if stack:
                issues.append(('nest', m.start(), m.group(1), stack[-1]['key']))
            stack.append({'key': m.group(1), 'start': m.start(), 'body': m.end(), 'children': []})
        elif stack:
            node = stack.pop()
            node['close'], node['end'] = m.start(), m.end()
            (stack[-1]['children'] if stack else roots).append(node)
        else:
            issues.append(('stray', m.start(), None, None))
    while stack:
        node = stack.pop()
        issues.append(('unclosed', node['start'], node['key'], None))
        (stack[-1]['children'] if stack else roots).extend(node['children'])
    roots.sort(key=lambda n: n['start'])
    return roots, issues


def apply_marks(text, repl, adapt=lambda pos, fill: fill):
    """按 repl 替换标记段。不在 repl 里的段连标记原样保留，但它内层在 repl 里的键仍然替换。"""
    def build(a, b, nodes):
        out, pos = [], a
        for n in nodes:
            out.append(text[pos:n['start']])
            if n['key'] in repl:
                out.append(adapt(n['start'], repl[n['key']]))
            else:
                out.append(text[n['start']:n['body']] + build(n['body'], n['close'], n['children'])
                           + text[n['close']:n['end']])
            pos = n['end']
        out.append(text[pos:b])
        return ''.join(out)

    return build(0, len(text), parse_marks(text)[0])


def may_nest(reg, outer, inner):
    """只允许数值键套在人工句里。键未登记时另有报错，这里不重复报。"""
    if outer not in reg or inner not in reg:
        return True
    return reg[outer]['type'] == '人工句' and reg[inner]['type'].startswith('数值')


def check_source(name, text, reg):
    """不允许的嵌套、标记不配对、未登记的键。"""
    errors = []
    for kind, pos, k, outer in parse_marks(text)[1]:
        line = where(text, pos)
        if kind == 'nest':
            if not may_nest(reg, outer, k):
                errors.append('%s:%d 不允许的填数标记嵌套（%s 内又开始 %s；只允许人工句内套数值键）' % (name, line, outer, k))
        elif kind == 'stray':
            errors.append('%s:%d 多出的结束标记' % (name, line))
        else:
            errors.append('%s:%d 标记 %s 没有结束' % (name, line, k))
    for m in list(RE_MARK.finditer(text)) + list(RE_PH.finditer(text)):
        k = m.group(1)
        if k and k not in reg:
            errors.append('%s:%d 未登记的键 %s' % (name, where(text, m.start()), k))
    body = re.sub(r'<!--.*?-->', lambda m: '\n' * m.group(0).count('\n'), text, flags=re.S)
    for m in RE_DIRECT.finditer(body):          # 正文里直接写的 {{键}}
        if m.group(1) not in reg:
            errors.append('%s:%d 未登记的键 %s' % (name, where(body, m.start()), m.group(1)))
    return errors


def check_output(name, text):
    """填完后残留的花括号占位。公式内的成组花括号不算。"""
    body = re.sub(r'<!--.*?-->', lambda m: '\n' * m.group(0).count('\n'), text, flags=re.S)
    plain = RE_MATH.sub(lambda m: '\n' * m.group(0).count('\n'), body)
    lines = set()
    for src, pat in ((plain, r'\{\{|\}\}'), (body, r'\{\{[A-Za-z]+[.\w]*\}\}')):
        for m in re.finditer(pat, src):
            lines.add(where(src, m.start()))
    out = body.split('\n')
    return ['%s:%d 残留花括号：%s' % (name, n, out[n - 1].strip()[:80]) for n in sorted(lines)]


def num(v):
    return float(v.split('±')[0].replace('\u2212', '-'))


def consistency(reg, values, figd):
    """同一量在图、表、正文中的取值是否一致。返回 (核对项数, 不一致列表)。"""
    n, bad, groups = 0, [], {}
    for k, v in values.items():
        fn = reg[k]['source'].split('|')[0]
        if fn in ('cell', 'neg', 'mean', 'meanpm'):
            src = reg[k]['source']
            fn2 = 'mean' if fn == 'meanpm' else fn
            groups.setdefault((fn2,) + tuple(src.split('|')[1:]), []).append(k)
    for g, keys in groups.items():
        if len(keys) < 2:
            continue
        n += 1
        try:
            if len({round(num(values[k]), 3) for k in keys}) > 1:
                bad.append('同一来源取值不同：' + '，'.join('%s=%s' % (k, values[k]) for k in keys))
        except ValueError:
            if len({values[k] for k in keys}) > 1:
                bad.append('同一来源取值不同：' + '，'.join('%s=%s' % (k, values[k]) for k in keys))
    # 图 5-1、5-2 与取自 T01 的均值
    cols = ('none', 'k1', 'k2', 'k3', 'k4')
    for k, v in values.items():
        parts = reg[k]['source'].split('|')
        if len(parts) != 4 or parts[0] not in ('mean', 'meanpm') or parts[1] != 'T01_main10000_values':
            continue
        cond = dict(c.split('=', 1) for c in parts[2].split('&'))
        net = {x: y for y, x in NETS.items()}.get(cond.get('网络'))
        if not net or '种子' in cond or cond.get('读点') != '10000' or cond.get('指标') != 'D0.5' or parts[3] not in cols \
                or net not in figd.get('fig5_1_capability', {}):
            continue
        n += 1
        fv = float(np.mean([r[cols.index(parts[3])] for r in figd['fig5_1_capability'][net]]))
        if f3(fv) != '%.3f' % num(v):
            bad.append('图 5-1 与 %s 不一致：图 %.3f，表/文 %s' % (k, fv, v))
    return n, bad


def minus_outside(alt, sub):
    """替换 {{键}}；公式 $...$ 内的数值保留连字符。"""
    spans = [m.span() for m in RE_MATH.finditer(alt)]

    def f(m):
        v = sub(m)
        if any(a <= m.start() < b for a, b in spans):
            return v.replace('\u2212', '-')
        return v if v == m.group(0) else minus(v)

    return RE_REF.sub(f, alt)


def render(alt, values):
    miss = [k for k in RE_REF.findall(alt) if k not in values]
    if miss:
        raise Missing('缺 ' + ', '.join(sorted(set(miss))))
    def sub(m):
        v = values[m.group(1)]
        # 方向已由“下降/高/低”等词给出时只写幅度，不带正负号
        if re.search(r'(下降|降低|减少|提高|增加|高|低)\s*(\{\{[^}]+\}\}\s*[、和/]\s*)*$', alt[:m.start()]):
            v = v.lstrip('+-\u2212')
        return v

    return minus_outside(alt, sub)


def not_produced(data, reg, values, why, k, seen=()):
    """缺数键是否确因数据未产生。拿不出证据的一律按“映射缺失”处理。"""
    reason = why.get(k, '')
    if any(t in reason for t in (PEND, '运行状态', '清单中没有可用运行', '未给换仿真器结果')):
        return True
    r = reg[k]
    if reason.startswith('依赖未齐'):
        deps = [x for x in r['depends'].split(',') if x and not x.startswith('@') and x not in values]
        return bool(deps) and all(x not in seen and not_produced(data, reg, values, why, x, seen + (k,))
                                  for x in deps)
    if '中没有匹配行' not in reason:
        return False
    parts = r['source'].split('|')
    if len(parts) < 3:
        return False
    try:
        rows = data.table(parts[1])
    except Missing:
        return True
    cond = dict(c.split('=', 1) for c in parts[2].split('&') if '=' in c)
    for drop in ('k', '种子'):
        if drop not in cond:
            continue
        rest = [x for x in rows if all(x.get(c) == v for c, v in cond.items() if c != drop and c != '指标')]
        if not rest:
            continue
        if drop == '种子':          # 该条件有其他种子的行，唯独没有这个种子
            return all(x.get('种子') != cond['种子'] for x in rest)
        if any(PEND in str(c) for x in rest for c in x.values()):   # 占位行的 k 列为空
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--readout', help='默认取 final_results/LATEST.txt 所指目录')
    ap.add_argument('--sim', help='analyze.py --out 生成的 report.json（含 isaac）')
    ap.add_argument('--src', default=STG)
    ap.add_argument('--choices')
    ap.add_argument('--out', default=os.path.join(ROOT, 'v4_filled'))
    ap.add_argument('--dryrun', action='store_true')
    a = ap.parse_args()
    src, out = os.path.abspath(a.src), os.path.abspath(a.out)
    if not a.readout:
        with io.open(os.path.join(FINAL, 'LATEST.txt'), encoding='utf-8-sig') as f:
            a.readout = os.path.join(FINAL, f.readline().strip())
    if not os.path.isdir(a.readout):
        sys.exit('读数目录不存在: %s' % a.readout)
    if src == out:
        sys.exit('--out 不能与源稿目录相同')
    os.makedirs(out, exist_ok=True)
    with io.open(os.path.join(src, 'FILL_MAP.csv'), encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    reg = {r['key']: r for r in rows}
    errors = ['FILL_MAP.csv 键重复：%s' % k for k in sorted({r['key'] for r in rows if sum(x['key'] == r['key'] for x in rows) > 1})]
    for k, r in reg.items():
        if r['type'] not in TYPES:
            errors.append('FILL_MAP.csv %s：未知类型 %s' % (k, r['type']))
        for x in 'ABCD':
            errors += ['FILL_MAP.csv %s 备选 %s 引用了未登记的键 %s' % (k, x, ref)
                       for ref in RE_REF.findall(r['alt' + x]) if ref not in reg]
    choices_path = a.choices or os.path.join(src, 'FILL_CHOICES.json')
    choices = {}
    if os.path.exists(choices_path):
        with io.open(choices_path, encoding='utf-8') as f:
            choices = {k: v.strip().upper() for k, v in json.load(f).items() if not k.startswith('_') and v.strip()}
    unknown = [k for k in choices if k not in reg]
    if unknown:
        sys.exit('choices 中有未登记的键: %s' % unknown)

    data = Data(os.path.abspath(a.readout), a.sim)
    values, why = {}, {}
    for k, r in reg.items():
        if r['type'].startswith('数值'):
            try:
                values[k] = resolve(data, r['source'], r['format'])
            except Missing as ex:
                why[k] = str(ex)
            except (KeyError, ValueError, IndexError) as ex:
                why[k] = str(ex)
                errors.append('FILL_MAP.csv %s 的取数来源无法执行：%s' % (k, ex))
    figs_done, fig_notes, figd = figures(data, out)
    shown = {k: (v if reg[k]['format'] == 'str' else minus(v)) for k, v in values.items()}

    repl, status = {}, {}
    for k, r in reg.items():
        t = r['type']
        if t.startswith('数值'):
            if k in values:
                repl[k] = shown[k]
                status[k] = '已填'
            else:
                status[k] = '缺数'
        elif t == '固定文字':
            try:
                repl[k] = render(r['altA'], values) if r['altA'] else r['source']
                status[k] = '已填'
            except Missing as ex:
                why[k] = str(ex)
                status[k] = '缺数'
        elif t in ('自动句', '注记'):
            deps = [x for x in r['depends'].split(',') if x]
            miss = [x for x in deps if not (x[1:] in figs_done if x.startswith('@') else x in values)]
            try:
                if miss:
                    raise Missing('依赖未齐 ' + ', '.join(miss))
                repl[k] = render(r['altA'], values)
                status[k] = '已填'
            except Missing as ex:
                why[k] = str(ex)
                status[k] = '缺数'
        elif t == '人工句':
            c = choices.get(k)
            if not c:
                status[k] = '人工句待定'
                continue
            if not r['cond' + c]:
                sys.exit('%s 没有备选 %s' % (k, c))
            try:
                repl[k] = render(r['alt' + c], values)
                status[k] = '已填'
            except Missing as ex:
                why[k] = str(ex)
                status[k] = '人工句缺数'

    used = {}
    for fn in CHAPTER_FILES:
        p = os.path.join(src, fn)
        if not os.path.exists(p):
            continue
        with io.open(p, encoding='utf-8', newline='') as f:
            s = f.read()
        errors += check_source(fn, s, reg)
        for m in list(RE_MARK.finditer(s)) + list(RE_PH.finditer(s)):
            if m.group(1):
                used.setdefault(m.group(1), []).append('%s:%d' % (fn, where(s, m.start())))

        def in_math(text, pos, fill):
            if any(a <= pos < b for a, b in (x.span() for x in RE_MATH.finditer(text))):
                return fill.replace('\u2212', '-')
            return fill

        s = apply_marks(s, repl, lambda pos, fill, src_text=s: in_math(src_text, pos, fill))
        s = RE_PH.sub(lambda m: in_math(m.string, m.start(), repl[m.group(1)]) if m.group(1) in repl else m.group(0), s)
        # 正文中直接写的 {{键}}：有数则填，已登记而缺数则转为可见的【待填:键】，未登记则留下并报错
        def direct(m):
            k = m.group(1)
            if k in values:
                v = shown[k]
                if re.search(r'(下降|降低|减少|提高|增加|高|低)\s*(\{\{[^}]+\}\}\s*[、和/]\s*)*$', m.string[:m.start()]):
                    v = v.lstrip('+-\u2212')
                return v
            return '【待填:%s】' % k if k in reg else m.group(0)

        s = minus_outside(s, direct)
        errors += check_output(fn, s)
        with io.open(os.path.join(out, fn), 'w', encoding='utf-8', newline='') as f:
            f.write(s)
    ncheck, mismatch = consistency(reg, values, figd)
    errors += mismatch
    if os.path.isdir(os.path.join(src, 'figs')):
        for n in os.listdir(os.path.join(src, 'figs')):
            if not os.path.exists(os.path.join(out, 'figs', n)):
                shutil.copy(os.path.join(src, 'figs', n), os.path.join(out, 'figs', n))

    groups = {}
    for k, v in status.items():
        groups.setdefault(v, []).append(k)
    L = ['# 填充报告', '']
    L += ['## 错误（%d）' % len(errors), ''] + (['- ' + e for e in errors] or ['无']) + ['']
    multi = [k for k, v in used.items() if len(v) > 1]
    L += ['## 一致性检查', '',
          '- 同一键在多处出现：%d 个，均由同一取值替换' % len(multi),
          '- 同一来源的不同键、图 5-1 与表/文均值：核对 %d 组，不一致 %d' % (ncheck, len(mismatch)), '']
    if a.dryrun:
        L += ['**演练，数字仅为旧两种子结果，不得用于论文。**', '']
    L += ['读数目录：%s' % a.readout, '换仿真器结果：%s' % (a.sim or '未给'), '选择文件：%s' % (choices_path if choices else '无选择'), '']
    if values.get('N.seed') not in (None, '四'):
        L += ['**警告：主比较种子数为“%s”，不是四个。**' % values['N.seed'], '']
    absent, unmapped = [], []
    for k in groups.get('缺数', []):
        (absent if not_produced(data, reg, values, why, k) else unmapped).append(k)
    L += ['## 计数', ''] + ['- %s：%d' % (g, len(v)) for g, v in sorted(groups.items())]
    L += ['- 缺数（数据未产生）：%d，其中正文实际引用 %d' % (len(absent), sum(k in used for k in absent)),
          '- 缺数（映射缺失）：%d，其中正文实际引用 %d' % (len(unmapped), sum(k in used for k in unmapped))]
    L += ['', '## 图', '', '- 已更新：%s' % (', '.join(figs_done) or '无')] + ['- ' + n for n in fig_notes]
    try:
        L += ['', '## 读数给出的类别（选人工句时参考）', ''] + ['- %s %s：%s（%s）' % (r['编号'], r['比较'], r['类别'], r['数字']) for r in data.table('H_summary')]
    except Missing:
        pass
    L += ['', '## 人工句', '']
    for k, r in reg.items():
        if r['type'] != '人工句':
            continue
        L += ['### %s（%s，%s）— %s' % (k, r['file'], r['location'], status[k]), '', '含义：%s' % r['meaning']]
        if r['source']:
            L.append('依据：%s' % r['source'])
        for x in 'ABCD':
            if r['cond' + x]:
                try:
                    text = render(r['alt' + x], values)
                except Missing as ex:
                    text = r['alt' + x] + ' 〔%s〕' % ex
                L.append('- %s【%s】%s' % (x, r['cond' + x], text or '（删去）'))
        L.append('')
    for title, keys in (('缺数（数据未产生）', absent), ('缺数（映射缺失）', unmapped), ('已填', groups.get('已填', []))):
        L += ['## %s（%d）' % (title, len(keys)), '']
        for k in keys:
            L.append('- %s %s：%s' % (k, reg[k]['meaning'], repl.get(k, why.get(k, '')) if reg[k]['type'].startswith('数值') else why.get(k, '')))
        L.append('')
    with io.open(os.path.join(out, 'FILL_REPORT.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')
    print('  '.join('%s=%d' % (g, len(v)) for g, v in sorted(groups.items())), ' figs=%s' % figs_done)
    print('缺数：数据未产生=%d  映射缺失=%d %s' % (len(absent), len(unmapped), unmapped[:10]))
    print('错误=%d  不一致=%d' % (len(errors), len(mismatch)))
    print('report:', os.path.join(out, 'FILL_REPORT.md'))
    if errors:
        for e in errors[:30]:
            print('  ' + e)
        sys.exit(1)


if __name__ == '__main__':
    main()
