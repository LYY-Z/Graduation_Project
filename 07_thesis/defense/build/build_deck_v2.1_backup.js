// 答辩 PPT 第 2 版的生成脚本（依据 ../DESIGN_v2.md 与 ../REVIEW_v1.md）。
// 用法：  NODE_PATH=<装有 pptxgenjs 的 node_modules>  PPTX_SKILL=<pptx 技能目录>  node build_deck_v2.js
// 选项：  PAGES=9      把系统页并入网络页，做 9 页版（默认 10 页）
//         OUT_NAME=…   输出文件名（默认 答辩PPT_v2.pptx；9 页版默认 答辩PPT_v2_9页.pptx，且不改写 讲稿.md）
// 素材：  ../../media/isaac/ 下有下列文件时自动换用带画面的版面，没有时整块不出现、版面自适应：
//         S1_cover.png（封面右半幅）、S2_robot.png（第 2 页）、S3_parallel.png（第 3 页）、
//         V1_poster.png（第 6 页三联静帧）＋ ../figs/v2/P6_speed.png（由 D1_*.csv 画出）、S4_final.png（总结页）
// 图：    ../figs/v2/*.png（由 ../figs/make_defense_figs_v2.py 生成，按页面上的实际大小出图）
// 数字：  全部取自 ../figs/defense_fig_data.json（由 ../figs/read_readout.py 从 LATEST.txt 所指读数目录生成）
const pptxgen = require('pptxgenjs');
const path = require('path');
const fs = require('fs');

const HERE = __dirname;
const OUT_DIR = path.join(HERE, '..');
const FIG = path.join(HERE, '..', 'figs', 'v2');
const MEDIA = path.join(FIG, 'media');   // 由 figs/prep_media_v2.py 从 07_thesis/media/isaac/defense_v2/ 裁切压缩而来
const NINE = process.env.PAGES === '9';
const OUT = path.join(OUT_DIR, process.env.OUT_NAME || (NINE ? '答辩PPT_v2.1_9页.pptx' : '答辩PPT_v2.1.pptx'));
const FD = JSON.parse(fs.readFileSync(path.join(HERE, '..', 'figs', 'defense_fig_data.json'), 'utf8'));
const has = (f) => fs.existsSync(path.join(MEDIA, f));
const A = { S1: has('S1_cover.jpg'), S2: has('S2_robot.jpg'), S3: has('S3_parallel.jpg'), S4: has('S4_final.jpg'),
  V1: has('V1_poster.jpg') && has('V1_means.json') && fs.existsSync(path.join(FIG, 'P6_speed.png')),
  V2: has('V2_last.jpg'), V3: has('V3_t52.jpg') && has('V3_last.jpg'), V4: has('V4_last.jpg') };
const VM = A.V1 ? JSON.parse(fs.readFileSync(path.join(MEDIA, 'V1_means.json'), 'utf8')) : null;
// 录像回合的事实（取自 07_thesis/media/README.md 第 3 节；页面与备注里的相关数字只在这里写一次）
const CLIP = {
  motors: '左前腿髋、左前腿小腿、左后腿小腿', rate: [0.30, 0.36, 0.55],       // 所用模型在该类 100 个回合的行驶成功率（整机、对称、共享）
  n_class: 100, n_vx: 32, n_target: 4, n_all_ok: 12, n_all_fall: 5, n_opp: 3,   // 前进速度指令不低于 0.5 m/s 的 32 个配对回合里的结局计数
  seeds: '整机网络种子 2、对称网络种子 4、共享网络种子 4', env: 2374,
  v2: { env: 934 },
  v4: { motors: '左前腿髋、左前腿大腿', n_vx: 23, n_all_ok: 18, rate: [0.66, 0.75, 0.85], env: 206 },
  v3: { motors: '左后腿髋、左前腿大腿、右前腿大腿、右前腿轮', n: 85, fall: 61, ok: 18, slow: 6, rate: 0.25, t_fall: 7.2, env: 232 },
};

// ---------------------------------------------------------------- 主题
const FONT = 'Microsoft YaHei';
const THEME = {
  name: 'Defense2', headFontFace: FONT, bodyFontFace: FONT,
  colors: {
    dk1: '1A1A1A', lt1: 'FFFFFF', dk2: '5C6570', lt2: 'F3F4F6',
    accent1: 'D9731A', accent2: '1B4965', accent3: 'A9AEB5', accent4: '7A4E9E', accent5: 'B03A2E', accent6: 'D5D9DE',
    hlink: '1B4965', folHlink: '7A4E9E',
  },
};
const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE'; // 13.333 x 7.5 in
pres.theme = { headFontFace: FONT, bodyFontFace: FONT };
pres.title = '机器人自适应运动控制方法研究与实现';
pres.author = ''; pres.company = '';
const S = pres.SchemeColor;
const INK = S.text1, GRAY = S.text2, ORANGE = S.accent1, RED = S.accent5;
const HEX = THEME.colors, WEAK = '8A9199';
const NETC = { plain: S.accent3, sym: S.accent2, leg: S.accent1 };
const NAME = { plain: '整机网络', sym: '对称网络', leg: '共享网络' };

// ---------------------------------------------------------------- 版面常量（英寸）：DESIGN_v2 第 2.1 节
const W = 13.333, H = 7.5;
const ML = 0.65, CW = W - 2 * ML;        // 版心宽 12.03
const TY = 0.42;                         // 标题区顶
const B1 = 1.45, B2 = 1.95;              // 主体区顶：标题一行 / 两行
const BB = 6.72;                         // 主体区底
const CY = 6.8;                          // 图注
const cm = (v) => v / 2.54;
const N_MAIN = NINE ? 9 : 10;

pres.defineSlideMaster({
  title: 'COVER', background: { color: 'FFFFFF' },
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: ML, y: 2.0, w: 6.85, h: 1.5, fontSize: 40, bold: false, color: INK, align: 'left', valign: 'top', margin: 0, lang: 'zh-CN' }, text: '' } }],
});
pres.defineSlideMaster({
  title: 'CONTENT', background: { color: 'FFFFFF' },
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: ML, y: TY, w: CW, h: 0.6, fontSize: 30, bold: false, color: INK, align: 'left', valign: 'top', margin: 0, lang: 'zh-CN' }, text: '' } }],
});

// ---------------------------------------------------------------- 元件
const scripts = []; // [页码, 小标题, 秒数, 讲稿, 备注]
function runs(text, base = {}) {          // <k> 写成 Times New Roman 斜体的 k
  if (Array.isArray(text)) return text;
  const parts = String(text).split('<k>');
  const out = [];
  parts.forEach((p, i) => {
    if (p) out.push({ text: p, options: { ...base } });
    if (i < parts.length - 1) out.push({ text: 'k', options: { ...base, italic: true, fontFace: 'Times New Roman' } });
  });
  return out;
}
function txt(s, text, o) {
  const { x, y, w, h, fontSize = 18, color = INK, align = 'left', valign = 'top', name, ...rest } = o;
  s.addText(runs(text), { x, y, w, h, fontSize, color, align, valign, margin: 0, isTextBox: true, lang: 'zh-CN', objectName: name, ...rest });
}
function img(s, file, x, y, w, h, name, extra = {}) {
  if (!fs.existsSync(file)) throw new Error('缺图：' + file);
  s.addImage({ path: file, x, y, w, h, objectName: name, altText: name, ...extra });
}
function fig(s, name, x, y, wcm, hcm) { img(s, path.join(FIG, name + '.png'), x, y, cm(wcm), cm(hcm), name); }
const media = (s, f, x, y, w, h, name) => img(s, path.join(MEDIA, f), x, y, w, h, name);   // 图已按页面上的宽高比裁好
const cap = (s, text) => txt(s, text, { x: ML, y: CY, w: CW - 1.2, h: 0.26, fontSize: 14, color: GRAY, valign: 'middle', name: '图注' });
const sub = (s, text, y) => txt(s, text, { x: ML, y, w: CW, h: 0.3, fontSize: 18, color: GRAY, valign: 'middle', name: '补充行' });
function sw(s, net, x, y, size = 0.2) { s.addShape(pres.shapes.RECTANGLE, { x, y, w: size, h: size, fill: { color: NETC[net] }, line: { type: 'none' }, objectName: '色块-' + net }); }
// 标题占几行：30 磅时版心一行约 28.8 个汉字宽
const width = (t) => [...t].reduce((a, c) => a + (/[\u2e80-\uffef]/.test(c) ? 1 : (c === ' ' ? 0.3 : 0.56)), 0);
const lines = (t) => (t.includes('\n') || width(t) > 28.0 ? 2 : 1);

let pageNo = 0;
function newSlide(ttl) {                   // 正式页
  const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: '正式页' });
  pageNo += 1;
  s.addText(runs(ttl), { placeholder: 'title', lang: 'zh-CN' });
  txt(s, pageNo + ' / ' + N_MAIN, { x: W - ML - 1.2, y: CY, w: 1.2, h: 0.26, fontSize: 12, color: WEAK, align: 'right', valign: 'middle', name: '页码' });
  s._by = lines(ttl) === 2 ? B2 : B1;
  s._p = String(pageNo);
  return s;
}
// 三线表
function table3(s, rows, o) {
  const { x, y, colW, fontSize = 16, rowH = 0.42, header = true, align = [], name, firstColGray = false } = o;
  const none = { type: 'none' };
  const thick = { type: 'solid', pt: 1.5, color: HEX.dk1 }, thin = { type: 'solid', pt: 0.75, color: HEX.dk1 };
  const data = rows.map((r, ri) => r.map((c, ci) => {
    const top = ri === 0 ? thick : none;
    const bottom = ri === rows.length - 1 ? thick : (header && ri === 0 ? thin : none);
    const cell = (c && typeof c === 'object' && !Array.isArray(c)) ? c : { text: c };
    const col = cell.color || ((firstColGray && ci === 0) ? GRAY : INK);
    return { text: runs(cell.text, {}), options: { border: [top, none, bottom, none], fontSize, color: col, align: align[ci] || 'left', valign: 'middle', margin: [3, 5, 3, 5], lang: 'zh-CN', bold: false } };
  }));
  s.addTable(data, { x, y, w: colW.reduce((a, b) => a + b, 0), colW, rowH, objectName: name || '表' });
}
// 讲稿：字数只计汉字、字母、数字，不计（动作提示）；秒数 = 字数 ÷ 225 × 60（向上取整）＋ 翻页 2 秒 ＋ 另计的停顿
const count = (t) => (t.replace(/（[^（）]*）/g, '').match(/[\u4e00-\u9fffA-Za-z0-9]/g) || []).length;
function speak(s, head, pause, text, extra) {
  const sec = Math.ceil(count(text) / 225 * 60) + pause + (s._p === '1' ? 0 : 2);
  s.addNotes([text].concat(extra ? ['', '——备注——', extra] : []).join('\n'));
  scripts.push([s._p, head, sec, text, extra || '']);
}

