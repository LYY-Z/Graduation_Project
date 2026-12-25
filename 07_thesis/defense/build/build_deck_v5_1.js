// 答辩 PPT v5.1 生成脚本（由 build_deck_v5.js 复制，按修改清单修订；设计规范 DESIGN_v5.md）。运行方法见 BUILD_NOTES_v5.1.md
const path = require('path'), fs = require('fs');
const pptxgen = require('pptxgenjs');
const DIR = path.resolve(__dirname, '..'), FIG = path.join(DIR, 'figs', 'v5_1'), MED = path.join(DIR, 'figs', 'media_v5_1');
const OUT = path.join(DIR, '答辩PPT_v5.1.pptx');
const EA = '微软雅黑';
const THEME = { name: 'Defense v5', headFontFace: 'Arial', bodyFontFace: 'Arial', colors: {
  dk1: '14213D', lt1: 'FFFFFF', dk2: '14213D', lt2: 'EEF2F7', accent1: 'AD5400', accent2: '3E6FA3', accent3: '666C78',
  accent4: 'C0392B', accent5: 'FCEFE0', accent6: '4B5A73', hlink: '3E6FA3', folHlink: '7F8896' } };
// 含图片的版式名用英文：版式名会成为媒体文件名，中文文件名会使 PowerPoint 打不开文件
const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE'; pres.title = '机器人自适应运动控制方法研究与实现'; pres.theme = { headFontFace: 'Arial', bodyFontFace: 'Arial' };
const S = pres.SchemeColor, NAVY = S.text1, WHITE = S.background1, TINT = S.background2, ORANGE = S.accent1, BLUE = S.accent2, GRAY = S.accent3, RED = S.accent4, PALE = S.accent5, SUB = S.accent6;
const NET = [['整机网络', GRAY], ['对称网络', BLUE], ['共享网络', ORANGE]];
const ML = 0.6, CW = 12.13, R = pres.ShapeType;

// ---------------------------------------------------------------- 版式
const NAV = ['研究背景', '研究方法', '实验结果', '总结展望'];
const pageNo = { x: 11.93, y: 7.0, w: 0.8, h: 0.3, fontSize: 14, color: SUB, align: 'right', margin: 0 };
const titlePh = { placeholder: { options: { name: 'title', type: 'title', x: ML, y: 0.62, w: CW, h: 0.7, fontSize: 34, bold: true, color: NAVY, align: 'left', valign: 'middle', margin: 0 }, text: '' } };
NAV.forEach((n, i) => {
  const o = [titlePh];
  NAV.forEach((m, j) => {
    const x = 8.33 + j * 1.12;
    o.push({ text: { text: m, options: { ...(i === j ? { shape: R.roundRect, rectRadius: 0.16, fill: { color: NAVY } } : {}), x, y: 0.2, w: 1.04, h: 0.32, fontSize: 14, bold: i === j, color: i === j ? WHITE : GRAY, align: 'center', valign: 'middle', margin: 0 } } });
  });
  pres.defineSlideMaster({ title: '内容页 ' + n, background: { color: WHITE }, objects: o, slideNumber: { ...pageNo } });
});
pres.defineSlideMaster({ title: '备用页', background: { color: WHITE }, slideNumber: { ...pageNo }, objects: [titlePh,
  { text: { text: '备用', options: { shape: R.roundRect, rectRadius: 0.16, fill: { color: GRAY }, x: 11.69, y: 0.2, w: 1.04, h: 0.32, fontSize: 14, bold: true, color: WHITE, align: 'center', valign: 'middle', margin: 0 } } }] });
const dark = (name, bg, t, b) => pres.defineSlideMaster({ title: name, background: { path: path.join(MED, bg) }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', ...t, bold: true, color: WHITE, align: 'left', valign: 'top', margin: 0 }, text: '' } },
  { placeholder: { options: { name: 'body', type: 'body', ...b, color: WHITE, align: 'left', valign: 'top', margin: 0 }, text: '' } }] });
dark('Cover', 'cover_bg.png', { x: 0.8, y: 1.6, w: 6.6, h: 1.7, fontSize: 44 }, { x: 0.8, y: 4.75, w: 5.4, h: 2.0, fontSize: 20 });
dark('Thanks', 'thanks_bg.png', { x: 0.8, y: 2.0, w: 5.2, h: 1.1, fontSize: 60 }, { x: 0.8, y: 3.55, w: 5.4, h: 1.6, fontSize: 26 });

// ---------------------------------------------------------------- 工具
let cnt = 0;
const nm = (n) => n || '对象' + (++cnt);
const T = (s, t, x, y, w, h, o = {}) => s.addText(t, { x, y, w, h, fontSize: 20, color: NAVY, margin: 0, valign: 'middle', isTextBox: true, objectName: nm(o.name), ...o });
const box = (s, x, y, w, h, o = {}) => s.addShape(R.roundRect, { x, y, w, h, rectRadius: o.r === undefined ? 0.14 : o.r, fill: { color: o.fill || TINT }, line: o.line ? { color: o.line, width: o.lw || 1.5 } : undefined, objectName: nm(o.name) });
const tbox = (s, t, x, y, w, h, o = {}) => s.addText(t, { shape: R.roundRect, rectRadius: o.r === undefined ? 0.14 : o.r, x, y, w, h, fill: { color: o.fill || NAVY }, line: o.line ? { color: o.line, width: 1.5 } : undefined, fontSize: o.fontSize || 20, bold: o.bold, color: o.color || WHITE, align: 'center', valign: 'middle', margin: 0.05, wrap: o.wrap, objectName: nm(o.name) });
const line = (s, x1, y1, x2, y2, o = {}) => s.addShape(R.line, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), flipV: (x2 - x1) * (y2 - y1) < 0, flipH: false,
  line: { color: o.color || NAVY, width: o.w || 2.25, dashType: o.dash, beginArrowType: o.head && (x2 < x1 || (x1 === x2 && y2 < y1)) ? 'triangle' : undefined, endArrowType: o.head && !(x2 < x1 || (x1 === x2 && y2 < y1)) ? 'triangle' : undefined }, objectName: nm(o.name) });
