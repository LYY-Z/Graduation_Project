// 答辩 PPT 第 14 版公用框架（由第 13 版复制，增加分式、求和与波浪号）：slide({nav,title,tag})，标题下不再放说明行，内容区 y=1.56–6.36，面板横向间距 G.gap、纵向间距 G.vgap 全篇统一，底部 conclude() 结论带；第 1–17 页为正式页，第 18、19 页为备查页。字号：正文 18，表格与图内不小于 16，不放灰色小字。新图放 figs/v14，路径 P.FIG14，不变的图仍引用 P.FIG13。版式规范见 ../../DESIGN_v14.md、DESIGN_v13.md
//
// ───────── 写一页的方法 ─────────
// 新建 slides/sNN.js（s01–s17 正式页，s18、s19 备查页），导出 function (pres, L)，单位一律为英寸、磅：
//
//   module.exports = function (pres, L) {
//     const { C, F, G } = L;
//     const s = L.slide({ nav: 2, title: '3.1 失效建模与评测方法' });   // nav: 0–4 对应五个章节；备查页 nav: null
//     const [a, b] = L.cols([5, 7]);                                    // 按比例分栏，返回 [{x,y,w,h}, …]，栏间留 G.gap 放箭头
//     const p = L.panel(s, { ...a, title: '失效模型' });                // 带标签的版块，返回标签以下可用区域 {x,y,w,h}
//     L.panel(s, { ...b, title: '评测流程' });
//     L.arrow(s, a, b);                                                 // a 右缘与 b 左缘之间的实心箭头
//     L.text(s, '短标注', p.x, p.y, p.w, 0.3);
//     L.conclude(s, ['共 ', L.num('2516'), ' 种组合']);                 // 底部结论带，L.num() 为浅橙数字
//   };
//
// build.js 会按文件名顺序装入 slides/ 下存在的页面。
//
// ───────── 接口 ─────────
// 常量   C 颜色（主题色，直接用于 color / fill）；HEX 十六进制色（表格边框、图表网格线等只收十六进制的选项用）；
//        F 字号；G 版式坐标；D 数据（figs/defense_fig_data.json）；P 路径（FIG=figs/v6，MED=视频与照片，DIR=defense）
// 页面   slide({nav,title,tag})   coverSlide()（空白版式）
// 分区   cols(比例[,区域])  rows(比例[,区域[,行距]])  panel(s,{x,y,w,h,title,dash,labelW})  arrow(s,a,b[,方向])  conclude(s,内容)
// 图元   text  rect  oval  line（head:true 带箭头，dash:true 虚线）  block（实心块箭头）  tag（实心小标签）  pic（按宽等比放图）  bullets
// 公式   formula(s, [片段…], x,y,w,h,{fontSize,align})，片段用 L.M：
//          M.v('κ') 斜体变量  M.t('clip') 正体  M.sub(底,下标)  M.sup(底,上标)  M.ss(底,下标,上标)  M.hat(x)  M.dot(x)  M.til(x)  M.frac(分子,分母)  M.sum(下限,求和项)
//        普通空格只用于兼容文本，原生公式会自动排运算符间距；确需空隙写 \u2009。汉字不要放进公式
//        写成 PowerPoint 原生公式（可编辑）；不支持原生公式的软件显示 Cambria Math 文本
// 表格   table(s, 行数组, {x,y,w,colW,rowH,hl:[强调列号],hlRow:[强调行号],total:true})  三线表样式，首行为表头
// 视频   video(s, 文件名（不含扩展名，在 P.MED 下，封面为 <名>_poster.png）, x,y,w,h, {name,descr,dur 毫秒})  进页自动播放、循环、静音
// 数字   pct('0.815') → '81.5'   pp('+0.079') → '+8'
// 备注   若存在 defense/讲稿_v14.md，build.js 按“## 第 N 页”写入第 N 页备注
//
// 约定：同一 options 对象不要传给两次 add* 调用（pptxgenjs 会改写它）；文字框一律用 L.text（边距为 0）。
const path = require('path'), fs = require('fs');
const pptxgen = require('pptxgenjs');