// ---------------------------------------------------------------- 数据
const M = FD.main.mean, J = FD.main.judge, PP = FD.main.pp, VP = FD.main.vs_plain;
const FC = FD.flag_checks, FM = FD.flag_means, SJ = FD.survival_split.survival.judge;
const WL = FD.workload, LR = FD.longrun, SP = FD.speed_threshold, NS = FD.main.n_seeds;
if (!(FD.all_pairs.k2.holds && FD.all_pairs.k3.holds)) throw new Error('“最低的一次也高于对照最高的一次”不成立，改第 7 页与讲稿');
const pc = (v, d = 1) => (parseFloat(v) * 100 + 1e-9).toFixed(d);          // 0.815 → 81.5
const pd = (v) => { const x = parseFloat(v) * 100; return (x >= 0 ? '+' : '−') + Math.abs(x).toFixed(1); };   // +0.083 → +8.3
const L5 = LR.nets.leg, Sy = LR.nets.sym, Pl = LR.nets.plain;
// “共享网络 5000 次的水平，对称网络约 19000 次才达到相近水平”：对称网络第 14500 次仍低、第 19000 次不低，才成立
['k2', 'k3'].forEach((k) => { if (!(Sy[k].mean[2] < L5[k].mean[0] && Sy[k].mean[3] >= L5[k].mean[0] && Pl[k].mean[4] < L5[k].mean[0])) throw new Error('第 8 页标题不成立：' + k); });
const cn2 = (n) => '零一二三四五六七八九'[n];
const cn = (n) => ({ 8: '八', 9: '九', 10: '十', 19: '十九', 22: '二十二' }[n] || String(n));

// ================================================================ 正式页
pres.addSection({ title: '正式页' });

// ---- 1 封面
{
  const s = pres.addSlide({ masterName: 'COVER', sectionTitle: '正式页' });
  pageNo += 1; s._p = '1';
  if (A.S1) media(s, 'S1_cover.jpg', 7.6, 0, W - 7.6, H, '封面画面');
  else fig(s, 'P1_symbol', 7.48, 2.1, 13.2, 7.92);
  s.addText('机器人自适应运动控制方法\n研究与实现', { placeholder: 'title', lang: 'zh-CN' });
  txt(s, '轮足机器人多电机失效下的容错行驶控制', { x: ML, y: 3.75, w: 6.2, h: 0.4, fontSize: 20, color: GRAY, name: '说明行' });
  ['答辩人', '专业班级', '指导教师', '日期'].forEach((t, i) => {
    txt(s, t, { x: ML, y: 5.3 + i * 0.4, w: 1.4, h: 0.36, fontSize: 18, color: GRAY, valign: 'middle', name: '标签-' + t });
    txt(s, ' ', { x: 2.15, y: 5.3 + i * 0.4, w: 4.4, h: 0.36, fontSize: 18, valign: 'middle', name: '内容-' + t });
  });
  speak(s, '封面', 0,
    '各位老师好，我是（姓名），指导教师是（姓名）老师。我的毕业设计研究的是：轮足机器人的电机突然失效以后，怎样继续行驶。',
    '信息块右列（x = 2.15 英寸处的四个文本框）由答辩人填写；校名、校徽由答辩人自行添加在左上角。' + (A.S1 ? '右侧画面为 Isaac Lab 仿真渲染（共享网络，无失效行驶）。' : ''));
}

// ---- 2 问题
{
  const s = newSlide('行驶中任意 1–4 个电机突然失效，机器人仍要按指令行驶');
  const y0 = s._by;
  const rx = A.S2 ? 7.9 : 8.0, rw = W - ML - rx;
  let yy = y0 + 0.75;
  if (A.S2) {
    media(s, 'S2_robot.jpg', ML, y0, 7.0, 7.0 * 1040 / 1560, '机器人近景');
    fig(s, 'P2_symbol_s2', rx - 0.12, y0 - 0.1, 8.6, 4.5);
    yy = y0 + 1.95;
  } else fig(s, 'P2_robot', ML, y0 + 0.1, 17.6, 12.4);
  txt(s, '4 条腿 × 4 个电机 = 16 个电机', { x: rx, y: yy, w: rw, h: 0.4, fontSize: 20, name: '电机数' });
  txt(s, [{ text: String(WL.fault_cases), options: { fontSize: 54 } }, { text: '　种失效组合', options: { fontSize: 22 } }], { x: rx, y: yy + (A.S2 ? 0.5 : 0.75), w: rw, h: 1.0, valign: 'bottom', name: '大数字' });
  txt(s, '失效 1、2、3、4 个：' + FD.combos.per_k.join(' + '), { x: rx, y: yy + (A.S2 ? 1.6 : 1.85), w: rw, h: 0.32, fontSize: 16, color: GRAY, name: '分档' });
  txt(s, [{ text: '要求：', options: { color: GRAY } }, { text: '不倒，并继续按速度指令行驶' }], { x: rx, y: yy + (A.S2 ? 2.3 : 2.75), w: rw, h: 0.4, fontSize: 20, name: '要求' });
  speak(s, '问题', 0,
    '这是研究对象：四条腿，每条腿三个关节电机加一个轮电机，一共十六个。行驶中如果有电机突然没了力矩，机器人可能趴下，或者走不动。同时失效一到四个，有两千五百一十六种组合。我希望用一个控制器应对所有组合，不只是不倒，还要按原来的指令继续走。',
    A.S2 ? '左图为 Isaac Lab 仿真渲染：红色是失效电机所带动的连杆（' + CLIP.motors + '），与第 6 页的视频是同一回合；右上的俯视符号画的是同一组失效，后面各页都用这个符号。' : '图中三个红点是论文里的示例组合（左前腿髋、左后腿小腿、右前腿轮）。');
  if (A.S2) cap(s, 'Isaac Lab 仿真渲染；红色为失效电机所带动的连杆（示例：3 个电机失效）');
}

// ---- 3 系统（9 页版并入下一页）
const SYS = '控制器是一个神经网络，每零点零二秒读入机器人的状态和失效标志，输出十六个电机的指令。它在仿真里用强化学习训练，训练时随机让电机失效。';
if (!NINE) {
  const s = newSlide('控制器是一个策略网络，每 0.02 s 输出 16 个电机的指令');
  const y0 = s._by - 0.05;
  if (A.S3) {
    fig(s, 'P3_loop', ML, y0, 18.9, 9.9);
    media(s, 'S3_parallel.jpg', 8.6, y0 + 0.35, 4.08, 3.06, '并行仿真示意');
    txt(s, '并行仿真示意', { x: 8.6, y: y0 + 3.47, w: 4.08, h: 0.26, fontSize: 14, color: GRAY, name: '画面说明' });
  } else fig(s, 'P3_loop_wide', ML, y0, 30.56, 9.9);
  txt(s, [{ text: '训练：强化学习（PPO），4096 台机器人并行', options: { breakLine: true } }, { text: '每个回合随机抽取 0–4 个电机失效' }],
    { x: ML, y: y0 + 4.3, w: A.S3 ? 7.4 : CW, h: 0.9, fontSize: 20, paraSpaceAfter: 6, name: '训练说明' });
  speak(s, '系统', 0, SYS, '依据：论文第 3、4 章（策略 50 Hz、物理 200 Hz、4096 个并行环境）。' + (A.S3 ? '右图是拼出的示意场景（64 台机器人摆在 8×8 网格上，其中 16 台带失效），不是训练时的实际排布；被问到时照实说。' : ''));
}

// ---- 4 三种网络
{
  const s = newSlide(NINE ? '控制器是一个策略网络，本文比较它的三种结构' : '对照的两种网络把机器人当作整体，\n共享网络让四条腿共用一个腿网络');
  let y = s._by - (NINE ? -0.1 : 0.1);
  if (NINE) { fig(s, 'P4_band', ML, y, 30.56, 2.9); y += cm(2.9) + 0.12; fig(s, 'P4_networks_short', ML, y, 30.56, 8.6); y += cm(8.6); }
  else { fig(s, 'P4_networks', ML, y, 30.56, 10.9); y += cm(10.9); }
  const pm = (v) => (v / 10000).toFixed(1);
  txt(s, '三种网络的参数量相近（' + pm(198032) + ' 万、' + pm(198032) + ' 万、' + pm(208260) + ' 万），算法、奖励和训练设置相同', { x: ML, y: y + 0.12, w: CW, h: 0.34, fontSize: 18, color: GRAY, name: '共同点' });
  const t4 = '网络的结构我比较了三种。左边的整机网络最常见，一个网络直接算出十六个指令。中间的对称网络加了左右对称。右边是我采用的共享网络：只有一个腿网络，四条腿各调用一次，每次只算本腿的四个电机。';
  speak(s, '三种网络', 0, NINE ? SYS + t4 : t4, '参数量取自论文第 4 章“三种网络的规模”表：198032、198032、208260。文献来源在备用页 B9。');
}

// ---- 5 观测对齐（单击一次出现右列与页底一行）
const ANIM_PAGE = pageNo + 1;
{
  const s = newSlide('按本腿视角重排观测后，不同腿上的同类失效成为同一种输入');
  const y0 = s._by + 0.1;
  fig(s, 'P5_left', ML, y0, 17.9, 10.9);
  fig(s, 'P5_right', W - ML - cm(11.63), y0, 11.63, 10.9);
  txt(s, '一条腿学到的应对，四条腿通用；每个控制周期，四条腿都在训练同一组参数', { x: ML, y: y0 + cm(10.9) + 0.08, w: CW, h: 0.42, fontSize: 22, valign: 'middle', name: '页底结论' });
  cap(s, '其余三条腿同样重排，失效分别落在第 2、3、4 格；前后腿另用 1 位标志区分');
  speak(s, '观测对齐', 2,
    '四条腿要共用一个网络，输入顺序必须统一：每条腿都把自己排在第一格。（点击）这样，左前腿的小腿电机失效，和右后腿的小腿电机失效，在失效的那条腿看来是同一种输入；整机网络看到的却是两种输入，要分别去学。所以一条腿学到的应对办法，四条腿都能用。',
    '单击一次，出现右侧一列与页底一行。这页讲设计意图，不说“因此成功率更高”。同一处失效在不同的腿看来落在第几格，见备用页 B13。');
}

