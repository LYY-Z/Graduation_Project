"""第 28 版：在作者 WPS 保存的第 20 版页面（答辩PPT_v21.pptx）上直接改 XML，不经 Office 重新保存。
用法：python build28.py 源.pptx 目标.pptx 讲稿.md（讲稿可省略）。页面顺序改变，slideN.xml 文件名不变，备注按放映顺序写入。"""
import zipfile, re, io, sys, shutil
from xml.sax.saxutils import escape
src, dst = sys.argv[1:3]; md = sys.argv[3] if len(sys.argv) > 3 else None
E = lambda v: str(int(round(v * 914400)))
z = zipfile.ZipFile(src); new = {}
S = lambda i: f'ppt/slides/slide{i}.xml'
X = {i: z.read(S(i)).decode('utf8') for i in (5, 6, 7, 8, 9, 11, 12)}
SP = re.compile(r'<mc:AlternateContent[ >].*?</mc:AlternateContent>|<p:sp>.*?</p:sp>', re.S)
def find(i, name):
    m = [s for s in SP.findall(X[i]) if f'name="{name}"' in s]; assert len(m) == 1, (i, name, len(m)); return m[0]
def put(i, name, new_xml): X[i] = X[i].replace(find(i, name), new_xml, 1)
def drop(i, *names):
    for n in names: put(i, n, '')
def move(s, x=None, y=None, w=None, h=None):
    m = re.search(r'<a:off x="(\d+)" y="(\d+)"/><a:ext cx="(\d+)" cy="(\d+)"/>', s); o = list(m.groups())
    for k, v in enumerate((x, y, w, h)):
        if v is not None: o[k] = E(v)
    return s.replace(m[0], '<a:off x="%s" y="%s"/><a:ext cx="%s" cy="%s"/>' % tuple(o), 1)
def run(t, sz=18, b=0, c='tx1', math=0, sub=0):
    col = f'<a:srgbClr val="{c}"/>' if re.fullmatch('[0-9A-F]{6}', c) else f'<a:schemeClr val="{c}"/>'
    f = '<a:latin typeface="Cambria Math"/><a:ea typeface="Cambria Math"/><a:cs typeface="Cambria Math"/>' if math else ''
    return f'<a:r><a:rPr lang="en-US" sz="{sz*100}"{" b=%s1%s" % (chr(34),chr(34)) if b else ""}{" i=%s1%s" % (chr(34),chr(34)) if math == 1 else ""}{" baseline=%s-20000%s" % (chr(34),chr(34)) if sub else ""} dirty="0"><a:solidFill>{col}</a:solidFill>{f}</a:rPr><a:t>{escape(t)}</a:t></a:r>'
def para(*runs, al='ctr', ln=100): return f'<a:p><a:pPr marL="0" indent="0" algn="{al}"><a:lnSpc><a:spcPct val="{ln*1000}"/></a:lnSpc><a:buNone/></a:pPr>{"".join(runs)}</a:p>'
def body(s, *paras): return re.sub(r'(<a:lstStyle/>).*(</p:txBody>)', lambda m: m[1] + ''.join(paras) + m[2], s, count=1, flags=re.S)
def sub1(i, a, b, n=1):
    assert X[i].count(a) == n, (i, a, X[i].count(a)); X[i] = X[i].replace(a, b)
def nid(i): return max(int(v) for v in re.findall(r'<p:cNvPr id="(\d+)"', X[i]) if int(v) < 900) + 1
def clone(i, name, newname, f):
    s = find(i, name); k = nid(i); t = re.sub(r'<p:cNvPr id="\d+" name="[^"]*"', f'<p:cNvPr id="{k}" name="{newname}"', s, count=1)
    X[i] = X[i].replace(s, s + f(t), 1)
mi = lambda t, sz=18: run(t, sz, math=1); ms = lambda t, sz=18: run(t, sz, math=1, sub=1); mr = lambda t, sz=18: run(t, sz, math=2)