const DIR = path.resolve(__dirname, '..', '..');
const P = { DIR, FIG: path.join(DIR, 'figs', 'v6'), FIG7: path.join(DIR, 'figs', 'v7'), FIG8: path.join(DIR, 'figs', 'v8'), FIG9: path.join(DIR, 'figs', 'v9'), FIG10: path.join(DIR, 'figs', 'v10'), FIG13: path.join(DIR, 'figs', 'v13'), FIG14: path.join(DIR, 'figs', 'v14'), MED: path.join(DIR, 'figs', 'media_v5_1'), LOGO: path.join(DIR, 'figs', 'v6', 'logo_sztu.png') };
const D = JSON.parse(fs.readFileSync(path.join(DIR, 'figs', 'defense_fig_data.json'), 'utf8'));

// ───────── 颜色、字号、版式 ─────────
const HEX = { ink: '1F2430', white: 'FFFFFF', dark: '16296B', light: 'E9EEF8', main: '244094', orange: 'E0661A', red: 'C8302B', gray: '8C9099', pale: 'F4F6FB', sub: '5A6170',
  numOnBand: 'FFC58A', orangePale: 'FDEBDD', rule: 'C9D2E6', main2: '8FA3D1', main3: 'C6D0E8', rest: 'EEF0F4' };
const THEME = { name: 'SZTU Defense v6', headFontFace: 'Arial', bodyFontFace: 'Arial', colors: { dk1: HEX.ink, lt1: HEX.white, dk2: HEX.dark, lt2: HEX.light,
  accent1: HEX.main, accent2: HEX.orange, accent3: HEX.red, accent4: HEX.gray, accent5: HEX.pale, accent6: HEX.sub, hlink: HEX.main, folHlink: HEX.sub } };
const EA = '微软雅黑', MATH = 'Cambria Math';

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.title = '机器人自适应运动控制方法研究与实现';
pres.theme = { headFontFace: 'Arial', bodyFontFace: 'Arial' };
const S = pres.SchemeColor, R = pres.ShapeType;
const C = { ink: S.text1, white: S.background1, dark: S.text2, light: S.background2, main: S.accent1, orange: S.accent2, red: S.accent3, gray: S.accent4, pale: S.accent5, sub: S.accent6,
  numOnBand: HEX.numOnBand, orangePale: HEX.orangePale, rule: HEX.rule, main2: HEX.main2, main3: HEX.main3, rest: HEX.rest };
const NET = [{ key: 'plain', name: '整机网络', color: C.gray, hex: HEX.gray }, { key: 'sym', name: '对称网络', color: C.main, hex: HEX.main }, { key: 'leg', name: '共享网络', color: C.orange, hex: HEX.orange }];
const F = { title: 26, conclude: 20, label: 18, body: 18, small: 16, formula: 18, nav: 16, page: 12, note: 14 };
const G = { W: 13.333, H: 7.5, x: 0.45, w: 12.433, y0: 1.56, y1: 6.36, gap: 0.3, vgap: 0.18, labelH: 0.36, pad: 0.15, headH: 0.72, bandY: 6.54, bandH: 0.54 };
const GB = { ...G, y0: 2.05, y1: 6.95 };
const NAV = ['研究背景', '思路与内容', '研究方法', '实验结果', '总结'];
const SECTION = [...NAV, '备查'];
const area = () => ({ x: G.x, y: G.y0, w: G.w, h: G.y1 - G.y0 });