// ---- 6 一个回合
{
  const epi = FD.combos.episodes_per_model;
  if (A.V1) {
    const m = VM.mean_6_20, cmd = VM.cmd;
    if (!(m.leg >= cmd / 2 && m.sym < cmd / 2 && m.plain < cmd / 2)) throw new Error('第 6 页标题与逐步数据不符');
    const s = newSlide('示例回合：共享网络继续行驶，两种对照速度不到指令的一半');
    const y0 = 1.3, ph = CW * 640 / 2960, pw = CW * 960 / 2960, pg = CW * 40 / 2960;
    ['plain', 'sym', 'leg'].forEach((n, i) => { const x = ML + i * (pw + pg); sw(s, n, x, y0 + 0.06, 0.18); txt(s, NAME[n], { x: x + 0.27, y: y0, w: 3, h: 0.3, fontSize: 18, valign: 'middle', name: '网络名-' + n }); });
    media(s, 'V1_poster.jpg', ML, y0 + 0.36, CW, ph, 'V1 视频封面（此处插入 V1_k3main.mp4）');
    const yf = y0 + 0.36 + ph + 0.1;
    fig(s, 'P6_speed', ML, yf, 30.56, 5.0);
    txt(s, '这一类失效（' + CLIP.motors + '）' + CLIP.n_class + ' 个回合的行驶成功率：整机网络 ' + pc(CLIP.rate[0], 0) + '%、对称网络 ' + pc(CLIP.rate[1], 0) + '%、共享网络 ' + pc(CLIP.rate[2], 0) + '%',
      { x: ML, y: yf + cm(5.0) + 0.04, w: CW, h: 0.28, fontSize: 14, color: INK, valign: 'middle', name: '该类成功率' });
    cap(s, 'Isaac Lab 仿真，1 倍速，连续回合；三个画面的失效电机、速度指令和初始状态相同');
    const r8 = Math.floor(m.leg / cmd * 10);
    speak(s, '一个回合', 6,
      '先看一个回合。三个画面的失效电机和速度指令相同，只有网络不同。（点击播放）第五秒，标红的三个电机失去力矩。两种对照没有倒，但慢了下来；共享网络还在按指令走。（视频停住，指曲线）从速度曲线看，失效后共享网络的平均速度是指令的' + cn2(r8) + '成多，两种对照不到一半。不倒，并且失效后平均速度不低于指令的一半，才算行驶成功。',
      '【插入视频】在 PowerPoint 中“插入—视频—此设备”，选 07_thesis/media/isaac/defense_v2/V1_k3main.mp4（2960×640，14 s，内容为第 3–15 s 加末帧定格 2 s），放在封面图的位置：左 ' + ML.toFixed(2) + '、上 ' + (y0 + 0.36).toFixed(2) + '、宽 ' + CW.toFixed(2) + '、高 ' + ph.toFixed(2) + ' 英寸（即 ' + (ML * 2.54).toFixed(2) + '、' + ((y0 + 0.36) * 2.54).toFixed(2) + '、' + (CW * 2.54).toFixed(2) + '、' + (ph * 2.54).toFixed(2) + ' cm），设为“单击时”播放；封面图是该视频第 5.2 s 的一帧，可设为视频的海报帧后删去。\n' +
      '回合信息：' + CLIP.seeds + '，第 10000 次迭代，机器人编号 ' + CLIP.env + '；指令 ' + cmd.toFixed(2) + ' m/s（斜向行驶，不是正前方）；第 6–20 s 平均速度 ' + m.plain.toFixed(2) + '、' + m.sym.toFixed(2) + '、' + m.leg.toFixed(2) + ' m/s。曲线为沿指令方向的机身速度，0.5 s 滑动平均。\n' +
      '画面是按评测轨迹逐步回放渲染的，不是评测运行时的实时录像；评测时失效位置由检测器在线给出。髋电机所带的连杆很小，红色不显眼，小腿的红色清楚。\n' +
      '这是按事先写定的规则选出的一个回合，不是统计结果：该类 ' + CLIP.n_class + ' 个配对回合里前进速度指令不低于 0.5 m/s 的有 ' + CLIP.n_vx + ' 个，其中这种结局组合 ' + CLIP.n_target + ' 个，三种网络都成功的 ' + CLIP.n_all_ok + ' 个，相反结局（共享网络未成功而对称网络成功）' + CLIP.n_opp + ' 个，见备用页 B15。');
  } else {
    const s = newSlide('第 5 s 注入失效，不倒且速度不低于指令的一半才算行驶成功');
    const y0 = s._by + 0.2;
    fig(s, 'P6_criterion', ML, y0, 30.56, 9.4);
    txt(s, [{ text: '评测集', options: { color: GRAY } }, { text: '　' + FD.combos.total + ' 种失效组合按左右镜像归并为 ' + FD.combos.classes_total + ' 类，选取 ' + FD.combos.dev_total + ' 类' }],
      { x: ML, y: y0 + cm(9.4) + 0.2, w: CW, h: 0.4, fontSize: 20, name: '评测集' });
    txt(s, [{ text: '规模', options: { color: GRAY } }, { text: '　　每个模型评测 ' + epi + ' 个回合' }], { x: ML, y: y0 + cm(9.4) + 0.72, w: CW, h: 0.4, fontSize: 20, name: '规模' });
    cap(s, 'Isaac Lab 平地仿真；每个回合 20 s');
    speak(s, '一个回合', 0,
      '先看评测的一个回合是怎样的。前五秒正常行驶，第五秒所选的电机失去力矩，之后再行驶十五秒。全程不倒，并且失效后的平均速度不低于指令的一半，才算行驶成功。只是不倒、趴在原地不算。',
      '这是录像拿到前的版面。三联视频（V1）与该回合的逐步数据（D1）拿到后：把 V1_poster.png 和 D1_plain.csv、D1_sym.csv、D1_leg.csv（列 t, cmd, v, done）放入 07_thesis/media/isaac/，重跑 build_all.sh，本页自动换成“三联画面 + 速度曲线”的版面，讲稿换成 DESIGN_v2.md 第 5 节第 6 页的稿子（108 字，约 37 秒）。CSV 的列名是本脚本的约定，需与录像方对一下。');
  }
}

// ---- 7 主结果
{
  const s = newSlide('训练 10000 次迭代时，共享网络的行驶成功率\n比对称网络高 ' + PP.k2 + ' 和 ' + PP.k3 + ' 个百分点');
  sub(s, '失效 2 个、3 个电机；比整机网络高 ' + VP.k2.pp + ' 和 ' + VP.k3.pp + ' 个百分点', 1.52);
  fig(s, 'P7_main', ML, 1.86, 30.56, 11.05);
  txt(s, '共享网络 ' + NS.leg + ' 次独立训练中最低的一次，也高于对照最高的一次', { x: ML, y: 6.24, w: CW, h: 0.42, fontSize: 22, valign: 'middle', name: '图下结论' });
  cap(s, '平地仿真；' + FD.combos.dev_total + ' 类失效，每个模型 ' + FD.combos.episodes_per_model + ' 个回合；独立训练 ' + NS.leg + '、' + NS.sym + '、' + NS.plain + ' 次（共享、对称、整机）');
  const near = (k) => (parseFloat(VP[k].diff) * 100 < VP[k].pp ? '将近' : '');
  speak(s, '主结果', 0,
    '这样的回合，每个模型测五万五千多个。训练一万次迭代时，失效两个电机，共享网络的成功率比对称网络高' + cn(PP.k2) + '个百分点，比整机网络高' + near('k2') + cn(VP.k2.pp) + '个；失效三个电机时，高' + cn(PP.k3) + '个和' + near('k3') + cn(VP.k3.pp) + '个。圆点是每一次独立训练，共享网络最低的一次，也高于对照最高的一次。',
    '数据：读数表 T01、T02。未舍入的差：对对称网络 ' + J.k2.diff + '、' + J.k3.diff + '，对整机网络 ' + VP.k2.diff + '、' + VP.k3.diff + '。共享网络最低 ' + FD.all_pairs.k2.leg_min.toFixed(3) + '、' + FD.all_pairs.k3.leg_min.toFixed(3) + '，对照最高 ' + FD.all_pairs.k2.ctrl_max.toFixed(3) + '、' + FD.all_pairs.k3.ctrl_max.toFixed(3) + '。时间有余时可加一句：“只看后来补训的两次，差值也是八个和九个百分点。”（' + FD.new_seeds_only.k2 + '、' + FD.new_seeds_only.k3 + '）。差值、阈值与逐次训练的表在备用页 B1。');
}

// ---- 8 训练过程
{
  const s = newSlide('共享网络训练 5000 次的成功率，\n对称网络约 19000 次才达到相近水平');
  sub(s, '训练更久后两者相近：第 19000 次迭代起，差值未超过判别阈值', 1.52);
  fig(s, 'P8_curves', ML, 1.88, 30.56, 10.9);
  const ns = LR.iters.map((_, i) => ['leg', 'sym', 'plain'].map((n) => LR.nets[n].seed_ids[i].length).join('、')).join('；');
  cap(s, '各迭代次数下的独立训练次数（共享、对称、整机）：' + ns + '。纵轴不从 0 起');
  speak(s, '训练过程', 0,
    '再看训练过程。共享网络训练五千次的成功率，对称网络大约要一万九千次才达到相近的水平，整机网络到两万三千多次仍未达到。训练更久以后，对称网络逐渐接近，两者的差别不再超过判别阈值。所以准确地说，共享网络的优势是学得更快。',
    '数据：读数表 T03、T03b（失效 2 个 / 3 个电机，%）。共享网络第 5000 次 ' + pc(L5.k2.mean[0]) + ' / ' + pc(L5.k3.mean[0]) + '；对称网络第 14500 次 ' + pc(Sy.k2.mean[2]) + ' / ' + pc(Sy.k3.mean[2]) + '，第 19000 次 ' + pc(Sy.k2.mean[3]) + ' / ' + pc(Sy.k3.mean[3]) + '；整机网络第 23499 次 ' + pc(Pl.k2.mean[4]) + ' / ' + pc(Pl.k3.mean[4]) + '。第 23499 次共享减对称为 ' + LR.compare['23499'].k2.diff + '、' + LR.compare['23499'].k3.diff + '，未超过判别阈值。“相近水平”的分寸：失效 3 个电机时对称网络第 19000 次的 3 次训练里有 2 次仍略低于共享网络第 5000 次的均值。只按迭代次数说，不说成训练时间。各迭代次数的差值表在备用页 B3。');
}