# 第 5 页：只提问题，不提前讲解法
sub1(5, '2.2 研究思路与内容', '2.2 关键问题与研究内容')
QW, CX = 7.45, 9.33
put(5, '标签 103', move(find(5, '标签 103'), w=QW)); drop(5, '标签 104')
rows = [('GRAM 面向四足机器人，如何用于轮足机器人？', 'Go2-W 比四足机器人多 4 个轮电机', '平台适配', 107, 110),
        ('电机突然失效时，策略如何及时调整动作？', '首先需要知道哪个电机已经失效', '多电机失效建模', 114, 117),
        ('失效组合共有 2516 种，一个策略如何高效学习？', '逐一学习效率低，而四条腿结构相同', '腿间参数共享', 121, 125),
        ('四条腿位置不同，如何共用同一个网络？', '同类失效换一条腿，在输入中的位置就不同', '观测对齐', 129, 133)]
for q, why, c, k, a in rows:
    put(5, f'问题 {k}', body(move(find(5, f'问题 {k}'), w=QW), para(run(q, 20, 1, 'tx2')), para(run(why, 18))))
    drop(5, f'思路 {k+1}', f'箭头 {a}')
    s = find(5, f'内容 {k+2}'); put(5, f'内容 {k+2}', body(s, para(run(c, 22, 1, 'bg1'))))

# 原第 7、8、9 页改为 3.1、3.2、3.3；原第 6 页架构图移到第 9 页，改为 3.4
sub1(7, '3.2 平台适配与失效建模', '3.1 平台适配与失效建模')
sub1(8, '3.3 腿间参数共享策略网络', '3.2 腿间参数共享策略网络')
sub1(9, '3.4 观测对齐', '3.3 观测对齐')
sub1(6, '3.1 方法总体架构', '3.4 总体架构与训练')
# 参数共享页：只讲共用，不提前出现"视角"和变换符号
for l in ('左前', '右前', '左后', '右后'): sub1(8, f'{l}腿视角', f'{l}腿输入')
f = find(8, '文字 288')
put(8, '公式 287', re.sub(r'name="[^"]*"', 'name="公式 287"', re.sub(r'<p:cNvPr id="\d+"', '<p:cNvPr id="33"', move(body(f, para(mi('u', 24), ms('i', 24), mr(' = ', 24), mi('ℓ', 24), ms('θ', 24), mr(' (', 24), mi('x', 24), ms('i', 24), mr(')', 24))), x=5.52, w=3.3), count=1), count=1))
put(8, '文字 288', body(f, para(mi('x'), ms('i'), run('：第 i 条腿的输入'), al='l', ln=115), para(mi('ℓ'), ms('θ'), run('：四条腿共用的网络'), al='l', ln=115), para(mi('u'), ms('i'), run('：第 i 条腿的 4 维输出'), al='l', ln=115)))
# 观测对齐页：下方三栏，变换公式移到这里
w, g = (12.43 - 0.5) / 3, 0.25; xs = [0.45 + k * (w + g) for k in range(3)]
for n, x in (('要点底 339', xs[0]), ('要点底 341', xs[1])): put(9, n, move(find(9, n), x=x, w=w))
two = lambda a, b: (para(run(a, 20, 1, 'accent2'), ln=120), para(run(b, 18), ln=120))
put(9, '文字 340', body(move(find(9, '文字 340'), x=xs[0], w=w), *two('失效标志与观测同步重排', '本腿排在位置 1，含义一致')))
put(9, '文字 342', body(move(find(9, '文字 342'), x=xs[1], w=w), *two('增加前后腿标志位', '使网络区分前腿与后腿')))
clone(9, '文字 342', '文字 变换公式', lambda s: body(move(s, x=xs[2]), para(mi('x', 22), ms('i', 22), mr(' = (', 22), mi('T', 22), ms('i', 22), mi('o', 22), mr(', ', 22), mi('T', 22), ms('i', 22), mi('ĉ', 22), mr(', ', 22), mi('b', 22), ms('i', 22), mr(')', 22), ln=120), para(mi('T'), ms('i'), run('：视角变换　'), mi('b'), ms('i'), run('：前后腿标志'), ln=120)))
clone(9, '要点底 341', '要点底 变换公式', lambda s: move(s, x=xs[2]))