const dot = (s, x, y, d, c, o = {}) => s.addShape(o.sq ? R.roundRect : R.ellipse, { x: x - d / 2, y: y - d / 2, w: d, h: d, rectRadius: o.sq ? 0.04 : undefined, fill: { color: c }, line: o.line ? { color: o.line, width: 1.5 } : undefined, objectName: nm(o.name) });
const pngSize = (f) => { const b = fs.readFileSync(f); if (b[0] === 0x89) return [b.readUInt32BE(16), b.readUInt32BE(20)]; let i = 2; for (;;) { const m = b[i + 1], l = b.readUInt16BE(i + 2); if (m >= 0xc0 && m <= 0xc3) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)]; i += 2 + l; } };
const pic = (s, f, x, y, w, alt, round) => { const [a, b] = pngSize(f), h = w * b / a; s.addImage({ path: f, x, y, w, h, altText: alt, objectName: (round ? '圆角' : '') + alt }); return h; };
const big = (n, u, size = 60, c = ORANGE, us = 22) => [{ text: n, options: { fontSize: size, bold: true, color: c } }, ...(u ? [{ text: ' ' + u, options: { fontSize: us, bold: true, color: c } }] : [])];
// 俯视机器人小图：4 条腿顺序为左前、右前、左后、右后；colors 为各腿颜色
const glyph = (s, cx, cy, k, legs, name, body) => {
  const bw = 0.34 * k, bh = 0.82 * k;
  [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([a, b], i) => {
    line(s, cx + a * bw / 2, cy + b * bh * 0.32, cx + a * (bw / 2 + 0.16 * k), cy + b * bh * 0.32, { w: 2.5, color: legs[i], name: name + '连杆' + (i + 1) });
    s.addShape(R.roundRect, { x: cx + a * (bw / 2 + 0.23 * k) - 0.085 * k, y: cy + b * bh * 0.32 - 0.16 * k, w: 0.17 * k, h: 0.32 * k, rectRadius: 0.05 * k, fill: { color: legs[i] }, objectName: name + '腿' + (i + 1) });
  });
  s.addShape(R.roundRect, { x: cx - bw / 2, y: cy - bh / 2, w: bw, h: bh, rectRadius: 0.09 * k, fill: { color: WHITE }, line: { color: body || NAVY, width: 2 }, objectName: name + '机身' });
  s.addShape(R.triangle, { x: cx - 0.07 * k, y: cy - bh * 0.4, w: 0.14 * k, h: 0.11 * k, fill: { color: body || NAVY }, objectName: name + '朝向' });
};
// 演讲者备注：正式页取 讲稿_v5.1.md 中该页的正文（不含标题与用时，去掉加粗记号）
const SCRIPT = {};
fs.readFileSync(path.join(DIR, '讲稿_v5.1.md'), 'utf8').split(/^## /m).forEach((b) => { const m = b.match(/^第 (\d+) 页[^\n]*\n([\s\S]*?)(?:\n---|$)/); if (m) SCRIPT[+m[1]] = m[2].replace(/\*\*/g, '').trim(); });
for (let i = 1; i <= 13; i++) if (!SCRIPT[i]) throw new Error('讲稿缺第 ' + i + ' 页');
let pageNum = 0;
const notes = (s, backup) => { pageNum++; s.addNotes(pageNum <= 13 ? SCRIPT[pageNum] : '备用页要点：' + backup); };
const slide = (sec, i, title, backup) => { const s = pres.addSlide({ masterName: i === null ? '备用页' : '内容页 ' + NAV[i], sectionTitle: sec }); s.addText(title, { placeholder: 'title' }); notes(s, backup); return s; };
// 文字宽度估算（英寸）：汉字 1 em，数字与西文约 0.56 em，空格 0.28 em
const tw = (t, pt) => [...t].reduce((a, c) => a + (/[\u2e80-\uffef]/.test(c) ? 1 : c === ' ' ? 0.28 : 0.56), 0) * pt / 72;
// 图例：小方块加名称，全篇图表共用；dot 为真时画空心圆点。返回下一项的起点
const legend = (s, items, x, y) => { items.forEach(([n, c, isDot]) => {
  if (isDot) s.addShape(R.ellipse, { x, y: y + 0.11, w: 0.18, h: 0.18, fill: { color: WHITE }, line: { color: NAVY, width: 1.5 }, objectName: '图例点' });
  else s.addShape(R.rect, { x, y: y + 0.11, w: 0.18, h: 0.18, fill: { color: c }, objectName: '图例块' });
  const w = tw(n, 20) + 0.1; T(s, n, x + 0.26, y, w + 0.15, 0.4, { fontSize: 20, name: '图例' + n }); x += 0.26 + w + 0.3; }); return x; };
const HAIR = 'C5CEDB';   // 细分隔线
const videos = [];
const video = (s, file, x, y, w, h, name, descr, dur, auto) => {
  s.addMedia({ type: 'video', path: path.join(MED, file + '.mp4'), extn: 'mp4', x, y, w, h, objectName: name, cover: 'data:image/png;base64,' + fs.readFileSync(path.join(MED, file + '_poster.png')).toString('base64') });
  videos.push({ name, descr, dur, auto });
};
const CH = { catAxisLabelFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt', legendFontFace: '+mn-lt', catAxisLabelColor: NAVY, dataLabelColor: NAVY, legendColor: NAVY, catAxisLabelFontSize: 18, dataLabelFontSize: 18, legendFontSize: 20,
  valAxisLabelFontSize: 18, showLegend: false, valAxisHidden: true, valAxisLineShow: false, valAxisMinVal: 0, showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.0', barDir: 'col', barGrouping: 'clustered', catGridLine: { style: 'none' }, valGridLine: { style: 'none' }, chartColors: [GRAY, BLUE, ORANGE] };
const sec = (t) => { pres.addSection({ title: t }); return t; };

// 版心：内容区上沿 Y0（视频页 1.45），下沿 YB；列间 GC、行间 GR
const Y0 = 1.55, YB = 6.75, GC = 0.3, GR = 0.2;
// 取数：页面上的统计数字从 defense_fig_data.json 读出，键名见 BUILD_NOTES_v5.1.md
const FD = JSON.parse(fs.readFileSync(path.join(DIR, 'figs', 'defense_fig_data.json'), 'utf8'));
const pct = (v) => (Number(v) * 100 + 1e-9).toFixed(1), pp = (v) => '+' + (Number(v) * 100 + 1e-9).toFixed(1), pp0 = (v) => '+' + Math.round(Number(v) * 100 + 1e-9);
const K3 = ['plain', 'sym', 'leg'];
const MAIN = K3.map((n) => FD.main.mean[n].map(pct));
if (FD.efficiency.common.k3.at5000[1] !== '3.5' || FD.combos.total !== 2516) throw new Error('数据与页面文字不符');

// ================================================================ 1 封面
{
  const s = pres.addSlide({ masterName: 'Cover', sectionTitle: sec('封面') });
  T(s, '本科毕业论文（设计）答辩', 0.8, 0.95, 6.6, 0.45, { fontSize: 20, color: WHITE, charSpacing: 3, name: '答辩类别' });
  s.addText([{ text: '机器人自适应运动控制', options: { breakLine: true } }, { text: '方法研究与实现' }], { placeholder: 'title' });
  T(s, '轮足机器人多电机失效下的容错行驶控制', 0.8, 3.55, 6.6, 0.5, { fontSize: 24, color: WHITE, name: '副题' });
  s.addText(['答辩人：XXX', '学院专业：XXX', '指导教师：XXX', '日期：XXXX 年 XX 月 XX 日'].map((t, i, a) => ({ text: t, options: { breakLine: i < a.length - 1, paraSpaceAfter: 6 } })), { placeholder: 'body' });
  notes(s);
}
// ================================================================ 2 背景
let SC = sec('研究背景');
{
  const s = slide(SC, 0, '研究背景与问题');
  const x0 = ML, y0 = Y0, w = 7.5, h = pic(s, path.join(MED, 'robot.jpg'), x0, y0, w, '机器人特写', true), k = w / 1960;
  const lab = (t, px, py, lx, ly, bad, lw, anchor) => {
    const X = x0 + px * k, Y = y0 + py * k, LX = x0 + lx * k, LY = y0 + ly * k, c = bad ? RED : NAVY;
    line(s, X, Y, LX, LY, { color: c, w: 1.75, name: t + '引线' }); dot(s, X, Y, 0.12, c, { line: WHITE });
    tbox(s, t, anchor === 'b' ? LX - lw / 2 : LX, anchor === 'b' ? LY - 0.4 : LY - 0.2, lw, 0.4, { fill: bad ? RED : WHITE, color: bad ? WHITE : NAVY, line: bad ? RED : NAVY, fontSize: 18, bold: true, r: 0.1, name: t + '标注' });
  };
  lab('髋电机失效', 662, 330, 600, 145, true, 1.65, 'b'); lab('大腿电机', 1035, 265, 1340, 150, false, 1.3);
  lab('小腿电机失效', 1075, 430, 1340, 335, true, 1.9); lab('轮电机', 1165, 560, 1340, 560, false, 1.05); lab('小腿电机失效', 868, 570, 1340, 800, true, 1.9);
  const cx = x0 + w + GC, cw = ML + CW - cx, ch = (h - 2 * GR) / 3;
  [['16', '个电机'], ['1–4', '个同时失效', '失效：输出力矩突变为零'], [String(FD.combos.total), '种失效组合']].forEach(([n, t, sub], i) => {
    const y = y0 + i * (ch + GR), hh = sub ? 0.84 : ch;
    box(s, cx, y, cw, ch, { name: '卡片' + (i + 1) });
    T(s, n, cx + 0.1, y + (sub ? 0.02 : 0), 2.25, hh, { fontSize: 60, bold: true, color: i ? (i === 2 ? ORANGE : RED) : NAVY, align: 'right', name: '数字' + n });
    T(s, t, cx + 2.55, y + (sub ? 0.02 : 0), cw - 2.5, hh, { fontSize: 22, name: '说明' + (i + 1) });
    if (sub) T(s, sub, cx, y + 0.8, cw, 0.36, { fontSize: 18, align: 'center', name: '失效定义' });
  });
  tbox(s, '研究问题：任意 1–4 个电机突然失效后，机器人仍保持直立并按指令行驶', ML, YB - 0.8, CW, 0.8, { fontSize: 24, bold: true, name: '研究问题' });
}
// ================================================================ 3 研究内容
{
  const s = slide(SC, 0, '研究内容');
  const g = GC, w = (CW - 3 * g) / 4, y = Y0, h = YB - Y0;
  const runs = FD.workload.main_runs_valid, eps = (FD.combos.episodes_per_model / 1e4).toFixed(1);
  [['失效建模与评测', String(FD.combos.total), '种', ['失效组合', '设三个评测集']], ['共享网络设计', '4', '条腿共用', ['同一个腿网络', '观测按本腿视角对齐']],
    ['对照与消融', String(runs), '次独立训练', ['三种网络', '每模型评测 ' + eps + ' 万回合']], ['实现与验证', '2', '个仿真器', ['Isaac Lab 训练', 'MuJoCo 验证']]].forEach(([t, n, u, d], i) => {
    const x = ML + i * (w + g), c = i === 1 ? ORANGE : NAVY;
    box(s, x, y, w, h, { fill: i === 1 ? PALE : TINT, name: '卡片' + (i + 1) });
    dot(s, x + w / 2, y + 1.15, 1.3, NAVY, { name: '图标底' + (i + 1) });
    s.addImage({ path: path.join(FIG, 'icon' + (i + 1) + '.png'), x: x + w / 2 - 0.45, y: y + 0.7, w: 0.9, h: 0.9, altText: t + '图标', objectName: '图标' + (i + 1) });
    T(s, t, x, y + 2.05, w, 0.45, { fontSize: 24, bold: true, align: 'center', name: '标题' + (i + 1) });
    T(s, big(n, u, 60, c, 20), x, y + 2.7, w, 0.95, { align: 'center', name: '数字' + (i + 1) });
    T(s, d.map((q, j) => ({ text: q, options: { breakLine: j === 0, paraSpaceAfter: 5 } })), x, y + 3.8, w, 0.9, { fontSize: 18, align: 'center', name: '说明' + (i + 1) });
    if (i < 3) {   // 箭头压在两张卡片之间的圆片上，圆片两侧各留出半个圆的位置
      dot(s, x + w + g / 2, y + 1.15, 0.46, NAVY, { line: WHITE, name: '箭头底' + (i + 1) });
      s.addShape(R.rightArrow, { x: x + w + g / 2 - 0.12, y: y + 1.15 - 0.11, w: 0.24, h: 0.22, fill: { color: WHITE }, objectName: '箭头' + (i + 1) });
    }
  });
}
// ================================================================ 4 总体框架
SC = sec('研究方法');
{
  const s = slide(SC, 1, '控制系统总体框架');
  const bw = 3.25, bh = 1.3, gap = 1.95, x1 = ML, x2 = ML + bw + gap, y1 = Y0, y2 = Y0 + bh + 0.8, AW = 2.5, BH = 0.95;
  const b = (t, u, x, y, f, c, us) => tbox(s, [{ text: t, options: { fontSize: 24, bold: true, color: c, breakLine: true } }, { text: u, options: { fontSize: us || 20, color: c } }], x, y, bw, bh, { fill: f, name: t });
  b('策略网络', '50 Hz', x1, y1, NAVY, WHITE); b('PD 控制', '200 Hz', x2, y1, NAVY, WHITE);
  b('观测', '机身与关节状态、速度指令', x1, y2, TINT, NAVY, 18); b('机器人', '16 个电机', x2, y2, TINT, NAVY);
  line(s, x1 + bw + 0.08, y1 + bh / 2, x2 - 0.08, y1 + bh / 2, { head: 1, w: AW, name: '箭头指令' }); T(s, '关节与轮速目标', x1 + bw - 0.1, y1 + bh / 2 - 0.44, gap + 0.2, 0.36, { fontSize: 18, align: 'center', name: '指令' });
  line(s, x2 + bw / 2, y1 + bh + 0.08, x2 + bw / 2, y2 - 0.08, { head: 1, w: AW, name: '箭头力矩' }); T(s, '力矩', x2 + bw / 2 + 0.18, y1 + bh + 0.2, 0.8, 0.4, { fontSize: 18, name: '力矩' });
  line(s, x2 - 0.08, y2 + bh / 2, x1 + bw + 0.08, y2 + bh / 2, { head: 1, w: AW, name: '箭头状态' }); T(s, '状态反馈', x1 + bw, y2 + bh / 2 - 0.44, gap, 0.36, { fontSize: 18, align: 'center', name: '反馈' });
  line(s, x1 + bw / 2, y2 - 0.08, x1 + bw / 2, y1 + bh + 0.08, { head: 1, w: AW, name: '箭头观测' });
  const ly = y2 + bh + 0.08, yd = ly + 0.42;     // 红色标签与方框分开；yd 为框图下沿
  tbox(s, '16 位失效标志', x1, ly, bw, 0.42, { fill: RED, fontSize: 18, bold: true, r: 0.1, name: '失效标志' });
  tbox(s, '每回合随机 0–4 个电机失效', x2, ly, bw, 0.42, { fill: RED, fontSize: 18, bold: true, r: 0.1, wrap: false, name: '失效' });   // 文字几乎占满标签宽度：设为不自动换行
  const ix = x2 + bw + GC, iw = ML + CW - ix, ih = pic(s, path.join(MED, 'parallel.jpg'), ix, Y0, iw, '并行仿真俯瞰', true);
  T(s, [{ text: 'Isaac Lab 仿真 · PPO', options: { breakLine: true } }, { text: '4096 个并行环境' }], ix, Y0 + ih, iw, yd - Y0 - ih, { fontSize: 18, align: 'center', name: '图注' });
  if (Y0 + ih > yd - 0.7) throw new Error('第 4 页右图过高');
  tbox(s, '同一策略依据失效标志在线调整动作，无需切换控制器或重新训练', ML, YB - BH, CW, BH, { fontSize: 26, bold: true, name: '结论' });
}
// ================================================================ 5 三种网络
{
  const s = slide(SC, 1, '三种策略网络结构');
  const w = (CW - 2 * GC) / 3, y = Y0, h = 4.4;
  [['策略网络', '一次输出全部指令', '（对照）'], ['策略网络 × 2 次', '原输入与镜像输入的输出取平均', '（对照）'], ['腿网络 × 4 次', '四条腿共用一个网络', '（本文）']].forEach(([net, cap, role], i) => {
    const x = ML + i * (w + GC), c = NET[i][1], cx = x + w / 2;
    box(s, x, y, w, h, { fill: i === 2 ? PALE : TINT, name: NET[i][0] + '卡片' });
    T(s, NET[i][0] + role, x + 0.11, y + 0.18, w, 0.5, { fontSize: 26, bold: true, color: c, align: 'center', name: NET[i][0] });
    const gy = y + 1.25, ny = y + 2.1, oy = y + 3.27;
    const xs = i === 0 ? [cx] : i === 1 ? [cx - 0.75, cx + 0.75] : [0, 1, 2, 3].map((j) => cx + (j - 1.5) * 0.84);
    xs.forEach((gx, j) => {
      const legs = i === 2 ? [0, 1, 2, 3].map((q) => (q === j ? ORANGE : GRAY)) : i === 1 && j === 1 ? [BLUE, BLUE, BLUE, BLUE] : [NAVY, NAVY, NAVY, NAVY];
      glyph(s, gx, gy, i === 2 ? 0.72 : 0.8, legs, NET[i][0] + '输入' + (j + 1), i === 1 && j === 1 ? BLUE : NAVY);
      line(s, gx, gy + 0.4, gx, ny - 0.04, { head: 1, w: 2.5, name: NET[i][0] + '入箭头' + (j + 1) });
      line(s, gx, ny + 0.64, gx, oy - 0.17, { head: 1, w: 2.5, name: NET[i][0] + '出箭头' + (j + 1) });
    });
    tbox(s, net, x + 0.2, ny, w - 0.4, 0.6, { fill: c, fontSize: 22, bold: true, r: 0.1, name: NET[i][0] + '网络框' });
    if (i === 2) xs.forEach((gx) => [0, 1, 2, 3].forEach((q) => dot(s, gx + (q - 1.5) * 0.18, oy, 0.145, ORANGE, { name: '输出' })));
    else for (let q = 0; q < 16; q++) dot(s, cx + (q - 7.5) * 0.205, oy, 0.145, c, { name: '输出' });
    T(s, cap, x, y + 3.65, w, 0.5, { fontSize: 18, align: 'center', name: NET[i][0] + '说明' });
  });
  tbox(s, '参数量均约 20 万，训练算法、奖励函数与失效采样相同', ML, YB - 0.6, CW, 0.6, { fontSize: 22, bold: true, name: '相同条件' });
}
// ================================================================ 6 观测对齐
{
  const s = slide(SC, 1, '观测对齐：将输入重排至本腿视角');
  const c = 0.235, gg = 0.13, X = [3.55, 8.4], Y = [2.75, 4.3], SW = 16 * c + 3 * gg;
  [0, 2].forEach((n, q) => {
    T(s, NET[n][0] + '输入', X[q], 1.55, SW, 0.45, { fontSize: 24, bold: true, color: NET[n][1], align: 'center', name: NET[n][0] });
    ['髋', '大腿', '小腿', '车轮'].forEach((t, j) => T(s, t, X[q] + j * (4 * c + gg) - 0.05, 2.2, 4 * c + 0.1, 0.4, { fontSize: 18, align: 'center', bold: j === 2, name: t }));
  });
  [['左前小腿失效', 0], ['右后小腿失效', 3]].forEach(([t, leg], r) => {
    const y = Y[r];
    glyph(s, 1.05, y + 0.24, 0.95, [0, 1, 2, 3].map((i) => (i === leg ? RED : GRAY)), t);
    T(s, t, 1.65, y, 2.0, 0.48, { fontSize: 20, bold: true, name: t });
    [0, 1].forEach((q) => { for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) {
      const bad = j === 2 && i === (q ? 0 : leg), own = q === 1 && i === 0;
      s.addShape(R.rect, { x: X[q] + j * (4 * c + gg) + i * c, y, w: c, h: 0.48, fill: { color: bad ? RED : own ? PALE : TINT }, line: { color: own ? ORANGE : GRAY, width: 1 }, objectName: '格' });
    } });
  });
  const mid = (q, i) => X[q] + 2 * (4 * c + gg) + i * c + c / 2;
  line(s, mid(0, 0), Y[0] + 0.55, mid(0, 3), Y[1] - 0.07, { color: RED, dash: 'dash', name: '错位线' });
  line(s, mid(1, 0), Y[0] + 0.55, mid(1, 0), Y[1] - 0.07, { color: RED, dash: 'dash', name: '对齐线' });
  T(s, '位置不同', X[0] + 0.3, 3.5, 1.6, 0.5, { fontSize: 24, bold: true, color: GRAY, align: 'center', name: '位置不同' });
  T(s, '位置相同', X[1] + 0.3, 3.5, 1.6, 0.5, { fontSize: 24, bold: true, color: ORANGE, align: 'center', name: '位置相同' });
  T(s, '四条腿顺序固定', X[0], 4.92, SW, 0.4, { fontSize: 18, color: SUB, align: 'center', name: '整机排列' });
  T(s, '本腿始终在首位', X[1], 4.92, SW, 0.4, { fontSize: 18, color: SUB, align: 'center', name: '共享排列' });
  tbox(s, '一条腿学到的应对方式，可复用于其余三条腿', ML, YB - 0.95, CW, 0.95, { fontSize: 28, bold: true, name: '结论' });
}
// ================================================================ 7 主结果
SC = sec('实验结果');
{
  const s = slide(SC, 2, '电机失效时共享网络成功率均为最高');
  const lb = ['无失效', '失效 1 个', '失效 2 个', '失效 3 个', '失效 4 个'], kw = 2.83, kx = ML + CW - kw, gw = kx - GC - ML;
  T(s, '行驶成功率 / %', ML, Y0 - 0.05, 2.3, 0.4, { fontSize: 20, name: '纵轴名' }); legend(s, NET, ML + 2.75, Y0 - 0.05);
  s.addChart(pres.charts.BAR, NET.map(([n], i) => ({ name: n, labels: lb, values: MAIN[i].map(Number) })), { ...CH, x: ML, y: 1.95, w: gw, h: 4.05, layout: { x: 0.004, y: 0.02, w: 0.992, h: 0.84 }, barGapWidthPct: 28, valAxisMaxVal: 105, altText: '三种网络在失效 0–4 个电机时的行驶成功率', objectName: '主结果图' });
  T(s, '行驶成功：全程直立，且失效后平均速度不低于指令速度的一半', ML, 6.05, gw, 0.35, { fontSize: 18, color: SUB, name: '指标定义' });
  T(s, '训练 10000 次迭代；' + FD.combos.dev_total + ' 类失效组合；各次独立训练的均值', ML, 6.4, gw, 0.35, { fontSize: 18, color: SUB, name: '评测条件' });
  const V = FD.relative.vs_sym, ratio = Math.round(Number(FD.relative.vs_plain.k4.ratio));
  let y = Y0;
  [[2, pp0(V.k2.diff)], [3, pp0(V.k3.diff)], [4, pp0(V.k4.diff), '为整机网络的 ' + ratio + ' 倍']].forEach(([k, n, extra], i) => {
    const hh = extra ? 1.8 : 1.5; box(s, kx, y, kw, hh, { fill: PALE, name: '卡片' + (i + 1) });
    T(s, '失效 ' + k + ' 个电机', kx, y + 0.12, kw, 0.3, { fontSize: 18, bold: true, align: 'center', name: '条件' + (i + 1) });
    T(s, '较对称网络', kx, y + 0.42, kw, 0.3, { fontSize: 18, align: 'center', name: '对象' + (i + 1) });
    T(s, big(n, '个百分点', 54, ORANGE, 18), kx, y + 0.7, kw, 0.74, { align: 'center', name: '数字' + (i + 1) });
    if (extra) T(s, extra, kx, y + 1.42, kw, 0.3, { fontSize: 18, align: 'center', name: '倍数' });
    y += hh + GR;
  });
}
// ================================================================ 8、9 视频（进页自动播放并循环）
const VH = CW * 608 / 1920, PX = (i) => ML + i * CW * 650 / 1920, PWD = CW * 620 / 1920;
const demo = (s) => tbox(s, '示例回合', 11.33, 0.77, 1.4, 0.42, { fill: TINT, color: NAVY, fontSize: 18, r: 0.1, name: '示例回合' });
{
  const s = slide(SC, 2, '失效 3 个电机：共享网络继续行驶');
  demo(s); video(s, 'k3', ML, 1.45, CW, VH, 'V1视频', '示例回合视频：失效 3 个电机，整机、对称、共享网络', 14000, true);
  ['0.34', '0.17', '0.87'].forEach((v, i) => {
    const c = NET[i][1];
    T(s, big(v, 'm/s', 60, c), PX(i), 5.36, PWD, 0.92, { align: 'center', name: '速度' + (i + 1) });
    box(s, PX(i), 6.3, PWD, 0.16, { r: 0.08, name: '速度底条' + (i + 1) }); box(s, PX(i), 6.3, PWD * v / 1.02, 0.16, { fill: c, r: 0.08, name: '速度条' + (i + 1) });
    line(s, PX(i) + PWD / 2, 6.24, PX(i) + PWD / 2, 6.52, { w: 1.5, name: '达标线' + (i + 1) });
  });
  T(s, '失效后平均速度（满格为指令速度 1.02 m/s，竖线为达标线）', ML + 0.08, 6.5, CW, 0.36, { fontSize: 18, align: 'center', color: SUB, name: '速度说明' });
}
{
  const s = slide(SC, 2, '失效 4 个电机：仅共享网络保持行驶');
  demo(s); video(s, 'k4', ML, 1.45, CW, VH, 'V6视频', '示例回合视频：失效 4 个电机，整机、对称、共享网络', 14000, true);
  K3.forEach((n, i) => {
    const c = NET[i][1], y = 5.42, h = 1.33, x = PX(i), px = 0.26, v = pct(FD.examples.k4.rate[n]), m = MAIN[i][4];
    box(s, x, y, PWD, h, { fill: i === 2 ? PALE : TINT, name: '卡片' + (i + 1) });
    T(s, [{ text: '该失效组合', options: { breakLine: true } }, { text: '行驶成功率' }], x + px, y + 0.1, 1.5, 0.72, { fontSize: 18, name: '说明甲' + (i + 1) });
    T(s, [{ text: v, options: { fontSize: 54, bold: true, color: c } }, { text: '%', options: { fontSize: 24, bold: true, color: c } }], x + 1.6, y + 0.1, PWD - 1.6 - px, 0.72, { align: 'right', name: '该组合成功率' + (i + 1) });
    line(s, x + px, y + 0.86, x + PWD - px, y + 0.86, { color: HAIR, w: 1, name: '分隔线' + (i + 1) });
    T(s, '失效 4 个电机总体', x + px, y + 0.89, 2.4, 0.36, { fontSize: 18, color: SUB, name: '说明乙' + (i + 1) });
    T(s, m + '%', x + 2.5, y + 0.89, PWD - 2.5 - px, 0.36, { fontSize: 22, bold: true, color: SUB, align: 'right', name: '总体成功率' + (i + 1) });
  });
}
// ================================================================ 10 训练效率
{
  const E = FD.efficiency.common, lo = Math.min(...[1, 2, 3, 4].map((k) => +E['k' + k].at5000[1])).toFixed(1), hi = Math.max(...[1, 2, 3, 4].map((k) => +E['k' + k].at5000[1])).toFixed(1);
  const s = slide(SC, 2, '达到同等成功率，对称网络约需 ' + E.k3.at5000[1] + ' 倍训练迭代');
  pic(s, path.join(FIG, 'curve.png'), ML - 0.09, Y0, 7.75, '训练曲线');
  const rx = 8.6, rw = ML + CW - rx;
  T(s, big(E.k3.at5000[1], '倍', 88, ORANGE, 36), rx - 0.04, Y0 - 0.05, rw, 1.35, { align: 'left', name: '3.5倍' });
  T(s, ['达到同一成功率所需', '训练迭代次数之比', '对称网络 / 共享网络'].map((t, i) => ({ text: t, options: { breakLine: i < 2 } })), rx, 2.95, rw, 1.25, { fontSize: 22, valign: 'top', name: '说明' });
  T(s, [{ text: '失效 1–4 个电机：', options: { fontSize: 20 } }, { text: lo + '–' + hi + ' 倍', options: { fontSize: 20, bold: true } }], rx, 4.3, rw, 0.5, { name: '范围' });
  box(s, rx, 5.2, rw, YB - 5.2, { fill: PALE, name: '卡片' });
  T(s, [{ text: '共享网络 ', options: { fontSize: 20 } }, { text: '1 万次', options: { fontSize: 28, bold: true, color: ORANGE, breakLine: true } },
    { text: '≈ 对称网络 ', options: { fontSize: 20 } }, { text: '2.35 万次', options: { fontSize: 28, bold: true, color: BLUE } }], rx, 5.2, rw, YB - 5.2, { align: 'center', name: '等效' });
}
// ================================================================ 11 多种条件
{
  const s = slide(SC, 2, '泛化性与鲁棒性验证：三种条件下结论一致');
  const w = (CW - 2 * GC) / 3, y = Y0, h = 4.75, TS = FD.test_set, det = FD.detector.detected, rate = Math.min(...det.map((r) => r[2])) / Math.max(...det.map((r) => r[2]));
  if (!(rate > 0.999)) throw new Error('检出率');
  [['测试集：未用于方法选择', pp0(TS.compare.k2.diff), pp0(TS.compare.k3.diff)], ['MuJoCo：未重新训练', pp0(FD.mujoco.diff.k2), pp0(FD.mujoco.diff.k3)], ['在线检测失效电机', pp0(FD.flag_checks.detector.k2.diff), pp0(FD.flag_checks.detector.k3.diff)]].forEach(([t, a, b], i) => {
    const x = ML + i * (w + GC); box(s, x, y, w, h, { name: '卡片' + (i + 1) });
    T(s, t, x, y + 0.14, w, 0.5, { fontSize: 22, bold: true, align: 'center', name: '条件' + (i + 1) });
    [a, b].forEach((n, j) => { const yy = y + 2.93 + j * 0.86;
      T(s, '失效 ' + (j + 2) + ' 个', x + 0.2, yy, 1.5, 0.85, { fontSize: 20, name: '个数' }); T(s, n, x + 1.25, yy, w - 1.45, 0.85, { fontSize: 60, bold: true, color: ORANGE, align: 'right', name: '提升' + n }); });
    const vy = y + 0.72, vh = 2.15;
    if (i === 0) s.addChart(pres.charts.BAR, NET.map(([n], q) => ({ name: n, labels: ['失效 2 个', '失效 3 个'], values: [+pct(TS.nets[K3[q]].mean.k2), +pct(TS.nets[K3[q]].mean.k3)] })), { ...CH, x, y: vy, w, h: vh, layout: { x: 0.02, y: 0.02, w: 0.96, h: 0.74 }, barGapWidthPct: 30, valAxisMaxVal: 96, altText: '测试集行驶成功率', objectName: '测试集图' });
    if (i === 1) { const vw = vh * 1024 / 612; video(s, 'mujoco', x + (w - vw) / 2, vy, vw, vh, 'MuJoCo视频', 'MuJoCo 中共享网络失效 3 个电机的行驶画面', 11000, true); }
    if (i === 2) {
      const num = (n, u) => [{ text: n, options: { fontSize: 44, bold: true, color: NAVY } }, ...(u ? [{ text: ' ' + u, options: { fontSize: 24, bold: true, color: NAVY } }] : [])];
      T(s, '检出率', x + 0.2, vy + 0.08, 1.3, 0.9, { fontSize: 20, name: '检出率名' }); T(s, num('> 99.9%'), x + 0.9, vy + 0.08, w - 1.1, 0.9, { align: 'right', name: '检出率' });
      line(s, x + 0.2, vy + 1.075, x + w - 0.2, vy + 1.075, { color: HAIR, w: 1, name: '分隔线' });
      T(s, [{ text: '检出延迟', options: { breakLine: true } }, { text: '中位数' }], x + 0.2, vy + 1.17, 1.5, 0.9, { fontSize: 20, name: '延迟名' }); T(s, num(FD.detector.delay_median_s[0], 's'), x + 1.3, vy + 1.17, w - 1.5, 0.9, { align: 'right', name: '延迟' });
    }
  });
  T(s, '共享网络较对称网络的成功率提升（个百分点）', ML + 0.08, y + h + 0.1, CW, YB - y - h - 0.1, { fontSize: 18, color: SUB, align: 'center', name: '说明' });
}
// ================================================================ 12 总结与展望
SC = sec('总结展望');
{
  const s = slide(SC, 3, '总结与展望');
  const y0 = Y0, hh = YB - Y0, rh = hh / 3, lw = 7.75, rx = ML + lw + GC, rw = ML + CW - rx;
  [[String(FD.combos.total), '种', '建模与评测', ['建立多电机失效仿真模型', '与分层评测方法']], [pp0(FD.relative.vs_sym.k3.diff), '个百分点', '容错能力', ['失效 3 个电机时成功率高于对称网络', '测试集与 MuJoCo 中结论一致']],
    [FD.efficiency.common.k3.at5000[1], '倍', '训练效率', ['对称网络达到同等成功率', '所需的训练迭代']]].forEach(([n, u, a, b], i) => {
    const y = y0 + i * rh;
    if (i) line(s, ML, y, ML + lw, y, { color: HAIR, w: 1, name: '分隔线' + i });
    T(s, big(n, u, 60, ORANGE, 20), ML + 0.1, y, 3.0, rh, { name: '数字' + (i + 1) });
    T(s, [{ text: a, options: { fontSize: 24, bold: true, breakLine: true, paraSpaceAfter: 6 } }, ...b.map((q, j) => ({ text: q, options: { fontSize: 20, breakLine: j === 0 } }))], ML + 3.05, y, lw - 3.05 + 0.15, rh, { name: '结论' + (i + 1) });
  });
  box(s, rx, y0, rw, hh, { fill: NAVY, name: '展望底' });
  T(s, '展望', rx + 0.35, y0 + 0.5, 3.2, 0.6, { fontSize: 28, bold: true, color: WHITE, name: '展望' });
  [['实机验证', '标定参数并实机测试'], ['检测与控制结合', '检测结果参与训练']].forEach(([a, b], i) => {
    const y = y0 + 1.7 + i * 1.7; tbox(s, String(i + 1), rx + 0.35, y, 0.55, 0.55, { fill: ORANGE, fontSize: 22, bold: true, r: 0.27, name: '序号' + (i + 1) });
    T(s, a, rx + 1.08, y, 2.8, 0.55, { fontSize: 24, bold: true, color: WHITE, name: '展望' + (i + 1) }); T(s, b, rx + 1.08, y + 0.65, 2.8, 0.45, { fontSize: 20, color: WHITE, name: '展望说明' + (i + 1) });
  });
}
// ================================================================ 13 致谢
{
  const s = pres.addSlide({ masterName: 'Thanks', sectionTitle: sec('致谢') });
  s.addText('致谢', { placeholder: 'title' });
  s.addText([{ text: '感谢各位老师的指导与评阅', options: { breakLine: true, paraSpaceAfter: 12 } }, { text: '敬请批评指正' }], { placeholder: 'body' });
  notes(s);
}
// ================================================================ 备用
SC = sec('备用');
const cell = (t, o = {}) => ({ text: t, options: { align: 'center', valign: 'middle', color: NAVY, fontSize: 20, border: [{ type: 'none' }, { type: 'none' }, { type: 'solid', pt: 1, color: 'D5DCE6' }, { type: 'none' }], ...o } });
const hcell = (t, c) => cell(t, { bold: true, color: WHITE, fill: { color: c || NAVY } });
{
  const s = slide(SC, null, '逐类比较与各次独立训练结果', '失效 1–4 个电机时，共享网络各次独立训练的结果与逐类比较。');
  T(s, '行驶成功率 / %', ML, Y0 - 0.05, 2.3, 0.4, { fontSize: 20, name: '纵轴名' }); legend(s, [...NET, ['各次独立训练', null, true]], ML + 2.75, Y0 - 0.05);
  pic(s, path.join(FIG, 'strip.png'), ML, 2.0, CW, '各次独立训练的行驶成功率');
  const P = FD.per_class.by_k.all;
  [[P.gt_sym, '类高于对称网络'], [P.gt_plain, '类高于整机网络']].forEach(([n, t], i) => {
    const w = (CW - GC) / 2, x = ML + i * (w + GC); box(s, x, YB - 1.15, w, 1.15, { fill: PALE, name: '卡片' + (i + 1) });
    T(s, [{ text: String(n), options: { fontSize: 48, bold: true, color: ORANGE } }, { text: ' / ' + P.n + ' ' + t, options: { fontSize: 22 } }], x, YB - 1.15, w, 1.15, { align: 'center', name: '逐类' + (i + 1) });
  });
}
{
  const s = slide(SC, null, '失效标志的检测与敏感性', '失效标志存在延迟、误报或由检测器给出时，共享网络均高于两种对照网络。');
  const M = FD.flag_means, rows = [['真实标志', 'd0'], ['检测器闭环', 'detector'], ['延迟 0.20 s', 'd020'], ['存在误报', 'false_alarm']].map(([t, k]) => [t, ...['k2', 'k3'].flatMap((q) => K3.map((n) => pct(M[k][q][n])))]);
  const top = [cell('行驶成功率 / %', { bold: true, rowspan: 2, color: WHITE, fill: { color: NAVY } }), cell('失效 2 个电机', { bold: true, colspan: 3, color: WHITE, fill: { color: NAVY } }), cell('失效 3 个电机', { bold: true, colspan: 3, color: WHITE, fill: { color: NAVY } })];
  const sub = [0, 1].flatMap(() => NET.map(([n, c]) => hcell(n, c)));
  s.addTable([top, sub, ...rows.map((r) => r.map((v, j) => cell(v, { fontSize: 22, bold: j === 0 || j % 3 === 0, color: j && j % 3 === 0 ? ORANGE : NAVY, fill: j && j % 3 === 0 ? { color: PALE } : undefined })))], { x: ML, y: Y0, w: CW, colW: [2.65, 1.58, 1.58, 1.58, 1.58, 1.58, 1.58], rowH: [0.65, 0.65, 0.95, 0.95, 0.95, 0.95], objectName: '标志表' });
}
{
  const s = slide(SC, null, '统一输入对照与结构消融', '对称网络统一输入后仍低于共享网络；去掉前后换位后共享网络成功率下降。');
  const lb = ['失效 2 个电机', '失效 3 个电机'], F = FD.fair.nets, N = [['对称网络', BLUE, F.sym], ['对称网络（统一输入）', 'A9C1DB', F.fair], ['共享网络（无前后换位）', 'EDB98A', FD.ablation.nets.fix], ['共享网络', ORANGE, F.leg]];
  T(s, '行驶成功率 / %', ML, Y0 - 0.05, 2.3, 0.4, { fontSize: 20, name: '纵轴名' }); legend(s, N.map(([n, c]) => [n, c]), ML, 2.0);
  s.addChart(pres.charts.BAR, N.map(([n, , d]) => ({ name: n, labels: lb, values: [+pct(d.mean.k2), +pct(d.mean.k3)] })), { ...CH, x: ML, y: 2.45, w: CW, h: YB - 2.45, layout: { x: 0.004, y: 0.02, w: 0.992, h: 0.84 }, barGapWidthPct: 50, valAxisMaxVal: 90, chartColors: [S.accent2, 'A9C1DB', 'EDB98A', S.accent1].map(String), altText: '统一输入对照与结构消融', objectName: '消融图' });
}
{
  const s = slide(SC, null, '训练设置与奖励函数', 'PPO 训练设置与 11 项奖励权重，三种网络相同。');
  const sup = (a, b) => [{ text: a, options: { breakLine: false } }, { text: b, options: { superscript: true } }];
  const L = [['并行环境', '4096'], ['每次采集步数', '24'], ['周期 × 小批量', '5 × 4'], ['初始学习率', sup('1×10', '−3')], ['折扣因子 γ', '0.99'], ['GAE 参数 λ', '0.95'], ['裁剪系数 ε', '0.2'], ['熵系数', '0.01'], ['迭代次数', '10000']];
  const Q = [['水平线速度跟随', '+1.0'], ['偏航角速度跟随', '+0.5'], ['竖直速度惩罚', '−2.0'], ['横滚与俯仰角速度惩罚', '−0.05'], ['机身倾斜惩罚', '−0.1'], ['关节力矩惩罚', sup('−1×10', '−5')], ['关节加速度惩罚', sup('−2.5×10', '−7')], ['动作变化率惩罚', '−0.01'], ['关节位置越限惩罚', '−10'], ['机身高度偏离惩罚', '−30'], ['不期望接触惩罚', '−1']];
  const RH = (YB - Y0 - 0.5) / Q.length;   // 两张表行高相同，横线对齐
  const tb = (rows, x, w, cw, hd, name) => s.addTable([hd.map((t, j) => cell(t, { bold: true, color: WHITE, fill: { color: NAVY }, align: j ? 'center' : 'left' })), ...rows.map((r) => r.map((v, j) => cell(v, { fontSize: 18, align: j ? 'center' : 'left' })))], { x, y: Y0, w, colW: cw, rowH: [0.5, ...rows.map(() => RH)], margin: [0.02, 0.1, 0.02, 0.15], objectName: name });
  tb(L, ML, 4.9, [3.0, 1.9], ['训练设置', '取值'], '训练设置表'); tb(Q, ML + 4.9 + GC, CW - 4.9 - GC, [CW - 4.9 - GC - 2.0, 2.0], ['奖励项', '权重'], '奖励表');
  tbox(s, '三种网络的设置与奖励函数相同', ML, YB - 0.62, 4.9, 0.62, { fill: TINT, color: NAVY, fontSize: 20, bold: true, name: '相同条件' });
}

// ================================================================ 写文件与后处理
(async () => {
  await pres.writeFile({ fileName: OUT });
  const { applyTheme } = require(path.join(process.env.PPTX_SKILL, 'scripts', 'apply_theme.js'));
  await applyTheme(OUT, THEME);
  const JSZip = require(require.resolve('jszip', { paths: [require.resolve('pptxgenjs')] }));
  const zip = await JSZip.loadAsync(fs.readFileSync(OUT));
  let th = await zip.file('ppt/theme/theme1.xml').async('string');
  th = th.replace(/<a:ea typeface="[^"]*"\/>/g, `<a:ea typeface="${EA}"/>`).replace(/<a:font script="Hans" typeface="[^"]*"\/>/g, `<a:font script="Hans" typeface="${EA}"/>`);
  zip.file('ppt/theme/theme1.xml', th);
  let done = 0;
  for (const f of Object.keys(zip.files).filter((n) => /^ppt\/slides\/slide\d+\.xml$/.test(n))) {
    let x = await zip.file(f).async('string');
    // 圆角图框：名称以“圆角”开头的图片，以及视频
    x = x.replace(/<p:pic>.*?<\/p:pic>/gs, (p) => (/ name="(圆角|MuJoCo视频)/.test(p) ? p.replace(/<a:prstGeom prst="rect">\s*<a:avLst\/>\s*<\/a:prstGeom>/, '<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val 4500"/></a:avLst></a:prstGeom>') : p));
    for (const v of videos.filter((q) => x.includes(`name="${q.name}"`))) {
      const ID = 901 + videos.indexOf(v);   // pptxgenjs 的视频编号会与其他对象重复，换成唯一编号
      x = x.replace(new RegExp(`<p:cNvPr id="\\d+" name="${v.name}"[^>]*>`), (m) => `<p:cNvPr id="${ID}" name="${v.name}" descr="${v.descr}"${m.endsWith('/>') ? '/>' : '>'}`);
      const tgt = `<p:tgtEl><p:spTgt spid="${ID}"/></p:tgtEl>`;
      const begin = v.auto ? '<p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>' : '<p:cond delay="indefinite"/>';
      const t = `<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst><p:par><p:cTn id="3" fill="hold"><p:stCondLst>${begin}</p:stCondLst><p:childTnLst><p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="5" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="${v.auto ? 'afterEffect' : 'clickEffect'}"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="6" dur="${v.dur}" fill="hold"/>${tgt}</p:cBhvr></p:cmd></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq><p:video><p:cMediaNode vol="80000"${v.auto ? ' mute="1"' : ''}><p:cTn id="7" ${v.auto ? 'repeatCount="indefinite" ' : ''}fill="hold" display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn>${tgt}</p:cMediaNode></p:video></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>`;
      if (x.includes('<p:timing>')) throw new Error('重复的时间线');
      x = x.replace('</p:sld>', t + '</p:sld>'); done++;
    }
    zip.file(f, x);
  }
  if (done !== videos.length) throw new Error('视频时间线数量不符');
  for (const n of Object.keys(zip.files)) if (zip.files[n].dir) delete zip.files[n];
  fs.writeFileSync(OUT, await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));
  console.log(OUT, (fs.statSync(OUT).size / 1e6).toFixed(1) + ' MB', '视频', done);
})().catch((e) => { console.error(e); process.exit(1); });