// ---- 9 检验（读数里公平对照与换仿真器两项还没有结果：按 DESIGN_v2 第 3.9 节“缺两幅”的版面）
{
  const dmin = Math.min(...['d0', 'd020', 'detector'].map((k) => parseFloat(FC[k].k2.diff)));
  const smin = Math.min(...['D0.3', 'D0.5', 'D0.7'].map((k) => parseFloat(SP[k].k2.diff))), smax = Math.max(...['D0.3', 'D0.5', 'D0.7'].map((k) => parseFloat(SP[k].k2.diff)));
  if (FC.d020.k2.cat !== '高于' || FC.detector.k2.cat !== '高于' || SP['D0.3'].k2.cat !== '高于' || SP['D0.7'].k2.cat !== '高于') throw new Error('第 9 页标题不成立');
  const s = newSlide('失效信号延迟、由检测器给出、速度标准改变，比较结果不变');
  const y0 = s._by, xb = W - ML - cm(11.4), fh = 9.4;
  txt(s, '失效信号不理想时', { x: ML, y: y0, w: 6.9, h: 0.36, fontSize: 20, valign: 'middle', name: '小标题-a' });
  txt(s, '成功的速度标准放宽或收紧', { x: xb, y: y0, w: cm(11.4), h: 0.36, fontSize: 20, valign: 'middle', name: '小标题-b' });
  fig(s, 'P9_flag', ML, y0 + 0.42, 17.6, fh);
  fig(s, 'P9_speed', xb, y0 + 0.42, 11.4, fh);
  const yc = y0 + 0.42 + cm(fh) + 0.08;
  txt(s, '信号晚到或由检测器给出时，共享网络仍高 ' + Math.floor(dmin * 100) + ' 个百分点以上；漏报一个时差值为 ' + pd(FC.miss.k2.diff).slice(1) + '，未超过判别阈值', { x: ML, y: yc, w: 6.93, h: 0.66, fontSize: 18, name: '结论-a' });
  txt(s, '随机种子 1、2；累积和检测器，检出延迟中位数 ' + FD.detector.delay_median_s[0] + ' s', { x: ML, y: yc + 0.72, w: 6.93, h: 0.26, fontSize: 14, color: GRAY, name: '做法-a' });
  txt(s, '标准取指令的 30%、50%、70% 时，共享网络高 ' + pd(smin).slice(1) + '–' + pd(smax).slice(1) + ' 个百分点', { x: xb, y: yc, w: cm(11.4), h: 0.66, fontSize: 18, name: '结论-b' });
  txt(s, '全部独立训练（共享、对称各 ' + NS.leg + ' 次）', { x: xb, y: yc + 0.72, w: cm(11.4), h: 0.26, fontSize: 14, color: GRAY, name: '做法-b' });
  cap(s, '失效 2 个电机，第 10000 次迭代；柱上数字为共享网络减对称网络（百分点）；其余条件见备用页');
  speak(s, '检验', 0,
    '最后是两项检验。第一，实际中失效位置要靠检测：信号晚到零点二秒，或者直接用故障检测器的输出，比较结果都不变；但检测漏报时，差别不再超过阈值。第二，把成功的速度标准放宽或收紧，比较结果也不变。',
    '数据：读数表 T12b（种子 1、2）、T05b。数据截止为 12-24 中午：届时公平对照（把对照网络的输入方式改成与共享网络一致）与换仿真器（MuJoCo）若有结果，按 DESIGN_v2.md 第 3.9 节的分支改标题、加分图，讲稿加“第三……”一句；没有结果则本页即定稿。失效 3 个电机、误报、错位等见备用页 B5，检测器见 B6。');
}

// ---- 10 总结
{
  const s = newSlide('共享网络学得更快：训练 10000 次迭代时，\n失效 2、3 个电机的行驶成功率更高');
  const y0 = s._by, lw = CW, lw2 = A.S4 ? 8.4 : CW;
  const lab = (t, y) => txt(s, t, { x: ML, y, w: 3, h: 0.3, fontSize: 16, color: GRAY, valign: 'middle', name: '栏名-' + t });
  lab('完成的工作', y0);
  const nodes = [
    ['失效建模与评测集', WL.fault_cases + ' 种组合，选取 ' + FD.combos.dev_total + ' 类'],
    ['三种网络的实现与训练', (NS.leg + NS.sym + NS.plain) + ' 次独立训练'],
    ['评测', WL.checkpoints + ' 个模型，约 ' + Math.round(WL.episodes_total / 10000) + ' 万个回合'],
    ['检验', '失效信号、速度标准'],
  ];
  const nws = [3.1, 3.1, 3.05, 2.78].map((v) => v * lw / CW);
  let nx = ML;
  nodes.forEach(([a, b], i) => {
    const x = nx, nw = nws[i]; nx += nw;
    txt(s, a, { x, y: y0 + 0.34, w: nw - 0.45, h: 0.38, fontSize: 18, valign: 'middle', name: '节点' + (i + 1) });
    txt(s, b, { x, y: y0 + 0.74, w: nw - 0.1, h: 0.3, fontSize: 16, color: GRAY, valign: 'middle', name: '节点说明' + (i + 1) });
    if (i < 3) s.addShape(pres.shapes.LINE, { x: x + nw - 0.42, y: y0 + 0.53, w: 0.3, h: 0, line: { color: HEX.dk1, width: 1, endArrowType: 'triangle' }, objectName: '箭头' + (i + 1) });
  });
  lab('结论', y0 + 1.38);
  const big = (n) => ({ text: String(n), options: { fontSize: 28, color: ORANGE } });
  txt(s, [{ text: '训练 10000 次迭代：失效 2、3 个电机时，行驶成功率比对称网络高 ' }, big(PP.k2), { text: ' 和 ' }, big(PP.k3), { text: ' 个百分点' }],
    { x: ML, y: y0 + 1.7, w: lw, h: 0.55, fontSize: 22, valign: 'middle', name: '结论1' });
  txt(s, '共享网络训练 5000 次的成功率，对称网络约 19000 次才达到相近水平；此后两者相近', { x: ML, y: y0 + 2.28, w: lw, h: 0.5, fontSize: 22, valign: 'middle', name: '结论2' });
  lab('局限与后续', y0 + 3.05);
  txt(s, '仅平地仿真，尚未做实机实验；依赖准确的失效信号，漏报时差值未超过判别阈值；失效 4 个电机时成功率仍低（' + pc(M.leg[4], 0) + '%）',
    { x: ML, y: y0 + 3.38, w: lw2, h: 0.9, fontSize: 18, name: '局限' });
  if (A.S4) media(s, 'S4_final.jpg', W - ML - 3.2, BB - 1.8, 3.2, 1.8, '共享网络末帧');
  txt(s, '请各位老师批评指正', { x: ML, y: BB - 0.4, w: lw2, h: 0.4, fontSize: 20, valign: 'middle', name: '结束语' });
  speak(s, '总结', 0,
    '总结一下。我完成了失效建模与评测方法、共享网络的设计实现，以及对比和检验。在平地仿真、训练一万次迭代的条件下，失效两到三个电机时共享网络的行驶成功率更高，达到同样水平需要的训练也更少。不足是没有实机实验，并且依赖准确的失效检测，这是下一步的工作。请各位老师批评指正。',
    '工作量：' + (NS.leg + NS.sym + NS.plain) + ' = ' + NS.leg + ' + ' + NS.sym + ' + ' + NS.plain + ' 次独立训练（只计主比较）；' + WL.checkpoints + ' 个模型为读数表 T03 中有评测值的模型，' + WL.checkpoints + ' × ' + WL.episodes_per_checkpoint + ' = ' + WL.episodes_total + ' 个回合。' + (A.S4 ? '右下画面是第 6 页那个回合里共享网络的末帧。' : ''));
}

// ================================================================ 备用页
pres.addSection({ title: '备用页' });
const BL = [];
function B(label, ttl) {
  const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: '备用页' });
  s.addText(runs(ttl), { placeholder: 'title', lang: 'zh-CN' });
  txt(s, label, { x: W - ML - 1.2, y: CY, w: 1.2, h: 0.26, fontSize: 12, color: WEAK, align: 'right', valign: 'middle', name: '页码' });
  txt(s, '备用', { x: W - ML - 1.2, y: 0.12, w: 1.2, h: 0.22, fontSize: 12, color: WEAK, align: 'right', valign: 'middle', name: '备用' });
  s._by = lines(ttl) === 2 ? B2 : B1; s._p = label; BL.push(label);
  return s;
}
const bnote = (s, head, text) => { s.addNotes('备用页 ' + s._p + '（不讲，答疑时用）\n' + text); scripts.push([s._p, head, 0, '', text]); };
const tcap = (s, text, x, y, w) => txt(s, text, { x, y, w, h: 0.32, fontSize: 16, color: GRAY, valign: 'middle', name: '表题' });
const bn = (s, text, x, y, w, h = 0.3) => txt(s, text, { x, y, w, h, fontSize: 16, color: GRAY, name: '说明' });
const f3 = (a) => a.map((v) => v.toFixed(3)).join('、');
const fd = (k) => FC[k].k2.diff + ' / ' + FC[k].k3.diff;
const neg = (t) => String(t).replace(/^-/, '−');

// ---- B1 逐次训练与判别规则
{
  const s = B('B1', '逐次训练的结果：失效 2、3 个电机时，共享网络每次都高于对照');
  const sd = FD.main.seeds, y0 = s._by;
  table3(s, [
    ['网络', '次数', '无失效', '失效 1 个', '失效 2 个（各次）', '均值', '失效 3 个（各次）', '均值', '失效 4 个'],
    ...['leg', 'sym', 'plain'].map((n) => [NAME[n], String(NS[n]), M[n][0], M[n][1], f3(sd[n][2]), M[n][2], f3(sd[n][3]), M[n][3], M[n][4]]),
  ], { x: ML, y: y0, colW: [1.15, 0.6, 0.8, 1.08, 2.95, 0.7, 2.95, 0.7, 1.1], fontSize: 14, rowH: 0.42, name: '逐次训练表' });
  tcap(s, '共享网络 − 对称网络（第 10000 次迭代）', ML, y0 + 1.95, 6);
  table3(s, [
    ['失效电机数', '差值', '判别阈值', '两两相比为正', '最小的一对', '只用后补的种子 3、4'],
    ['2', J.k2.diff, J.k2.threshold, J.k2.pairs, FD.main.min_pair.k2, FD.new_seeds_only.k2],
    ['3', J.k3.diff, J.k3.threshold, J.k3.pairs, FD.main.min_pair.k3, FD.new_seeds_only.k3],
  ], { x: ML, y: y0 + 2.3, colW: [1.6, 1.3, 1.4, 2.0, 1.7, 3.0], fontSize: 16, rowH: 0.42, name: '差值表' });
  bn(s, '判别规则：差值超过判别阈值（取 0.05 与 2 倍种子间标准差中较大的一个），并且两种网络各次训练两两相比方向一致，才写“高于”；没有做显著性检验。规则在补训种子 3、4 之前定下。', ML, y0 + 3.75, CW, 0.7);
  bn(s, '整机网络另有 2 次训练没有学会无失效行驶（成功率 0.728、0.749，低于 0.90 的下限），按事先的规则不参与比较。', ML, y0 + 4.5, CW, 0.4);
  bnote(s, '逐次训练的主结果、判别规则', '读数表 T01、T02、T04、T16。对应“差 8 个百分点可靠吗”“整机网络为什么只有 3 次”。');
}