// ───────── 版式（每个章节一个，导航高亮不同）─────────
// 版式名用英文：含图片的版式名会进入媒体文件名，中文名会使 PowerPoint 打不开文件
const titlePh = () => ({ placeholder: { options: { name: 'title', type: 'title', x: G.x + 0.34, y: 0.86, w: 10.4, h: 0.54, fontSize: F.title, bold: true, color: C.dark, align: 'left', valign: 'middle', margin: 0 }, text: '' } });
const pageNo = () => ({ x: 11.883, y: 7.12, w: 1.0, h: 0.26, fontSize: F.page, color: C.sub, align: 'right', margin: 0 });
const LOGO_R = 517 / 98, NAVW = 1.28;
[0, 1, 2, 3, 4, null].forEach((cur) => {
  const o = [{ image: { path: P.LOGO, x: G.x, y: 0.15, w: 0.42 * LOGO_R, h: 0.42 } }];
  if (cur !== null) NAV.forEach((t, j) => {
    const on = j === cur;
    o.push({ text: { text: t, options: { ...(on ? { shape: R.rect, fill: { color: C.main } } : {}), x: G.x + G.w - NAVW * (5 - j), y: 0, w: NAVW, h: G.headH, fontSize: F.nav, bold: on, color: on ? C.white : C.sub, align: 'center', valign: 'middle', margin: 0 } } });
  });
  o.push({ rect: { x: 0, y: G.headH - 0.01, w: G.W, h: 0.021, fill: { color: C.main } } });
  o.push({ rect: { x: G.x, y: 1.03, w: 0.2, h: 0.2, fill: { color: C.main } } });
  o.push(titlePh());
  pres.defineSlideMaster({ title: cur === null ? 'Backup' : 'Section' + (cur + 1), background: { color: C.white }, objects: o, slideNumber: pageNo() });
});
pres.defineSlideMaster({ title: 'Plain', background: { color: C.white }, objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.8, y: 2.2, w: 11.7, h: 0.9, fontSize: 40, bold: true, color: C.white, align: 'left', valign: 'middle', margin: 0 }, text: '' } }] });

// ───────── 图元 ─────────
let cnt = 0;
const nm = (n) => (n || '对象') + ' ' + (++cnt);
const text = (s, t, x, y, w, h, o = {}) => s.addText(t, { x, y, w, h, fontSize: F.body, color: C.ink, align: 'left', valign: 'middle', margin: 0, isTextBox: true, ...o, objectName: nm(o.name || '文字') });
const note = (s, t, x, y, w, o = {}) => text(s, t, x, y, w, 0.26, { fontSize: F.note, color: C.sub, align: 'center', name: '图注', ...o });
const shp = (type) => (s, x, y, w, h, o = {}) => {
  const base = { x, y, w, h, fill: o.fill ? { color: o.fill } : { type: 'none' }, line: o.line ? { color: o.line, width: o.lw || 1, dashType: o.dash ? 'dash' : 'solid' } : undefined, objectName: nm(o.name || '形状') };
  if (o.rotate) base.rotate = o.rotate;
  if (o.text === undefined) return s.addShape(type, base);
  return s.addText(o.text, { ...base, shape: type, fontSize: o.fontSize || F.body, bold: o.bold, wrap: o.wrap, color: o.color || C.ink, align: o.align || 'center', valign: 'middle', margin: o.margin || 0, fontFace: o.fontFace });
};
const rect = shp(R.rect), oval = shp(R.ellipse);
const line = (s, x1, y1, x2, y2, o = {}) => {
  const back = x2 < x1 || (x1 === x2 && y2 < y1), down = back ? y2 > y1 : y2 < y1;
  s.addShape(R.line, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), flipV: down && x1 !== x2,
    line: { color: o.color || C.ink, width: o.w || 1.5, dashType: o.dash ? 'dash' : 'solid', beginArrowType: o.head && back ? 'triangle' : undefined, endArrowType: o.head && !back ? 'triangle' : undefined }, objectName: nm(o.name || '连线') });
};
// 实心块箭头，以 (cx, cy) 为中心；dir: right / down / left / up
const block = (s, cx, cy, o = {}) => {
  const d = o.dir || 'right', hz = d === 'right' || d === 'left', len = o.len || 0.3, th = o.th || 0.34, w = hz ? len : th, h = hz ? th : len;
  s.addShape(R[d + 'Arrow'], { x: cx - w / 2, y: cy - h / 2, w, h, fill: { color: o.color || C.main }, objectName: nm('箭头') });
};
const tag = (s, t, x, y, w, h, o = {}) => rect(s, x, y, w, h, { fill: C.main, color: C.white, bold: true, name: '标签', ...o, text: t });
const pngSize = (f) => { const b = fs.readFileSync(f); if (b[0] === 0x89) return [b.readUInt32BE(16), b.readUInt32BE(20)]; let i = 2; for (;;) { const m = b[i + 1], l = b.readUInt16BE(i + 2); if (m >= 0xc0 && m <= 0xc3) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)]; i += 2 + l; } };
// 放图：按宽度等比，返回高度。file 为绝对路径或 figs/v6 下的文件名
const pic = (s, file, x, y, w, alt) => { const f = path.isAbsolute(file) ? file : path.join(P.FIG, file), [a, b] = pngSize(f), h = w * b / a; s.addImage({ path: f, x, y, w, h, altText: alt, objectName: nm('图 ' + alt) }); return h; };
const bullets = (s, items, x, y, w, h, o = {}) => text(s, items.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < items.length - 1, paraSpaceAfter: o.space === undefined ? 5 : o.space } })), x, y, w, h, { valign: 'top', ...o });