# 第 11 页：用存活率数据代替没有依据的文字（T05b_b1_compare.md：k2 0.9470/0.9428，k3 0.8431/0.8441）
sub1(11, '提升的来源', '存活率 / %', 2)
t = find(11, '文字 387')
put(11, '文字 387', body(move(t, x=9.5, y=5.95, w=3.23, h=0.36), para(run('保持直立的能力相当', 18, 1, 'accent2'))))
cols = [(9.5, 1.1), (10.6, 1.06), (11.67, 1.06)]
cells = [[('', 'tx1', 0), ('对称网络', 'accent1', 1), ('共享网络', 'accent2', 1)], [('失效 2 个', 'tx2', 1), ('94.7', 'tx1', 0), ('94.3', 'tx1', 0)], [('失效 3 个', 'tx2', 1), ('84.3', 'tx1', 0), ('84.4', 'tx1', 0)]]
for r, row in enumerate(cells):
    for (x, cw), (txt, col, b) in zip(cols, row):
        if txt: clone(11, '文字 387', f'存活率 {r}-{txt}', lambda s: body(move(s, x=x, y=5.16 + r * 0.255, w=cw, h=0.25), para(run(txt, 16, b, col))))

# 第 12 页：示例中三种网络都没有摔倒（V1、V6 结局：存活但速度不达标 ×2、行驶成功）
W = lambda t: run(t, 22, 1, 'bg1'); H = lambda t: run(t, 22, 1, 'FFC58A')
put(12, '结论带 418', body(find(12, '结论带 418'), para(W('示例中三种网络均保持直立，共享网络'), H('更能跟随速度指令'))))

for i, x in X.items(): new[S(i)] = x
p = z.read('ppt/presentation.xml').decode('utf8'); ids = re.findall(r'<p:sldId [^>]*/>', p); rel = z.read('ppt/_rels/presentation.xml.rels').decode()
def num(s):
    r = re.search(r'r:id="(\w+)"', s)[1]; t = [e for e in re.findall(r'<Relationship [^>]*>', rel) if f'Id="{r}"' in e][0]; return int(re.search(r'slides/slide(\d+)\.xml', t)[1])
assert [num(s) for s in ids] == list(range(1, 20))
order = [1, 2, 3, 4, 5, 7, 8, 9, 6] + list(range(10, 20))
block = ''.join(ids); assert block in p; new['ppt/presentation.xml'] = p.replace(block, ''.join(ids[k - 1] for k in order))
for pos, k in enumerate(order, 1):   # 页码缓存
    x = new.get(S(k)) or z.read(S(k)).decode('utf8'); y = re.sub(r'(type="slidenum".*?<a:t>)[^<]*(</a:t>)', lambda m: m[1] + str(pos) + m[2], x, count=1, flags=re.S)
    if y != x: new[S(k)] = y
if md:
    t = io.open(md, encoding='utf-8').read(); b = t[t.index('## 第 1 页'):t.index('## 时间安排')]
    notes = {int(m[1]): [l for l in m[2].strip().split('\n') if l.strip() and l.strip() != '---'] for m in re.finditer(r'(?ms)^## 第 (\d+) 页[^\n]*\n(.*?)(?=^## |\Z)', b)}; assert sorted(notes) == list(range(1, 18))
    for pos in range(1, 18):
        n = 'ppt/notesSlides/' + re.search(r'notesSlides/(notesSlide\d+\.xml)', z.read(f'ppt/slides/_rels/slide{order[pos-1]}.xml.rels').decode())[1]
        ps = ''.join('<a:p><a:r><a:rPr lang="zh-CN" altLang="en-US" dirty="0"/><a:t>%s</a:t></a:r></a:p>' % escape(l) for l in notes[pos])
        y, k = re.subn(r'(<p:ph type="body"[^>]*/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>).*?(</p:txBody>)', lambda m: m[1] + ps + m[2], z.read(n).decode('utf8'), count=1, flags=re.S); assert k == 1, n; new[n] = y
import xml.dom.minidom as M
for n, x in new.items():
    d = M.parseString(x.encode('utf8'))
    if '/slides/' in n: q = [e.getAttribute('id') for e in d.getElementsByTagName('p:cNvPr')]; print(n, 'dup ids', sorted({a for a in q if q.count(a) > 1}))
o = zipfile.ZipFile(dst + '.tmp', 'w', zipfile.ZIP_DEFLATED)
for it in z.infolist(): o.writestr(it, new[it.filename].encode('utf8') if it.filename in new else z.read(it.filename))
o.close(); shutil.move(dst + '.tmp', dst); print('ok', dst, len(new))