// ---- B2 存活率与行驶成功率
{
  const s = B('B2', '差距来自“继续按指令行驶”，存活率之差未超过判别阈值');
  fig(s, 'B_survival', ML, s._by, 30.56, 9.4);
  const yt = s._by + cm(9.4) + 0.15;
  txt(s, [
    { text: '共享网络 − 对称网络：存活率之差 ' + neg(SJ.k2.diff) + '、' + neg(SJ.k3.diff) + '，行驶成功率之差 ' + J.k2.diff + '、' + J.k3.diff, options: { breakLine: true } },
    { text: '行驶成功 = 存活，并且失效后的平均速度不低于指令的一半', options: { color: GRAY } },
  ], { x: ML, y: yt, w: CW, h: 0.8, fontSize: 18, paraSpaceAfter: 6, name: '读法' });
  bn(s, '第 10000 次迭代；失效 2 个、3 个电机', ML, yt + 0.9, CW, 0.3);
  bnote(s, '存活率与行驶成功率的拆分', '读数表 T05、T05b。对应“好在哪里”“为什么定在一半”。');
}

// ---- B3 各迭代次数的差值
{
  const s = B('B3', '第 5000–14500 次迭代共享网络高于对称网络，\n第 19000 次起差值未超过判别阈值');
  const y0 = s._by;
  tcap(s, '共享网络 − 对称网络（失效 2 个 / 3 个电机）', ML, y0, 6.3);
  const rowsL = [['迭代次数', '差值', '判别阈值', '两两为正', '结果']];
  LR.iters.forEach((it) => { const c = LR.compare[String(it)]; rowsL.push([String(it), neg(c.k2.diff) + ' / ' + neg(c.k3.diff), c.k2.threshold + ' / ' + c.k3.threshold, c.k2.pairs + '；' + c.k3.pairs, c.k2.cat === '未超过阈值' ? '未超过判别阈值' : c.k2.cat]); });
  table3(s, rowsL, { x: ML, y: y0 + 0.36, colW: [1.0, 1.7, 1.4, 1.55, 1.8], fontSize: 14, rowH: 0.4, name: '差值表' });
  const rx = 8.3, inc = LR.increments.rows;
  tcap(s, '同一次训练第 10000 到 23499 次的变化', rx, y0, W - ML - rx);
  const rowsI = [['网络', '种子', '失效 2 个', '失效 3 个']];
  ['leg', 'sym', 'plain'].forEach((n) => { [...new Set(inc.filter((r) => r[0] === n).map((r) => r[1]))].forEach((sd_) => {
    const g = (k) => { const r = inc.find((x) => x[0] === n && x[1] === sd_ && x[2] === k); return r ? neg(r[5]) : '—'; };
    rowsI.push([NAME[n], String(sd_), g('k2'), g('k3')]);
  }); });
  table3(s, rowsI, { x: rx, y: y0 + 0.36, colW: [1.3, 0.8, 1.15, 1.13], fontSize: 14, rowH: 0.4, name: '增量表' });
  bn(s, '主结论限定在第 10000 次迭代。共享网络有一次训练（种子 3）在后段下降，原因没有查清。曲线见正式页第 ' + (NINE ? 7 : 8) + ' 页。', ML, y0 + 3.0, 7.45, 0.9);
  bnote(s, '各迭代次数的差值；同一批种子的增量', '读数表 T03b、T03c。对应“训练更久呢”。');
}

// ---- B4 公平对照网络
{
  const s = B('B4', '公平对照网络：把对称网络的输入路径与探索噪声的设置\n改成与共享网络一致');
  table3(s, [
    ['', '对称网络', '公平对照网络', '共享网络'],
    ['失效信息的输入', '经编码器的 8 维隐变量', '直接读 30 维部署条件向量', '直接读 30 维部署条件向量'],
    ['探索噪声参数', '8 个', '4 个（按关节类型）', '4 个'],
    ['策略网络参数量', '198032', '209296', '208260'],
    ['每个控制周期前向次数', '2', '2', '4'],
    ['四条腿共用参数并做观测对齐', '无', '无', '有'],
  ], { x: ML, y: s._by, colW: [3.3, 2.7, 3.05, 2.98], fontSize: 16, rowH: 0.46, name: '差别清单' });
  bn(s, '输入路径与探索噪声两处同时改动，各自的作用分不开；改动后参数量、前向次数仍有差别。', ML, s._by + 3.0, CW, 0.4);
  bnote(s, '公平对照网络与共享网络的差别清单', '取自论文第 4 章的变体表与规模表。公平对照与前后换位消融的成功率，读数表里还没有结果（H3–H5）；12-24 中午前到了就在本页加一张表，并按 DESIGN_v2.md 第 3.9 节改第 9 页。对应“是不是只因为输入不同”。');
}

// ---- B5 敏感性一览
{
  const s = B('B5', '失效信号延迟、误报、由检测器给出，失效时刻、速度标准改变，\n比较结果不变');
  const ok = (c) => (c === '未超过阈值' ? '未超过判别阈值' : c);
  table3(s, [
    ['检验', '设置', '共享 − 对称（失效 2 个 / 3 个）', '结果'],
    ['失效信号延迟', '晚 0.04、0.10、0.20 s 才告知策略', fd('d004') + '；' + fd('d010') + '；' + fd('d020'), ok(FC.d020.k2.cat)],
    ['失效信号误报', '一个健康电机被报为失效', fd('false_alarm'), ok(FC.false_alarm.k2.cat)],
    ['失效信号漏报', '一个失效电机没有报出', fd('miss'), ok(FC.miss.k2.cat)],
    ['失效信号错位', '报到同腿另一电机；报到镜像电机', fd('same_leg') + '；' + fd('mirror'), ok(FC.same_leg.k2.cat)],
    ['检测器给出失效位置', '用故障检测器的输出代替真实标志', fd('detector'), ok(FC.detector.k2.cat)],
    ['失效时刻', '第 1 步（原为第 5 s）', FD.onset_step1.k2.diff + ' / ' + FD.onset_step1.k3.diff, ok(FD.onset_step1.k2.cat)],
    ['速度标准', '指令的 30%、70%（原为 50%）', SP['D0.3'].k2.diff + ' / ' + SP['D0.3'].k3.diff + '；' + SP['D0.7'].k2.diff + ' / ' + SP['D0.7'].k3.diff, ok(SP['D0.3'].k2.cat)],
  ], { x: ML, y: s._by, colW: [2.4, 3.9, 3.83, 1.9], fontSize: 16, rowH: 0.5, name: '敏感性表' });
  bn(s, '第 10000 次迭代。速度标准一行为全部独立训练，其余各行为随机种子 1、2。漏报与错位每台机器人只改一个标志。', ML, s._by + 4.75, CW, 0.4);
  bnote(s, '敏感性检验全表', '读数表 T12b、T13b、T05b。漏报、同腿错位、镜像错位时差值未超过判别阈值，要如实说。失效时刻第 10 s、力矩上限、被动阻力三项读数表里还没有结果，没有列。');
}

// ---- B6 检测器给出失效位置
{
  const s = B('B6', '失效位置由检测器给出时，共享网络仍高于两种对照');
  const row = (lab, key) => [lab, ...['leg', 'sym', 'plain'].map((n) => FM[key].k2[n].toFixed(3) + ' / ' + FM[key].k3[n].toFixed(3)), fd(key), FM[key].k2.diff_plain + ' / ' + FM[key].k3.diff_plain];
  tcap(s, '行驶成功率（失效 2 个 / 3 个电机）', ML, s._by, 8);
  table3(s, [['失效位置的来源', '共享网络', '对称网络', '整机网络', '共享 − 对称', '共享 − 整机'], row('真实标志', 'd0'), row('检测器的输出', 'detector')],
    { x: ML, y: s._by + 0.38, colW: [2.5, 1.9, 1.9, 1.9, 1.9, 1.93], fontSize: 16, rowH: 0.5, name: '检测器表' });
  txt(s, [
    { text: '评测时不向策略提供真实的失效标志，改用累积和检测器的输出。', options: { breakLine: true } },
    { text: '从失效发生到检出的延迟，中位数为 ' + FD.detector.delay_median_s[0] + ' s。', options: { breakLine: true } },
    { text: '检测器用的是仿真中的力矩加噪声，实机上能否得到同等精度的力矩估计没有验证。' },
  ], { x: ML, y: s._by + 2.35, w: CW, h: 1.8, fontSize: 18, paraSpaceAfter: 8, name: '读法' });
  bn(s, '随机种子 1、2，第 10000 次迭代', ML, s._by + 4.3, CW);
  bnote(s, '检测器闭环的结果', '读数表 T12b、T12d。检测器原理见 B17。对应“实际中怎么知道哪个电机坏了”。');
}