// ───────── 页面、分区、版块 ─────────
const slide = ({ nav, title, tag: t }) => {
  const bk = nav === null || nav === undefined;
  const s = pres.addSlide({ masterName: bk ? 'Backup' : 'Section' + (nav + 1) });
  s.addText(title, { placeholder: 'title' });
  if (t) { const w = Math.max(1.25, tw(t, F.label) + 0.36); tag(s, t, G.x + G.w - w, 0.95, w, 0.36, { fill: C.dark, wrap: false }); }
  return s;
};
const coverSlide = () => pres.addSlide({ masterName: 'Plain' });
const cols = (ratio, a = area(), gap = G.gap) => { const u = (a.w - gap * (ratio.length - 1)) / ratio.reduce((p, q) => p + q, 0); let x = a.x; return ratio.map((r) => { const o = { x, y: a.y, w: r * u, h: a.h }; x += r * u + gap; return o; }); };
const rows = (ratio, a = area(), gap = G.vgap) => { const u = (a.h - gap * (ratio.length - 1)) / ratio.reduce((p, q) => p + q, 0); let y = a.y; return ratio.map((r) => { const o = { x: a.x, y, w: a.w, h: r * u }; y += r * u + gap; return o; }); };
// 文字宽度估算（英寸）：汉字 1 em，数字与西文 0.56 em，空格 0.28 em
const tw = (t, pt) => [...t].reduce((a, c) => a + (/[\u2e80-\uffef]/.test(c) ? 1 : c === ' ' ? 0.28 : 0.56), 0) * pt / 72;
const panel = (s, o) => {
  rect(s, o.x, o.y, o.w, o.h, { line: C.main, lw: 1, dash: o.dash, name: '版块框 ' + o.title });
  const lw = Math.min(o.labelW || Math.max(1.5, tw(o.title, F.label) + 0.5), o.w);
  tag(s, o.title, o.x + (o.w - lw) / 2, o.y, lw, G.labelH, { fontSize: o.labelSize || F.label, wrap: false, fill: o.fill || C.main, name: '版块标签' });
  const top = G.labelH + 0.12;
  return { x: o.x + G.pad, y: o.y + top, w: o.w - 2 * G.pad, h: o.h - top - 0.12 };
};
const arrow = (s, a, b, dir = 'right') => dir === 'right' ? block(s, (a.x + a.w + b.x) / 2, o_mid(a, b)) : block(s, a.x + a.w / 2, (a.y + a.h + b.y) / 2, { dir: 'down', len: Math.min(0.3, b.y - a.y - a.h - 0.02) });
const o_mid = (a, b) => { const t = Math.max(a.y, b.y), e = Math.min(a.y + a.h, b.y + b.h); return (t + e) / 2; };
const num = (t) => ({ text: t, options: { color: C.numOnBand } });
const conclude = (s, t) => { const r = (Array.isArray(t) ? t : [t]).map((q) => (typeof q === 'string' ? { text: q, options: {} } : q)); rect(s, G.x, G.bandY, G.w, G.bandH, { fill: C.main, color: C.white, bold: true, fontSize: F.conclude, text: r, name: '结论带' }); };