// ---- B7 换仿真器
{
  const s = B('B7', '换仿真器的做法：策略不重新训练，直接放入 MuJoCo 评测');
  tcap(s, '两个仿真器的主要差别', ML, s._by, 6);
  table3(s, [
    ['项', 'Isaac Lab（PhysX）', 'MuJoCo'],
    ['接触与求解器', 'TGS', '软接触，Newton 求解，椭圆摩擦锥'],
    ['摩擦系数', '静 0.8、动 0.6 两个值', '一个值（取静摩擦值）'],
    ['失效关节被动阻力', '关节摩擦 0.5 N·m + 黏性 0.2', '同样两个系数，按软约束实现'],
    ['关节限速', '求解器内强制', '每步后截断'],
    ['随机量', '质量、摩擦、强度、零偏、指令、噪声', '范围与分布相同，抽样值不同'],
  ], { x: ML, y: s._by + 0.38, colW: [2.2, 3.1, 3.2], fontSize: 16, rowH: 0.5, name: '仿真器差别表' });
  const rx = 9.5, rw = W - ML - rx;
  tcap(s, '读结果的规则（评测前写定）', rx, s._by, rw);
  txt(s, [
    { text: '1　每个模型在 MuJoCo 中无失效成功率不低于 0.90，才参与比较', options: { breakLine: true } },
    { text: '2　两个仿真器用同一套判别规则', options: { breakLine: true } },
    { text: '3　成功率下降多少照实报告', options: { breakLine: true } },
    { text: '4　不因结果调整物理参数、接口或种子' },
  ], { x: rx, y: s._by + 0.45, w: rw, h: 3.2, fontSize: 16, paraSpaceAfter: 8, name: '规则' });
  bnote(s, '换仿真器：差别表与规则', '取自 05_experiments/sim2sim_mujoco_2026-12-22/SIM2SIM_PLAN.md 第 2、4 节。结果在读数表里还没有；12-24 中午前到了就在本页下方加一张成功率表，并按 DESIGN_v2.md 第 3.9 节改第 9 页。对应“为什么没有做实机”。');
}

// ---- B8 失效 4 个电机
{
  const fall = FD.k4_outcomes.rows.map((r) => Math.round(r[4] * 100));
  const s = B('B8', '失效 4 个电机时，' + Math.min(...fall) + '%–' + Math.max(...fall) + '% 的回合未存活');
  fig(s, 'B_k4', ML + 0.8, s._by + 0.1, 26.0, 8.4);
  txt(s, '三种网络在这一档的行驶成功率都不高；本文对这一档只作描述，没有专门改进。', { x: ML, y: s._by + 3.65, w: CW, h: 0.4, fontSize: 18, name: '读法' });
  bn(s, '各网络独立训练的平均；第 10000 次迭代，150 类失效 4 个电机的组合。“未存活”包括机身触地被终止、髋/大腿/头触地、末步不直立。', ML, s._by + 4.2, CW, 0.7);
  bnote(s, '失效 4 个电机时的回合构成', '读数表 T05d。对应“同时坏 4 个电机现实吗”。');
}

// ---- B9 相关工作
{
  const s = B('B9', '相关工作对比：本文针对跨腿、行驶中突发的多电机失效');
  table3(s, [
    ['文献', '机器人', '故障形式', '最多同时故障数', '实机'],
    ['Wu 等', '四足', '锁死', '6（测试）', '否'],
    ['Kim 等', '四足', '零力矩/锁死', '1', '是'],
    ['Zhang 等', '四足', '零力矩/锁死', '3（单腿内）', '是'],
    ['Xu 等', '四足', '零力矩', '4', '是'],
    ['Li 等', '六足', '零力矩/锁死', '3（单腿内）', '是'],
    ['Sun 等', 'Go2', '零力矩/锁死', '2（训练仅单关节）', '是'],
    ['ReLimb', '轮足', '肢体截断/失力', '整腿（4 条）', '是'],
    ['本文', 'Go2-W', '零力矩', '4（跨腿、行驶中突发）', '否'],
  ], { x: ML, y: s._by, colW: [1.9, 1.9, 2.8, 3.6, 1.83], fontSize: 16, rowH: 0.44, name: '相关工作表' });
  bn(s, '网络结构的来源：整机网络为基础代码 GRAM 的默认结构；左右镜像取平均的对称做法见 ReLimb 等；按部件共享参数并变换观测的做法见 MASA。', ML, s._by + 4.15, CW, 0.7);
  bnote(s, '相关工作对比表', '逐格取自论文第 5 版 v5_staging/ch1.md 的相关工作对比表（8 行）。对应“为什么用强化学习”“你的新在哪”。');
}

// ---- B10 已有方法组件
{
  const s = B('B10', '在共享网络上加两个训练组件，训练到 23499 次时更高：\n共享网络不是最好的变体');
  const y0 = s._by;
  tcap(s, '任务归一化优势 + 价值网络层归一化（加在共享网络上，1 次训练），失效 2 个 / 3 个电机', ML, y0, CW);
  table3(s, [
    ['迭代次数', '加组件的版本', '共享网络均值', '共享网络各次的范围', '差值', '结果'],
    ['5000', '0.776 / 0.492', '0.773 / 0.484', '0.745–0.792 / 0.464–0.505', '+0.003 / +0.008', '未超过判别阈值'],
    ['10000', '0.817 / 0.531', '0.815 / 0.528', '0.798–0.839 / 0.521–0.540', '+0.002 / +0.003', '未超过判别阈值'],
    ['14500', '0.828 / 0.560', '0.817 / 0.541', '0.799–0.852 / 0.503–0.579', '+0.011 / +0.019', '未超过判别阈值'],
    ['19000', '0.855 / 0.572', '0.819 / 0.536', '0.813–0.823 / 0.522–0.554', '+0.036 / +0.037', '未超过判别阈值'],
    ['23499', '0.880 / 0.624', '0.798 / 0.513', '0.770–0.815 / 0.459–0.564', '+0.081 / +0.111', '高于（1 次训练，仅作线索）'],
  ], { x: ML, y: y0 + 0.36, colW: [1.1, 1.75, 1.75, 3.0, 1.9, 2.53], fontSize: 14, rowH: 0.4, name: '组件表' });
  txt(s, '其余三个组件：分层优先级回放（加在共享网络上）落在共享网络各次训练的范围内；镜像数据增广、镜像损失（加在整机网络上）在第 5000 次迭代没有高于对称网络。', { x: ML, y: y0 + 2.95, w: CW, h: 0.7, fontSize: 16, name: '其余' });
  bn(s, '参照为共享网络全部独立训练的均值；只与共享网络种子 2 相比时，第 23499 次的差为 +0.065 / +0.060。没有复现某个已发表方法的完整流程来比较。', ML, y0 + 3.75, CW, 0.7);
  bnote(s, '已有方法组件的评测', '逐格取自 RESULTS_DIGEST.CN.md 第七节（读数表 T15）。对应“和已发表的方法比怎么样”。');
}

// ---- B11 未见失效组合
{
  const s = B('B11', '留出的失效组合上，参评网络的成功率下降约 0.01，\n未超过判别阈值');
  fig(s, 'B_probe', ML, s._by + 0.1, 15.5, 9.6);
  const rx = 7.15, rw = W - ML - rx, pr = FD.probe;
  table3(s, [['网络', '见过', '未见', '差值', '阈值'], ...[['leg', '共享网络'], ['sym', '对称网络'], ['fix', '无前后换位的共享网络']].map(([k, n]) => [n, pr[k].seen, pr[k].unseen, pr[k].diff, pr[k].threshold])],
    { x: rx, y: s._by + 0.3, colW: [2.2, 0.75, 0.75, 0.95, 0.88], fontSize: 14, rowH: 0.44, name: '未见组合表' });
  txt(s, '“未见”指已知电机以新的三腿搭配出现；每个电机、每对跨腿电机在训练中都出现过。本评测不含整机网络。', { x: rx, y: s._by + 2.4, w: rw, h: 1.0, fontSize: 16, name: '读法' });
  bn(s, '随机种子 1，10000 次迭代；四条腿选三条、每腿一个失效电机，共 256 种，分两组互相留出；每种网络训练 2 次，仅供参考', ML, s._by + 4.1, CW, 0.7);
  bnote(s, '未见失效组合的小规模评测', '论文第 5 章“未见失效组合”一节。主结果的评测组合在训练时都可能被抽到，不是对未见组合的泛化。');
}

// ---- B12 失效模型与 PPO
{
  const s = B('B12', '失效模型：主动力矩置零并保留被动阻力；\n三种网络用同一套 PPO 设置');
  const y0 = s._by;
  tcap(s, '失效模型', ML, y0, 6);
  txt(s, [
    { text: '失效：电机强度系数置零，主动力矩为零，关节仍可被外力带动', options: { breakLine: true } },
    { text: '被动阻力（滑动时）：τ ≈ −η·ω − τ' }, { text: 'f', options: { subscript: true } }, { text: '·sgn(ω)，ω 为关节角速度', options: { breakLine: true } },
    { text: '训练：η 在 [0, 0.2] N·m·s/rad、τ' }, { text: 'f', options: { subscript: true } }, { text: ' 在 [0, 0.5] N·m 内均匀抽取；评测取上限', options: { breakLine: true } },
    { text: '失效标志：策略输入中对应电机的一位由 0 变为 1', options: { breakLine: true } },
    { text: '两个阻力系数为仿真取值，未经实机辨识' },
  ], { x: ML, y: y0 + 0.42, w: 6.6, h: 3.6, fontSize: 16, paraSpaceAfter: 9, name: '失效模型' });
  const rx = 7.7;
  tcap(s, 'PPO 主要超参数', rx, y0, 4);
  table3(s, [['并行环境数', '4096'], ['每次迭代每环境步数', '24'], ['每次迭代更新', '5 个周期 × 4 个小批量'], ['学习率', '初值 0.001，按 KL 散度自适应'], ['折扣因子 γ', '0.99'], ['GAE 参数 λ', '0.95'], ['裁剪系数 ε', '0.2'], ['熵系数', '0.01']],
    { x: rx, y: y0 + 0.4, colW: [2.4, 2.58], fontSize: 16, rowH: 0.42, header: false, firstColGray: true, name: 'PPO表' });
  bnote(s, '失效模型与被动阻力；PPO 超参数', '取自论文第 3 章“电机失效模型”一节与第 4 章的超参数表。');
}

// ---- B13 观测对齐
{
  const s = B('B13', '同一处失效，在不同的腿计算时落在不同的格');
  fig(s, 'B_align', ML, s._by, 26.0, 7.6);
  const y1 = s._by + cm(7.6) + 0.1;
  table3(s, [
    ['本腿', '视角变换', '第 1 格（本腿）', '第 2 格（对侧）', '第 3 格（同侧）', '第 4 格（对角）', '前后腿标志位'],
    ['左前', '不变', '左前', '右前', '左后', '右后', '0'],
    ['右前', '左右镜像', '右前', '左前', '右后', '左后', '0'],
    ['左后', '前后换位', '左后', '右后', '左前', '右前', '1'],
    ['右后', '左右镜像 + 前后换位', '右后', '左后', '右前', '左前', '1'],
  ], { x: ML, y: y1, colW: [0.9, 2.5, 1.75, 1.75, 1.75, 1.75, 1.63], fontSize: 14, rowH: 0.37, name: '槽位表' });
  bnote(s, '观测对齐的四格排列', '取自论文第 4 章观测对齐一节与图 4-2。腿网络输入 84 维：53 维观测、30 维部署条件向量、1 位前后腿标志位。对应“前后腿结构不一样，怎么共用”。');
}

// ---- B14 本人工作与实验清单
{
  const s = B('B14', '本人完成的工作、沿用的部分与实验清单');
  const y0 = s._by;
  txt(s, [
    { text: '沿用　', options: { color: GRAY } }, { text: '开源代码 GRAM 的仿真环境与 PPO 训练框架', options: { breakLine: true } },
    { text: '本人完成　', options: { color: GRAY } }, { text: '电机失效模型；失效组合的评测集与评测程序；对称网络与共享网络（观测对齐）的实现；公平对照网络；各项检验与换仿真器的评测程序' },
  ], { x: ML, y: y0, w: CW, h: 1.2, fontSize: 16, paraSpaceAfter: 6, name: '分工' });
  table3(s, [
    ['内容', '说明'],
    ['主比较', '共享、对称、整机网络各 ' + NS.leg + '、' + NS.sym + '、' + NS.plain + ' 次独立训练；' + WL.checkpoints + ' 个模型，每个评测 ' + WL.episodes_per_checkpoint + ' 个回合'],
    ['失效信号检验', '延迟 3 档、误报、漏报、两种错位、检测器给出位置'],
    ['未见失效组合', '3 种网络各训练 2 次，互相留出'],
    ['已有方法组件', '4 种配置，各 1 次训练'],
  ], { x: ML, y: y0 + 1.35, colW: [2.4, 9.63], fontSize: 16, rowH: 0.44, name: '实验清单' });
  tcap(s, '三种网络的规模', ML, y0 + 3.75, 6);
  table3(s, [['网络', '策略网络参数量', '每个控制周期的前向次数'], ['整机网络', '198032', '1'], ['对称网络', '198032', '2'], ['共享网络', '208260', '4']],
    { x: ML, y: y0 + 4.08, colW: [1.8, 2.3, 3.3], fontSize: 14, rowH: 0.3, name: '规模表' });
  bnote(s, '本人工作与实验清单', '“沿用 / 本人完成”按论文第 3、4 章整理，请答辩人核对；人工智能工具的使用情况按学校要求写在声明页。训练次数取自读数表 T00，模型数取自 T03。对应“哪些是你自己做的”“计算量大吗”。');
}

// ---- B15 视频的选取方法与代表性
{
  const s = B('B15', '正式视频按事先写定的规则选取；这种结局在同类回合中占少数');
  const y0 = s._by;
  tcap(s, '选片规则（先于选回合和渲染写定）', ML, y0, 7);
  txt(s, [
    { text: '1　档位：失效 3 个电机', options: { breakLine: true } },
    { text: '2　类：150 类中，三种网络在该类上的成功率与各自该档均值之差的绝对值之和最小的一类', options: { breakLine: true } },
    { text: '3　模型：每种网络取该档成功率最接近本网络均值的那一次训练', options: { breakLine: true } },
    { text: '4　回合：三种网络逐机器人配对的回合中，前进速度指令不低于 0.5 m/s，结局为“共享网络行驶成功、两种对照存活但速度不达标”，取编号最小的一个', options: { breakLine: true } },
    { text: '5　不因画面或结局更换类和回合；看不清只调相机' },
  ], { x: ML, y: y0 + 0.36, w: CW, h: 2.5, fontSize: 16, paraSpaceAfter: 7, name: '选取规则' });
  tcap(s, '这个回合的代表性（类：' + CLIP.motors + '）', ML, y0 + 2.95, CW);
  table3(s, [
    ['该类前进速度指令不低于 0.5 m/s 的配对回合', '个数'],
    ['合计', String(CLIP.n_vx)],
    ['三种网络都行驶成功', String(CLIP.n_all_ok)],
    ['三种网络都未存活', String(CLIP.n_all_fall)],
    ['正式视频的结局（共享网络成功，两种对照存活但速度不达标）', String(CLIP.n_target)],
    ['相反的结局（共享网络未成功，对称网络成功）', String(CLIP.n_opp)],
  ], { x: ML, y: y0 + 3.28, colW: [7.2, 1.2], fontSize: 14, rowH: 0.32, name: '代表性表' });
  txt(s, '所用模型在该类 ' + CLIP.n_class + ' 个回合的成功率：' + CLIP.rate.map((v) => v.toFixed(2)).join('、') + '（整机、对称、共享）。正式视频的结局不是该类最常见的组合；统计结论以正式页第 ' + (NINE ? 6 : 7) + ' 页为准。',
    { x: 9.35, y: y0 + 3.3, w: W - ML - 9.35, h: 1.9, fontSize: 16, color: GRAY, name: '说明' });
  bnote(s, '视频的选取方法与代表性', '规则见 07_thesis/media/SELECTION_RULE.md（2026-12-22 定稿，早于选回合和渲染），计数见 07_thesis/media/README.md 第 3.2 节：32 个回合里其余 11 个为另外 8 种结局组合。选回合用的是规则第一级，没有动用退路。三种网络逐机器人配对已核对（失效类、指令、初始状态、随机化参数完全相同）。' + CLIP.seeds + '，机器人编号 ' + CLIP.env + '。对应“视频是不是挑的”。');
}
// ---- B15a–c 备用视频的静帧
const clipPage = (label, ttl, file, line, noteText, video) => {
  const s = B(label, ttl);
  const y0 = s._by, ph = CW * 640 / 2960, pw = CW * 960 / 2960, pg = CW * 40 / 2960;
  ['plain', 'sym', 'leg'].forEach((n, i) => { const x = ML + i * (pw + pg); sw(s, n, x, y0 + 0.06, 0.18); txt(s, NAME[n], { x: x + 0.27, y: y0, w: 3, h: 0.3, fontSize: 18, valign: 'middle', name: '网络名-' + n }); });
  media(s, file, ML, y0 + 0.36, CW, ph, label + ' 末帧（此处可插入 ' + video + '）');
  txt(s, line, { x: ML, y: y0 + 0.36 + ph + 0.2, w: CW, h: 0.8, fontSize: 18, name: '说明' });
  bn(s, '画面为第 15 s 的末帧；Isaac Lab 仿真，1 倍速，连续回合', ML, y0 + 0.36 + ph + 1.1, CW);
  bnote(s, ttl, noteText + ' 需要放视频时，把 07_thesis/media/isaac/defense_v2/' + video + ' 插在静帧的位置（左 ' + ML.toFixed(2) + '、上 ' + (y0 + 0.36).toFixed(2) + '、宽 ' + CW.toFixed(2) + '、高 ' + ph.toFixed(2) + ' 英寸）。');
};
if (A.V2) clipPage('B15a', '相反结局的回合：共享网络速度不达标，对称网络行驶成功', 'V2_last.jpg',
  '与正式视频同一类失效、同一组模型。' + CLIP.n_vx + ' 个候选回合中这样的回合有 ' + CLIP.n_opp + ' 个，取编号最小的一个；这一回合里整机网络未存活。',
  '机器人编号 ' + CLIP.v2.env + '。画面上烧录的结局文字“摔倒”即本稿的“未存活”，按评测规则判定（包括髋、大腿、头部触地或末尾不直立），不一定是整机翻倒。', 'V2_k3opp.mp4');
if (A.V4) clipPage('B15b', '失效 2 个电机的回合：三种网络都行驶成功', 'V4_last.jpg',
  '失效电机：' + CLIP.v4.motors + '。该类前进速度指令不低于 0.5 m/s 的 ' + CLIP.v4.n_vx + ' 个配对回合中，三种网络都成功的有 ' + CLIP.v4.n_all_ok + ' 个；所用模型在该类的成功率为 ' + CLIP.v4.rate.map((v) => pc(v, 0) + '%').join('、') + '（整机、对称、共享）。',
  '机器人编号 ' + CLIP.v4.env + '。类与模型的选法同正式视频（档位换成失效 2 个电机）。', 'V4_k2.mp4');
if (A.V3) {
  const s = B('B15c', '失效 4 个电机的回合：共享网络行驶失败');
  const y0 = s._by, w1 = 4.5, h1 = 3.0;
  media(s, 'V3_t52.jpg', ML, y0, w1, h1, 'V3 第 5.2 s 帧');
  media(s, 'V3_last.jpg', ML + w1 + 0.2, y0, w1, h1, 'V3 末帧');
  txt(s, '第 5.2 s', { x: ML, y: y0 + h1 + 0.05, w: w1, h: 0.26, fontSize: 14, color: GRAY, name: '帧说明1' });
  txt(s, '第 15 s', { x: ML + w1 + 0.2, y: y0 + h1 + 0.05, w: w1, h: 0.26, fontSize: 14, color: GRAY, name: '帧说明2' });
  const rx = ML + 2 * w1 + 0.5, rw = W - ML - rx;
  txt(s, [
    { text: '失效电机：' + CLIP.v3.motors, options: { breakLine: true } },
    { text: '第 ' + CLIP.v3.t_fall + ' s 被评测规则判为失败，之后机身压低，没有继续按指令行驶', options: { breakLine: true } },
    { text: '该类 ' + CLIP.v3.n + ' 个回合：未存活 ' + CLIP.v3.fall + '，行驶成功 ' + CLIP.v3.ok + '，存活但速度不达标 ' + CLIP.v3.slow, options: { color: GRAY } },
  ], { x: rx, y: y0, w: rw, h: 3.0, fontSize: 16, paraSpaceAfter: 10, name: '说明' });
  bn(s, 'Isaac Lab 仿真；只有共享网络一个画面；共享网络在该类的成功率为 ' + pc(CLIP.v3.rate, 0) + '%', ML, y0 + h1 + 0.5, CW);
  bnote(s, '失效 4 个电机、共享网络行驶失败的回合', '机器人编号 ' + CLIP.v3.env + '；计数为指令速度的模不低于 0.5 m/s 的 ' + CLIP.v3.n + ' 个回合，取失败回合中编号最小的一个。评测的判据包括髋、大腿、头部触地或末尾不直立，这一回合末帧看上去是机身压低而不是翻倒，放映时要口头说明。视频文件：07_thesis/media/isaac/defense_v2/V3_k4fail.mp4（960×640，14 s）。统计见 B8。');
}