// ───────── 表格：三线表 ─────────
const table = (s, data, o) => {
  const n = data.length, bd = (pt, c) => ({ type: 'solid', pt, color: c }), no = { type: 'none' };
  const cells = data.map((r, i) => r.map((v, j) => {
    const cell = v !== null && typeof v === 'object' && !Array.isArray(v) ? v : { text: v }, head = i === 0, tot = o.total && i === n - 1, hl = (o.hl || []).includes(j) && !head, hr = (o.hlRow || []).includes(i);
    return { text: typeof cell.text === 'number' ? String(cell.text) : cell.text, options: { align: 'center', valign: 'middle', fontSize: o.fontSize || F.small, color: head ? C.dark : hl || hr ? C.orange : C.ink, bold: head || tot || hl || hr,
      fill: head ? { color: C.light } : tot ? { color: C.pale } : undefined, border: [i === 0 ? bd(1.5, HEX.main) : i === 1 ? bd(0.75, HEX.main) : bd(0.5, HEX.rule), no, i === n - 1 ? bd(1.5, HEX.main) : i === 0 ? bd(0.75, HEX.main) : bd(0.5, HEX.rule), no], ...(cell.options || {}) } };
  }));
  s.addTable(cells, { x: o.x, y: o.y, w: o.w, colW: o.colW, rowH: o.rowH, margin: 0, objectName: nm('表格') });
};