// ---- B16 未做实机
{
  const s = B('B16', '未做实机实验的原因与后续步骤');
  txt(s, [
    { text: '原因', options: { color: GRAY, breakLine: true } },
    { text: '全部结果来自平地仿真；限于毕业设计周期与实验安全条件，未做实机验证', options: { breakLine: true } },
    { text: '仿真与实机的已知差别', options: { color: GRAY, breakLine: true } },
    { text: '仿真中 16 个电机的力矩上限统一取 23.5 N·m，与厂商给出的分关节数据不同', options: { breakLine: true } },
    { text: '失效电机的被动阻力参数为仿真取值，未经实机辨识', options: { breakLine: true } },
    { text: '检测器使用仿真中的实际力矩加噪声，实机精度未验证', options: { breakLine: true } },
    { text: '后续步骤', options: { color: GRAY, breakLine: true } },
    { text: '标定被动阻力参数，按各电机实际能力设置力矩上限，在实机上选取典型失效组合验证', options: { breakLine: true } },
    { text: '放宽失效位置已知的假设，研究从历史观测中在线估计失效位置的方法' },
  ], { x: ML, y: s._by, w: CW, h: 4.6, fontSize: 18, paraSpaceAfter: 8, name: '正文' });
  bnote(s, '未做实机的原因与后续步骤', '文字取自论文第 6 章“局限”第（1）（2）条与“展望”第（1）（2）条。换仿真器的做法见 B7。');
}

// ---- B17 检测器原理
{
  const s = B('B17', '累积和检测器：比较力矩的预测值与测量值，\n逐个电机判断是否失效');
  table3(s, [
    ['项', '做法'],
    ['参照量', '健康电机的 PD 力矩经力矩—转速限幅后的预测值'],
    ['测量量', '实际施加的力矩加高斯噪声（标准差为力矩上限的 5%），经 2 个控制步的一阶滞后'],
    ['判断', '每个电机独立累加对数似然比，累积和超过门限 h = 20 时置失效标志并锁存'],
    ['生效', '标志从下一个控制步起提供给策略'],
    ['误报', '在无失效数据上为零'],
    ['检出延迟', '中位数 ' + FD.detector.delay_median_s[0] + ' s'],
  ], { x: ML, y: s._by, colW: [1.8, 10.23], fontSize: 16, rowH: 0.5, name: '检测器表' });
  bn(s, '检测器使用仿真中的实际力矩加噪声；实机上能否获得同等精度的力矩估计尚未验证。', ML, s._by + 3.7, CW, 0.4);
  bnote(s, '检测器的原理', '取自论文第 3 章“失效设定的范围”一节。结果见 B6。');
}

// ---- B19 奖励函数
{
  const s = B('B19', '三种网络用同一套奖励函数，共 11 项');
  table3(s, [
    ['项', '内容', '权重'],
    ['水平线速度跟踪', '指令速度与实际速度之差的指数核，σ = 0.5', '+1.0'],
    ['偏航角速度跟踪', '指令与实际偏航角速度之差的指数核，σ = 0.5', '+0.5'],
    ['竖直速度惩罚', '竖直速度的平方', '−2.0'],
    ['横滚与俯仰角速度惩罚', '两个角速度的平方和', '−0.05'],
    ['机身倾斜惩罚', '重力投影水平分量的平方和', '−0.1'],
    ['关节力矩惩罚', '16 个电机力矩的平方和（含轮电机）', '−1×10⁻⁵'],
    ['关节加速度惩罚', '12 个腿关节加速度的平方和', '−2.5×10⁻⁷'],
    ['动作变化率惩罚', '相邻两步动作之差的平方和（16 维）', '−0.01'],
    ['关节位置越限惩罚', '越限距离之和（仅腿关节，软限位为硬限位范围的 0.9）', '−10'],
    ['机身高度偏离惩罚', '机身高度与 0.40 m 之差的平方', '−30'],
    ['不期望接触惩罚', '髋、大腿、小腿、头部中接触力大于 1 N 的部位数', '−1'],
  ], { x: ML, y: s._by, colW: [3.0, 7.4, 1.63], fontSize: 14, rowH: 0.385, name: '奖励表' });
  bnote(s, '奖励函数 11 项', '取自论文第 4 章“奖励函数各项、公式及权重”表；“内容”一列是公式的文字转述，公式见论文。奖励以 GRAM 的 Go2 配置为基础，移植到 Go2-W 时做了四项调整（目标高度 0.40 m、去掉足端腾空项、两项惩罚仅计腿关节、头部加入不期望接触）。');
}

// ================================================================ 写文件
(async () => {
  await pres.writeFile({ fileName: OUT });
  const skill = process.env.PPTX_SKILL;
  if (!skill) throw new Error('请把环境变量 PPTX_SKILL 设为 pptx 技能目录');
  const { applyTheme } = require(path.join(skill, 'scripts', 'apply_theme.js'));
  await applyTheme(OUT, THEME);

  // 后处理：主题字体（西文、东亚都用微软雅黑）；观测对齐页的“出现”动画（单击一次，两个对象同时出现）
  const JSZip = require(require.resolve('jszip', { paths: [require.resolve('pptxgenjs')] }));
  const zip = await JSZip.loadAsync(fs.readFileSync(OUT));
  let th = await zip.file('ppt/theme/theme1.xml').async('string');
  if ((th.match(/<a:ea typeface="[^"]*"\/>/g) || []).length < 2) throw new Error('主题里没有找到东亚字体位');
  th = th.replace(/<a:ea typeface="[^"]*"\/>/g, `<a:ea typeface="${FONT}"/>`).replace(/<a:font script="Hans" typeface="[^"]*"\/>/g, `<a:font script="Hans" typeface="${FONT}"/>`);
  zip.file('ppt/theme/theme1.xml', th);

  const pa = 'ppt/slides/slide' + ANIM_PAGE + '.xml';
  let xa = await zip.file(pa).async('string');
  const ids = ['P5_right', '页底结论'].map((n) => { const m = xa.match(new RegExp('<p:cNvPr id="(\\d+)" name="' + n + '"')); if (!m) throw new Error('观测对齐页找不到 ' + n); return m[1]; });
  let tid = 3;
  const eff = (spid, node) => {
    const c = tid++, d = tid++;
    return `<p:par><p:cTn id="${c}" presetID="1" presetClass="entr" presetSubtype="0" fill="hold" nodeType="${node}"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:set><p:cBhvr><p:cTn id="${d}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="${spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set></p:childTnLst></p:cTn></p:par>`;
  };
  const a = tid++, b = tid++;
  const click = `<p:par><p:cTn id="${a}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="${b}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>${eff(ids[0], 'clickEffect')}${eff(ids[1], 'withEffect')}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>`;
  const timing = `<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>${click}</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>`;
  if (!xa.includes('</p:sld>') || xa.includes('<p:timing>')) throw new Error('观测对齐页结构与预期不符');
  zip.file(pa, xa.replace('</p:sld>', timing + '</p:sld>'));
  for (const n of Object.keys(zip.files)) if (zip.files[n].dir) delete zip.files[n];
  fs.writeFileSync(OUT, await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));

  // 讲稿.md（只由 10 页版改写）
  const main = scripts.filter((r) => !/^B/.test(r[0]));
  const total = main.reduce((x, r) => x + count(r[3]), 0), secs = main.reduce((x, r) => x + r[2], 0);
  const mmss = (t) => Math.floor(t / 60) + ' 分 ' + String(t % 60).padStart(2, '0') + ' 秒';
  fs.writeFileSync(path.join(OUT_DIR, 'build', 'deck_meta_' + (NINE ? '9' : '10') + '.json'), JSON.stringify({ n_main: N_MAIN, anim: ANIM_PAGE, labels: BL, chars: total, secs, assets: A, per_page: main.map((r) => [r[0], r[1], count(r[3]), r[2]]) }, null, 1));
  if (!NINE) {
    const md = ['# 答辩讲稿（第 2.1 版）', '',
      '由 `build/build_deck_v2.js` 生成，与 `答辩PPT_v2.1.pptx` 各页的演讲者备注一致；改讲稿请改脚本后重新生成。稿子依据 `DESIGN_v2.md` 第 5 节。', '',
      '- 正式页 ' + main.length + ' 页，讲稿共 **' + total + ' 字**（只计汉字、字母、数字；括号里的动作提示不计），合计 **' + mmss(secs) + '**。',
      '- 计时算法：每页秒数 = 字数 ÷ 225 × 60（向上取整）＋ 翻页 2 秒；第 5 页点击另加 2 秒。每分钟 220 字时约多 ' + Math.round(total / 220 * 60 - total / 225 * 60) + ' 秒。',
      (A.V1 ? '- 第 6 页含视频：视频 14 秒，边放边讲，另计 6 秒停顿。' : '- 第 6 页目前是没有录像时的稿子。') + '第 9 页目前讲两项检验；公平对照、换仿真器的结果到了再加一句（各约 4 秒），届时按下面的顺序删减以保持在 4 分 40 秒内。',
      '- 超时的删减顺序：第 7 页最后一句（圆点那句，页面上有）→ 第 3 页第二句 → 第 2 页“机器人可能趴下，或者走不动”。仍超时改用 9 页版（`PAGES=9` 重建，系统页并入网络页，约省 15 秒）。', '',
      '| 页 | 内容 | 字数 | 秒数 | 累计 |', '|---|---|---|---|---|'];
    let acc = 0;
    main.forEach((r) => { acc += r[2]; md.push('| ' + r[0] + ' | ' + r[1] + ' | ' + count(r[3]) + ' | ' + r[2] + ' | ' + mmss(acc) + ' |'); });
    md.push('', '## 正式页', '');
    main.forEach((r) => { md.push('### 第 ' + r[0] + ' 页　' + r[1] + '（' + count(r[3]) + ' 字，约 ' + r[2] + ' 秒）', '', r[3], ''); if (r[4]) md.push('> 备注：' + r[4].replace(/\n/g, '\n>\n> '), ''); });
    md.push('## 备用页（不讲，答疑时翻到）', '');
    scripts.filter((r) => /^B/.test(r[0])).forEach((r) => { md.push('- **' + r[0] + '　' + r[1] + '**：' + r[4].replace(/\n/g, ' ')); });
    md.push('');
    fs.writeFileSync(path.join(OUT_DIR, '讲稿.md'), md.join('\n'), 'utf8');
  }
  console.log('written', OUT, '| 正式页', main.length, '| 备用页', BL.length, '| 讲稿', total, '字', secs, '秒 | 素材', JSON.stringify(A));
})().catch((e) => { console.error(e); process.exit(1); });