// ───────── 公式 ─────────
const esc = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const arr = (x) => (Array.isArray(x) ? x : [typeof x === 'string' ? M.v(x) : x]);
const M = {
  v: (t) => ({ k: 'r', t, i: true }), t: (t) => ({ k: 'r', t, i: false }),
  sub: (e, b) => ({ k: 'sub', e: arr(e), b: arr(b) }), sup: (e, p) => ({ k: 'sup', e: arr(e), p: arr(p) }), ss: (e, b, p) => ({ k: 'ss', e: arr(e), b: arr(b), p: arr(p) }),
  hat: (e) => ({ k: 'acc', c: '\u0302', e: arr(e) }), dot: (e) => ({ k: 'acc', c: '\u0307', e: arr(e) }), til: (e) => ({ k: 'acc', c: '\u0303', e: arr(e) }),
  frac: (e, b) => ({ k: 'frac', e: arr(e), b: arr(b) }), sum: (b, e) => ({ k: 'sum', b: arr(b), e: arr(e) }),
};
const omml = (ns, sz, col) => ns.map((n) => {
  const g = (q) => omml(q, sz, col), cp = `<m:ctrlPr><a:rPr lang="en-US" sz="${sz}" i="1"><a:solidFill><a:schemeClr val="${col}"/></a:solidFill><a:latin typeface="${MATH}"/></a:rPr></m:ctrlPr>`;
  if (n.k === 'r') return `<m:r>${n.i ? '' : '<m:rPr><m:sty m:val="p"/></m:rPr>'}<a:rPr lang="en-US" sz="${sz}"${n.i ? ' i="1"' : ' i="0"'}><a:solidFill><a:schemeClr val="${col}"/></a:solidFill><a:latin typeface="${MATH}"/><a:ea typeface="${MATH}"/></a:rPr><m:t>${esc(n.t.replace(/ /g, ''))}</m:t></m:r>`;
  if (n.k === 'sub') return `<m:sSub><m:sSubPr>${cp}</m:sSubPr><m:e>${g(n.e)}</m:e><m:sub>${g(n.b)}</m:sub></m:sSub>`;
  if (n.k === 'sup') return `<m:sSup><m:sSupPr>${cp}</m:sSupPr><m:e>${g(n.e)}</m:e><m:sup>${g(n.p)}</m:sup></m:sSup>`;
  if (n.k === 'ss') return `<m:sSubSup><m:sSubSupPr>${cp}</m:sSubSupPr><m:e>${g(n.e)}</m:e><m:sub>${g(n.b)}</m:sub><m:sup>${g(n.p)}</m:sup></m:sSubSup>`;
  if (n.k === 'frac') return `<m:f><m:fPr>${cp}</m:fPr><m:num>${g(n.e)}</m:num><m:den>${g(n.b)}</m:den></m:f>`;
  if (n.k === 'sum') return `<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/><m:supHide m:val="1"/>${cp}</m:naryPr><m:sub>${g(n.b)}</m:sub><m:sup/><m:e>${g(n.e)}</m:e></m:nary>`;
  return `<m:acc><m:accPr><m:chr m:val="${n.c}"/>${cp}</m:accPr><m:e>${g(n.e)}</m:e></m:acc>`;
}).join('');
const flat = (ns, st = {}) => ns.flatMap((n) => {
  if (n.k === 'r') return [{ text: n.t, options: { ...st, italic: n.i } }];
  if (n.k === 'acc') { const r = flat(n.e, st); r[r.length - 1].text += n.c; return r; }
  if (n.k === 'frac') return [...flat(n.e, st), { text: ' / ', options: { ...st } }, ...flat(n.b, st)];
  if (n.k === 'sum') return [{ text: '∑', options: { ...st } }, ...flat(n.b, { subscript: true }), ...flat(n.e, st)];
  return [...flat(n.e, st), ...(n.b ? flat(n.b, { subscript: true }) : []), ...(n.p ? flat(n.p, { superscript: true }) : [])];
});
const formulas = [];
const formula = (s, parts, x, y, w, h, o = {}) => {
  const name = nm('公式'), size = o.fontSize || F.formula, align = o.align || 'center';
  s.addText(flat(parts).map((r) => ({ text: r.text, options: { ...r.options, fontFace: MATH } })), { x, y, w, h, fontSize: size, color: o.color || C.ink, align, valign: 'middle', margin: 0, isTextBox: true, wrap: true, objectName: name });
  formulas.push({ name, xml: `<a:p><a:pPr algn="${{ left: 'l', center: 'ctr', right: 'r' }[align]}"/><a14:m xmlns:a14="http://schemas.microsoft.com/office/drawing/2010/main"><m:oMathPara xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:oMathParaPr><m:jc m:val="${align}"/></m:oMathParaPr><m:oMath>${omml(parts, size * 100, o.color || C.ink)}</m:oMath></m:oMathPara></a14:m></a:p>` });
};

// ───────── 视频 ─────────
const videos = [];
const video = (s, file, x, y, w, h, o) => {
  s.addMedia({ type: 'video', path: path.join(P.MED, file + '.mp4'), extn: 'mp4', x, y, w, h, objectName: o.name, cover: 'data:image/png;base64,' + fs.readFileSync(path.join(P.MED, file + '_poster.png')).toString('base64') });
  videos.push(o);
};

const pct = (v) => (Number(v) * 100 + 1e-9).toFixed(1);
const pp = (v) => (Number(v) >= 0 ? '+' : '−') + Math.round(Math.abs(Number(v)) * 100 + 1e-9);

module.exports = { pres, R, C, HEX, F, G, GB, D, P, NET, NAV, THEME, EA, MATH, M, area, slide, coverSlide, cols, rows, panel, arrow, block, conclude, num, text, note, rect, oval, line, tag, pic, bullets, table, formula, video, pct, pp, tw, _: { formulas, videos } };
