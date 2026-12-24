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
const OUT = path.join(OUT_DIR, process.env.OUT_NAME || (NINE ? '答辩PPT_v4.1_9页.pptx' : '答辩PPT_v4.1.pptx'));
const FD = JSON.parse(fs.readFileSync(path.join(HERE, '..', 'figs', 'defense_fig_data.json'), 'utf8'));
const has = (f) => fs.existsSync(path.join(MEDIA, f));
const A = { S1: has('S1_cover.jpg'), S2: has('S2_robot.jpg'), S3: has('S3_parallel.jpg'), S4: has('S4_final.jpg'),
  V1: has('V1_poster.jpg') && has('V1_means.json') && fs.existsSync(path.join(FIG, 'P6_speed.png')),
  V4: has('V4_last.jpg'), V6: has('V6_last.jpg'), V78: has('V7_last.jpg') && has('V8_last.jpg') };
const VID_DIR = path.join(HERE, '..', '..', 'media', 'isaac', 'defense_v2');
const VM = A.V1 ? JSON.parse(fs.readFileSync(path.join(MEDIA, 'V1_means.json'), 'utf8')) : null;
// 录像回合的事实（取自 07_thesis/media/README.md 第 3 节；页面与备注里的相关数字只在这里写一次）
const CLIP = {
  motors: '左前腿髋、左前腿小腿、左后腿小腿', rate: [0.30, 0.36, 0.55],       // 所用模型在该类 100 个回合的行驶成功率（整机、对称、共享）
  n_class: 100, n_vx: 32, n_target: 4, n_all_ok: 12, n_all_fall: 5, n_opp: 3,   // 前进速度指令不低于 0.5 m/s 的 32 个配对回合里的结局计数
  seeds: '整机网络种子 2、对称网络种子 4、共享网络种子 4', env: 2374,
  v4: { motors: '左前腿髋、左前腿大腿', n_vx: 23, n_all_ok: 18, rate: [0.66, 0.75, 0.85], env: 206 },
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
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: ML, y: 2.0, w: 6.85, h: 1.5, fontSize: 40, bold: true, color: INK, align: 'left', valign: 'top', margin: 0, lang: 'zh-CN' }, text: '' } }],
});
pres.defineSlideMaster({
  title: 'CONTENT', background: { color: 'FFFFFF' },
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: ML, y: TY, w: CW, h: 0.6, fontSize: 30, bold: true, color: INK, align: 'left', valign: 'top', margin: 0, lang: 'zh-CN' }, text: '' } }],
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
const CPM = 200;   // 讲稿语速（字/分钟）
const count = (t) => (t.replace(/（[^（）]*）/g, '').match(/[\u4e00-\u9fffA-Za-z0-9]/g) || []).length;
function speak(s, head, pause, text, extra) {
  const sec = Math.ceil(count(text) / CPM * 60) + pause + (s._p === '1' ? 0 : 2);
  s.addNotes([text].concat(extra ? ['', '——备注——', extra] : []).join('\n'));
  scripts.push([s._p, head, sec, text, extra || '']);
}

// ---------------------------------------------------------------- 数据
const M = FD.main.mean, J = FD.main.judge, PP = FD.main.pp, VP = FD.main.vs_plain;
const FC = FD.flag_checks, FM = FD.flag_means, SJ = FD.survival_split.survival.judge;
const WL = FD.workload, LR = FD.longrun, SP = FD.speed_threshold, NS = FD.main.n_seeds;
// 第 7 页页底句：失效 1–4 个电机四档，共享网络最低的一次都高于两种对照最高的一次
[1, 2, 3, 4].forEach((t) => { const sd = FD.main.seeds; if (!(Math.min(...sd.leg[t]) > Math.max(...sd.sym[t], ...sd.plain[t]))) throw new Error('“最低的一次也高于对照最高的一次”在失效 ' + t + ' 个电机时不成立，改第 7 页与讲稿'); });
const pc = (v, d = 1) => (parseFloat(v) * 100 + 1e-9).toFixed(d);          // 0.815 → 81.5
const pd = (v) => { const x = parseFloat(v) * 100; return (x >= 0 ? '+' : '−') + Math.abs(x).toFixed(1); };   // +0.083 → +8.3
const L5 = LR.nets.leg, Sy = LR.nets.sym, Pl = LR.nets.plain;
// “共享网络 5000 次的水平，对称网络约 19000 次才达到相近水平”：对称网络第 14500 次仍低、第 19000 次不低，才成立
['k2', 'k3'].forEach((k) => { if (!(Sy[k].mean[2] < L5[k].mean[0] && Sy[k].mean[3] >= L5[k].mean[0] && Pl[k].mean[4] < L5[k].mean[0])) throw new Error('第 8 页标题不成立：' + k); });
const neg = (t) => String(t).replace(/^-/, '−');
const cn2 = (n) => '零一二三四五六七八九'[n];
const cn = (n) => ({ 8: '八', 9: '九', 10: '十', 19: '十九', 22: '二十二' }[n] || String(n));

const REL = FD.relative, PCL = FD.per_class.by_k, EF = FD.efficiency, KA = ['k1', 'k2', 'k3', 'k4'];
const effR = KA.map((k) => parseFloat(EF.common[k].at5000[1])), effLo = Math.min(...effR).toFixed(1), effHi = Math.max(...effR).toFixed(1);   // 3.4、3.9
const EY = FD.early;       // 共享网络第 10000 次，对称网络第 19000、23499 次
const effMid = '3.5';      // 四档 3.6、3.4、3.5、3.9 的概数
if (!(Math.abs(effR.reduce((a, b) => a + b, 0) / 4 - 3.5) < 0.15)) throw new Error('“约 3.5 倍”不成立');
const cnd = (t) => [...t].map((c) => (c === '.' ? '点' : '零一二三四五六七八九'[+c])).join('');
const P6 = NINE ? 5 : 6, P7 = NINE ? 6 : 7, P8 = NINE ? 7 : 8, P9 = NINE ? 8 : 9;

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
    '各位老师好，我是（姓名），指导教师是（姓名）老师。机器人走着走着，几个电机突然没了力，它还能不能继续走？这就是我的课题。',
    '信息块右列（x = 2.15 英寸处的四个文本框）由答辩人填写；校名、校徽由答辩人自行添加在左上角。' + (A.S1 ? '右侧画面为 Isaac Lab 仿真渲染（共享网络，无失效行驶）。' : ''));
}

// ---- 2 问题
if (!(A.S1 && A.S2 && A.S3 && A.S4 && A.V1)) throw new Error('缺素材：先运行 figs/prep_media_v2.py（第 2.2 版起正式页不再保留无素材的版面，旧版面见 build_deck_v2.0_backup.js）');
{
  const s = newSlide('行驶中任意 1–4 个电机突然失效，机器人仍要按指令行驶');
  const y0 = s._by, ih = 7.0 * 1040 / 1560;
  media(s, 'S2_robot.jpg', ML, y0, 7.0, ih, '机器人近景');
  txt(s, 'Isaac Lab 仿真渲染；红色为失效电机所带动的连杆（示例：3 个电机失效）', { x: ML, y: y0 + ih + 0.06, w: 7.0, h: 0.26, fontSize: 14, color: GRAY, valign: 'middle', name: '题注' });
  const rx = 7.95, rw = W - ML - rx;
  fig(s, 'P2_symbol_s2', rx - 0.28, y0 - 0.12, 9.9, 5.18);
  txt(s, [{ text: '● 轮电机　○ 关节电机　' }, { text: '●', options: { color: RED } }, { text: ' 失效　▲ 车头' }], { x: rx, y: y0 + 1.98, w: rw, h: 0.26, fontSize: 14, color: GRAY, valign: 'middle', name: '符号图例' });
  txt(s, '4 条腿 × 4 个电机 = 16 个电机', { x: rx, y: y0 + 2.4, w: rw, h: 0.4, fontSize: 20, name: '电机数' });
  txt(s, [{ text: String(WL.fault_cases), options: { fontSize: 54, bold: true } }, { text: '　种失效组合', options: { fontSize: 22 } }], { x: rx, y: y0 + 2.7, w: rw, h: 0.95, valign: 'bottom', name: '大数字' });
  txt(s, '失效 1、2、3、4 个：' + FD.combos.per_k.join(' + '), { x: rx, y: y0 + 3.72, w: rw, h: 0.32, fontSize: 16, color: GRAY, name: '分档' });
  txt(s, [{ text: '自适应', options: { color: GRAY, breakLine: true } }, { text: '同一个策略按失效情况调整动作，', options: { breakLine: true } }, { text: '不为每种故障单独训练控制器' }], { x: rx, y: y0 + 4.2, w: rw, h: 0.95, fontSize: 18, name: '自适应' });
  speak(s, '问题', 0,
    '机器人有十六个电机，同时坏一到四个，有两千五百多种组合，逐个训练控制器不现实。所以我让同一个控制程序根据失效情况调整动作，这就是题目里的自适应。不只是不倒，还要按指令继续走。',
    '每条腿三个关节电机（髋、大腿、小腿）加一个轮电机。左图为 Isaac Lab 仿真渲染：红色是失效电机所带动的连杆（' + CLIP.motors + '），与第 ' + P6 + ' 页的视频是同一回合；右上的俯视符号画的是同一组失效，后面各页都用这个符号。准确数字是 2516 种。讲稿里的“控制程序”就是控制策略，一个神经网络。失效标志就是告诉策略“哪几个电机没了力矩”的 16 位信号，下一页的框图里有。\n可能的追问：“自适应体现在哪”——同一个策略读入失效标志并调整动作，不更换控制器，也不在线学习（B11）。“为什么不考虑电机卡死”——本文把范围限定为失去力矩；卡死时关节锁住，动力学不同，需要另外建模和训练（B12）。“同时坏 2 到 4 个，现实中会发生吗”——单个失效更常见；几个电机共用线缆或供电时可能一起出问题，这是工程常识，本文没有统计数据；按失效个数分开统计，是为了看清能力的边界（B8）。');
}

// ---- 3 系统（9 页版并入下一页）
const SYS = '控制器是一个神经网络，读入机器人的状态和失效标志，也就是哪几个电机坏了，输出电机指令，用强化学习训练。主实验直接给出失效标志，也验证了由检测器给出的情况。';
if (!NINE) {
  const s = newSlide('控制器是一个策略网络，每 0.02 s 输出 16 个电机的指令');
  const y0 = s._by - 0.3, ih = 3.62;
  fig(s, 'P3_loop', ML, y0, 18.9, 9.9);
  const ix = W - ML - 4.08;
  media(s, 'S3_parallel.jpg', ix, s._by, 4.08, ih, '并行仿真示意');
  txt(s, '并行仿真示意；红色为失效电机所带动的连杆', { x: ix, y: s._by + ih + 0.04, w: 4.08, h: 0.26, fontSize: 14, color: GRAY, valign: 'middle', name: '题注' });
  // 下方三行：训练、评测、失效标志（来源：论文第 4 章超参数表、第 3 章评测集；55100 取自 combos；延迟取自 T12d）
  [['训练', '强化学习（PPO），4096 台机器人并行；每个回合随机抽取 0–4 个电机失效'],
    ['评测', FD.combos.dev_total + ' 类失效组合，每个模型 ' + FD.combos.episodes_per_model + ' 个回合'],
    ['失效标志', '主比较中直接给出；另用检测器代替，检出延迟的中位数为 ' + FD.detector.delay_median_s[0] + ' s']].forEach(([a, b], i) => {
    const y = 5.52 + i * 0.41;
    txt(s, a, { x: ML, y, w: 1.3, h: 0.36, fontSize: 18, color: GRAY, valign: 'middle', name: '行名-' + a });
    txt(s, b, { x: ML + 1.3, y, w: CW - 1.3, h: 0.36, fontSize: 18, valign: 'middle', name: '行-' + a });
  });
  speak(s, '系统', 0, SYS, '依据：论文第 3、4 章（策略 50 Hz、物理 200 Hz、4096 个并行环境）。右图是拼出的示意场景（从 64 台机器人的俯瞰图中裁出十来台，带红色连杆的是有电机失效的），不是训练时的实际排布；被问到时照实说。下方三行不念。“失效标志主比较中直接给出”就是假定失效位置已知；由检测器给出时的结果在第 10 页有一行，细节见 B6、B17。\n可能的追问：“为什么用强化学习”——失效组合有两千多种，逐个设计控制律工作量大，强化学习可以在仿真里让一个策略覆盖这些组合。“实际机器人上怎么知道哪个电机坏了”——由检测器比较力矩的预测值与测量值，仿真中检出延迟的中位数为 ' + FD.detector.delay_median_s[0] + ' s；实机精度还没有验证（B17）。\n时间有余可加一句：“训练时随机让电机失效，走得好就给奖励。”');
}

// ---- 4 三种网络
{
  const s = newSlide(NINE ? '控制器是一个策略网络，本文比较它的三种结构' : '对照的两种网络把机器人当作整体，\n共享网络让四条腿共用一个腿网络');
  let y = s._by - (NINE ? 0.15 : 0.05);
  if (NINE) { fig(s, 'P4_band', ML, y, 30.56, 2.9); y += cm(2.9) + 0.12; fig(s, 'P4_networks_short', ML, y, 30.56, 8.6); y += cm(8.6); }
  else { fig(s, 'P4_networks', ML, y, 30.56, 10.5); y += cm(10.5); }
  const pm = (v) => (v / 10000).toFixed(1);
  if (y + 0.7 > CY) throw new Error('第 4 页页底放不下');
  txt(s, '策略网络参数量相近（' + pm(198032) + ' 万、' + pm(198032) + ' 万、' + pm(208260) + ' 万）；算法、奖励函数与失效采样方式相同，\n主比较均取第 10000 次迭代；输入方式的影响见第 ' + P9 + ' 页', { x: ML, y: y + (NINE ? 0.05 : 0.13), w: CW, h: 0.66, fontSize: 18, color: GRAY, name: '共同点' });
  const t4 = '我比较了三种结构。整机网络直接算出十六个指令。对称网络把原状态和左右镜像各算一次，取平均。我采用的是共享网络：一个腿网络，四条腿各调用一次，每次看全身，只算本腿的电机。';
  speak(s, '三种网络', 0, NINE ? SYS + t4 : t4, '参数量取自论文第 4 章“对照网络”“共享网络”两节：198032、198032、208260。三种网络并不是处处相同：对称网络与整机网络的失效信息先经编码器成 8 维隐变量，共享网络直接读 30 维向量；探索噪声参数，整机网络 16 个、对称网络 8 个、共享网络 4 个（论文第 4 章，B4）。参数量不含上下文编码器（6664 个参数，共享网络的编码器只供价值网络使用）。\n可能的追问：“每条腿只算自己，四条腿怎么配合”——每次调用都读入整机的状态和四条腿的信息，只是输出限于本腿；训练时整机仍是一个智能体，奖励不按腿拆开。“是不是只因为输入方式不同”——不全是：把对称网络的输入路径和噪声参数化改成相同以后，差距约剩一半，共享网络仍高 4.0 和 5.1 个百分点；余下部分来自哪一项，现有数据不下结论（第 ' + P9 + ' 页、B4）。\n右图：四次调用都读入整机状态，每次把本腿排在第一，只输出本腿的 4 个电机；①–④ 依次为左前、右前、左后、右后，与下一页四格的顺序相同。讲到“四条腿各调用一次”时手指图上的 ①②③④。文献来源在备用页 B9。');
}

// ---- 5 观测对齐（单击一次出现右列与页底一行）
const ANIM_PAGE = pageNo + 1;
{
  const s = newSlide('按本腿视角重排后，不同腿上的同类失效落在输入的同一位置');
  const y0 = s._by - 0.05;
  const ph = 11.0;
  fig(s, 'P5_left', ML, y0, 17.9, ph);
  fig(s, 'P5_right', W - ML - cm(11.63), y0, 11.63, ph);
  const y2 = y0 + cm(ph) + 0.06;
  txt(s, '这样设计，是为了让一条腿上学到的应对也能用于其他腿', { x: ML, y: y2, w: CW, h: 0.42, fontSize: 22, bold: true, valign: 'middle', name: '页底结论' });
  txt(s, '对称网络只能合并左右镜像的情形，共享网络还能把前后腿的同类失效对齐到同一位置', { x: ML, y: y2 + 0.43, w: CW, h: 0.34, fontSize: 18, valign: 'middle', name: '页底补充' });
  cap(s, '每组四格依次为左前、右前、左后、右后腿；共享网络中每条腿都把自己排在第一格，前后腿另用 1 位标志区分');
  speak(s, '观测对齐', 2,
    '为什么共用？比如小腿电机失效，坏在左前腿和右后腿，对整机网络是两种输入，要分别学；对称网络只能合并左右。（点击）共享网络里，每条腿都把自己排在第一格，失效标志就落在同一个位置。这是为了让一条腿学到的应对也能用到其他腿上。',
    '先讲页面上已有的左半（整机网络），单击一次后出现右侧一列与页底一行；被问到“其他三条腿看到什么”时翻 B13，再讲共享网络。说“同一个位置”，不说“同一种输入”：左前腿与右后腿的前后腿标志位不同（0 和 1），见备用页 B13。这页讲设计意图，不说成已证实的结论，也不说“因此成功率更高”。\n可能的追问：“对称网络也能合并左右，你多了什么”——它只能合并左右镜像的情形，我还把前后腿也对齐；取消前后换位，成功率下降 4.8 和 6.4 个百分点，其中失效 2 个时略低于判别阈值（B4a）。“前后腿结构不同，怎么共用”——后腿的观测做前后换位，另加 1 位标志告诉网络这是前腿还是后腿（B13）。');
}

// ---- 6 一个回合
{
  const m = VM.mean_6_20, cmd = VM.cmd;
  if (!(m.leg >= cmd / 2 && m.sym < cmd / 2 && m.plain < cmd / 2)) throw new Error('第 6 页标题与逐步数据不符');
  const s = newSlide('示例回合：共享网络继续行驶，两种对照速度不到指令的一半');
  const y0 = 1.3, ph = CW * 640 / 2960, pw = CW * 960 / 2960, pg = CW * 40 / 2960;
  ['plain', 'sym', 'leg'].forEach((n, i) => { const x = ML + i * (pw + pg); sw(s, n, x, y0 + 0.06, 0.18); txt(s, NAME[n], { x: x + 0.27, y: y0, w: 3, h: 0.3, fontSize: 18, valign: 'middle', name: '网络名-' + n }); });
  s.addMedia({ type: 'video', path: path.join(VID_DIR, 'V1_k3main_r2.mp4'), extn: 'mp4', cover: 'data:image/jpeg;base64,' + fs.readFileSync(path.join(MEDIA, 'V1_poster.jpg')).toString('base64'), x: ML, y: y0 + 0.36, w: CW, h: ph, objectName: 'V1视频' });
  fig(s, 'P6_speed', ML, y0 + 0.36 + ph + 0.22, 30.56, 5.0);
  txt(s, '红色为失效电机所带动的连杆，轮电机未失效；画面角标为此刻速度\n该失效类的行驶成功率：' + ['plain', 'sym', 'leg'].map((n) => NAME[n].slice(0, 2) + ' ' + pc(FD.clip_class.rate[n]) + '%').join('、') + '（各次训练的平均）', { x: ML, y: CY - 0.27, w: CW - 1.2, h: 0.53, fontSize: 14, color: GRAY, valign: 'bottom', name: '图注' });
  const r8 = Math.floor(m.leg / cmd * 10);
  if (!(m.plain / cmd > 0.3 && m.plain / cmd < 0.36 && m.sym / cmd > 0.14 && m.sym / cmd < 0.2)) throw new Error('第 6 页讲稿“三成多、不到两成”不成立');
  speak(s, '一个回合', 6,
    '这是一个示例回合，失效电机和速度指令都相同。（点击播放）第五秒，标红的三个电机失去力矩。两种对照没有倒，但慢了下来；共享网络继续走。（指曲线）此后它的平均速度是指令的' + cn2(r8) + '成多，两种对照只有三成多和不到两成。不倒，而且达到指令的一半，算行驶成功。',
    '视频已嵌入本页（07_thesis/media/isaac/defense_v2/V1_k3main_r2.mp4，2960×640，14 s，内容为第 3–15 s 加末帧定格 2 s；失效发生在播放后第 2 秒）。放映时按一次翻页键或单击，视频开始播放；再按一次翻到下一页。点击后先停一拍，让老师看清失效的瞬间。答辩用机上要提前试放一次；放不出来时直接指静帧和曲线讲，不要等，也可改用 PDF 版。封面图是该视频的末帧（回合第 15 s），画面上的“速度不达标”“行驶成功”与右侧平均速度一栏的用语相同。\n' +
    '回合信息：失效电机为' + CLIP.motors + '；' + CLIP.seeds + '，第 10000 次迭代，机器人编号 ' + CLIP.env + '；指令 ' + cmd.toFixed(2) + ' m/s（斜向行驶，不是正前方；画面里的速度是沿指令方向的速度）；第 6–20 s 平均速度 ' + m.plain.toFixed(2) + '、' + m.sym.toFixed(2) + '、' + m.leg.toFixed(2) + ' m/s。曲线为 0.5 s 滑动平均。画面角标是此刻的瞬时速度，右侧一栏是第 6–20 s 的平均速度，所以两处数字不同（共享网络末帧 0.73，平均 0.87）；被问到时先说这一点。曲线末段共享网络有起伏，全程平均是指令的 85%。页脚的成功率是该失效组合上各次训练的平均，顺序是整机、对称、共享；画面所用的三个模型各自为 30%、36%、55%（整机、对称、共享）。\n' +
    '视频与主结果里，失效标志在失效时刻直接给出（失效位置已知）；由检测器给出的情形见 B5a 和 B6。画面是按评测轨迹逐步回放渲染的，不是评测运行时的实时录像。\n' +
    '可能的追问：“只到指令的八成多，算好吗”——三个电机没了力，标准是达到指令的一半，它达到 ' + Math.round(m.leg / cmd * 100) + '%；同一回合整机、对称网络是 ' + Math.round(m.plain / cmd * 100) + '% 和 ' + Math.round(m.sym / cmd * 100) + '%。“视频是不是挑的”——是特意选的一个能看出差别的回合（共享网络行驶成功、两种对照速度不达标），选法事先写定，见 B15；同类 ' + CLIP.n_vx + ' 个候选回合里这种结局 ' + CLIP.n_target + ' 个，相反的 ' + CLIP.n_opp + ' 个，三种网络都成功的 ' + CLIP.n_all_ok + ' 个（计数在 B15 备注里）。统计结论看下一页。“失效 4 个的情况呢”——先说总体：共享网络平均 ' + pc(M.leg[4]) + '%，多数回合仍不成功，但在三者中最高（B8）；再翻 B15d，那是按结果挑选的示例回合，要主动说明。“整机网络怎么比对称网络快”——这是一个回合；平均下来对称网络更高，见下一页。');
}

// ---- 7 主结果
{
  const s = newSlide('失效 2、3 个电机时，\n共享网络成功率比对称网络高 ' + PP.k2 + ' 和 ' + PP.k3 + ' 个百分点');
  sub(s, '三种网络同样训练 10000 次迭代；比整机网络高 ' + VP.k2.pp + ' 和 ' + VP.k3.pp + ' 个百分点', 1.52);
  fig(s, 'P7_main', ML, 1.86, 30.56, 9.35);
  [['行驶成功', '全程不倒，且失效后平均速度不低于指令的一半'],
    ['逐类比较', PCL.all.n + ' 类失效组合中，' + PCL.all.gt_sym + ' 类（' + Math.round(PCL.all.gt_sym / PCL.all.n * 100) + '%）高于对称网络，' + PCL.all.gt_plain + ' 类（' + Math.round(PCL.all.gt_plain / PCL.all.n * 100) + '%）高于整机网络'],
    ['逐次训练', '失效 1–4 个电机时，共享网络最低的一次训练也高于两种对照最高的一次']].forEach(([a, b], i) => {
    const y = 5.56 + i * 0.4;
    txt(s, a, { x: ML, y, w: 1.3, h: 0.36, fontSize: 18, color: GRAY, valign: 'middle', name: '行名-' + a });
    txt(s, b, { x: ML + 1.3, y, w: CW - 1.3, h: 0.36, fontSize: 18, valign: 'middle', name: '行-' + a });
  });
  cap(s, '平地仿真；每个模型 ' + FD.combos.episodes_per_model + ' 个回合；有效训练 ' + NS.plain + '、' + NS.sym + '、' + NS.leg + ' 次（整机、对称、共享，B1）');
  speak(s, '主结果', 0,
    '失效两个和三个电机时，共享网络的成功率比对称网络分别高' + cn(PP.k2) + '个和' + cn(PP.k3) + '个百分点；失效四个最难，它的成功率约是整机网络的两倍。有电机失效时，它最差的一次训练，也比对照最好的一次训练高。',
    '手指失效 2、3、4 个三组，不要指最左一组：无失效时共享网络并不更高（96.9 对 97.9）。时间有余可先加一句：“每个模型测试五万五千多个回合。”图上的圆点是每一次训练（只画有效训练，次数见页脚；整机网络另有 2 次无效训练，见 B1）；失效组合由 ' + FD.combos.total + ' 种归并、抽取成 ' + FD.combos.dev_total + ' 类。“最低的一次也高于对照最高的一次”在失效 1–4 个四档都成立（脚本有断言）。比整机网络高 19 和 22 个百分点写在副标题里，不念。下方三行，前两行不念。成功的准确定义（论文第 3 章）：整个回合机身、髋、大腿、头部都没有触地，末尾仍直立，并且失效 1 s 以后沿指令方向的平均速度不低于平均指令的一半；平均指令低于 0.2 m/s 的回合不查速度。相对提升（均值之比）在失效 2、3、4 个时为 ' + ['k2', 'k3', 'k4'].map((k) => REL.vs_sym[k].gain + '%').join('、') + '，页面上不写；引用 41.5% 时同时说出 24.4% 对 17.2%。逐类比较比的是各次训练平均后的成功率，分档计数见 B1a。\n' +
    '数据：读数表 T01、T02。未舍入的差：对对称网络 ' + J.k2.diff + '、' + J.k3.diff + '，对整机网络 ' + VP.k2.diff + '、' + VP.k3.diff + '。只看后来补训的两次，差值是 ' + FD.new_seeds_only.k2 + '、' + FD.new_seeds_only.k3 + '。差值、阈值与逐次训练的表在备用页 B1。\n' +
    '可能的追问：“没坏的时候为什么反而低”——低 1.0 个百分点，没有超过判别阈值，两者都在 97% 左右；本文关注的是失效以后。“为什么定在一半”——换成 30% 或 70%，结论不变（B5a）。“失效 4 个只有 24%，有用吗”——这一档还没有解决，但共享网络是三者中最高的，约为整机网络的 ' + parseFloat(REL.vs_plain.k4.ratio).toFixed(1) + ' 倍；事先写定的判别规则只用于失效 2 个和 3 个，这一档只作描述（B8）。“多训练以后还领先吗”——见下一页：对称网络会逐渐追上，这里的领先是同样训练 10000 次时的结果。“整机网络为什么只有 3 次”——训了 5 次，其中 2 次连无失效行驶都没学会，按事先的规则不参与比较（B1）。“2516 种都测了吗”——按左右镜像归并为 1276 类；开发集 ' + FD.combos.dev_total + ' 类、测试集 ' + FD.combos.test_total + ' 类和留出集 216 类合计 ' + (FD.combos.dev_total + FD.combos.test_total + 216) + ' 类都评测过，失效 1–3 个电机的 352 类全部在内（论文第 3 章“失效组合与评测集”）；本页的数是开发集 357 类；评测的组合在训练时都可能被抽到，测试集也是这样，本文没有检验对没见过组合的泛化。');
}

// ---- 8 训练过程
{
  const s = newSlide('共享网络训练 5000 次达到的成功率，\n对称网络约需 ' + effMid + ' 倍的训练');
  if (!KA.every((k) => Math.abs(parseFloat(EY[k].d23499)) <= 0.008)) throw new Error('第 8 页副标题的“≈”不成立');
  sub(s, '失效 1–4 个电机时为 ' + effR.map((v) => v.toFixed(1)).join('、') + ' 倍；共享网络训练 1 万次 ≈ 对称网络 2.35 万次', 1.52);
  fig(s, 'P8_curves', ML, 1.88, 30.56, 10.9);
  const NT = LR.n_by_iter, nt = (i) => ['plain', 'sym', 'leg'].map((n) => NT[n][i]).join('、');
  if (nt(0) !== nt(1) || nt(3) !== nt(4)) throw new Error('第 8 页图注的训练次数分组不成立');
  cap(s, '倍数按五个评测点都有数据的同批训练插值（见 B3a）；图中为全部有效训练的均值');
  const c2 = LR.increments.rows;
  speak(s, '训练效率', 0,
    '共享网络训练五千次达到的水平，对称网络要训练一万七八千次才能达到，大约是三倍半；整机网络到最后也没有达到。训练够久以后，两者相近；共享网络一万次，就和对称网络两万三千多次的水平相当。',
    '横轴是训练迭代次数，以万次为单位（最后一点 2.35 万次，存档编号 23499）；“共享网络 1 万次 ≈ 对称网络 2.35 万次”：共享网络第 10000 次与对称网络第 23499 次，失效 1–4 个时为 ' + KA.map((k) => pc(EY[k].leg10000) + '% 对 ' + pc(EY[k].sym23499) + '%').join('、') + '，相差不超过 0.8 个百分点，有高有低，只说“相当”，不说“高于”；比对称网络第 19000 次，失效 2、3、4 个时高 ' + ['k2', 'k3', 'k4'].map((k) => EY[k].d19000).join('、') + '，两两比较全部为正（不插值，全部有效训练；表在 B3）。只按迭代次数说，不说成训练时间。纵轴不从 0 起。后两个点的训练次数较少；各点的训练次数（整机、对称、共享）：前两点 ' + nt(0) + '，第 14500 次 ' + nt(2) + '，后两点 ' + nt(3) + '。倍数的算法：在对称网络相邻两个读点之间线性插值，取五个读点都有数据的同批训练，失效 1、2、3、4 个分别为 ' + KA.map((k) => EF.common[k].at5000[1]).join('、') + ' 倍；用各读点的全部训练，为 ' + KA.map((k) => EF.all[k].at5000[1]).join('、') + ' 倍。图上圆圈画在全部训练的均值曲线上，标注“约 1.7–1.8 万次”包括两种口径（失效 2 个、3 个：同批 ' + EF.common.k2.at5000[0] + '、' + EF.common.k3.at5000[0] + ' 次，全部 ' + EF.all.k2.at5000[0] + '、' + EF.all.k3.at5000[0] + ' 次）。倍数与所选的水平有关：以共享网络第 10000 次的水平为准，约为 2.3 倍（B3a）。四个倍数是四档失效各自的估计，不是误差范围；两种网络的训练两两计算，失效 2 个时为 ' + EF.pair_range.k2.lo + '–' + EF.pair_range.k2.hi + ' 倍，失效 3 个时为 ' + EF.pair_range.k3.lo + '–' + EF.pair_range.k3.hi + ' 倍。\n' +
    '数据：读数表 T03、T03b（失效 2 个 / 3 个电机，%）。共享网络第 5000 次 ' + pc(L5.k2.mean[0]) + ' / ' + pc(L5.k3.mean[0]) + '；对称网络第 14500 次 ' + pc(Sy.k2.mean[2]) + ' / ' + pc(Sy.k3.mean[2]) + '，第 19000 次 ' + pc(Sy.k2.mean[3]) + ' / ' + pc(Sy.k3.mean[3]) + '；整机网络第 23499 次 ' + pc(Pl.k2.mean[4]) + ' / ' + pc(Pl.k3.mean[4]) + '。第 23499 次共享减对称为 ' + neg(LR.compare['23499'].k2.diff) + '、' + neg(LR.compare['23499'].k3.diff) + '。“相近水平”的分寸：失效 3 个电机时对称网络第 19000 次的 3 次训练里有 2 次仍略低于共享网络第 5000 次的均值。\n' +
    '可能的追问：“判别阈值是多少、怎么定的”——5 个百分点和两倍训练间标准差里较大的那个，在补训之前写定；没有做显著性检验（B1）。“多训练会怎样，对称网络会不会超过你”——会逐渐追上：第 19000 次起差值没有超过判别阈值，第 23499 次对称网络的均值略高（失效 2 个、3 个分别高 ' + pd(-parseFloat(LR.compare['23499'].k2.diff)).slice(1) + '、' + pd(-parseFloat(LR.compare['23499'].k3.diff)).slice(1) + ' 个百分点，也没有超过阈值）；最终谁更高，现有数据答不了。本文的优势在训练效率，以及同样训练 10000 次时的成功率。“共享网络后来为什么反而下降”——它在 10000 次左右已接近平台，后段的下降主要来自其中一次训练（种子 3，第 10000 到 23499 次为 −0.050 / −0.062；种子 2 为 +0.017 / +0.041，种子 4 为 +0.008 / −0.012）；原因没有查清，不下结论（B3）。“后几个点为什么训练次数少”——共享网络种子 1 和对称网络种子 2 是早期训练的，当时只安排到 14500 次（后者是按事先写定的规则从 10000 次延长到 14500 次），后来定的长训练是 23500 次；当时试过接着旧存档往下练，但接续训练的核对没有达到事先定的标准，所以长训练都是从头不中断地练，这两次就停在 14500 次；整机网络种子 2 只训练到 10000 次，道理相同。被追问“是不是挑着停的”：只用训练到底的那几次（共享 2、3、4，对称 1、3、4）重算，差值在第 14500 次为 ' + neg(LR.same_seeds['14500'].k2) + '、' + neg(LR.same_seeds['14500'].k3) + '，第 19000 次 ' + neg(LR.same_seeds['19000'].k2) + '、' + neg(LR.same_seeds['19000'].k3) + '，第 23499 次 ' + neg(LR.same_seeds['23499'].k2) + '、' + neg(LR.same_seeds['23499'].k3) + '，趋势不变；图上第 14500 到 19000 次的收窄有一部分是训练次数变化带来的。“23499 是什么数”——总共训练 23500 次，存档编号从 0 起，所以最后一个存档是第 23499 次（论文第 4 章）。“训练时间也更短吗，每步要算 4 次前向”——按迭代次数比较，没有在受控条件下统计墙钟时间和推理耗时：日志里的计时受服务器上其他任务影响，不能拿来比；前向次数和参数量见第 ' + (NINE ? 3 : 4) + ' 页与 B4。各迭代次数的差值表在备用页 B3。');
}

// ---- 9 检验（第 2.3 版：测试集、换仿真器、统一输入；失效标志与速度标准两项移到 B5a）
const TS = FD.test_set, MJ = FD.mujoco, FA = FD.fair, AB = FD.ablation;
{
  const KS = ['k2', 'k3'];
  const mid = KS.every((k) => FA.nets.sym.mean[k] < FA.nets.fair.mean[k] && FA.nets.fair.mean[k] < FA.nets.leg.mean[k]);
  const half = KS.every((k) => { const r = parseFloat(FA.fair_sym[k].diff) / parseFloat(J[k].diff); return r > 0.4 && r < 0.6; });
  const higher = KS.every((k) => TS.compare[k].pairs === '16/16' && MJ.pairs[k] === '16/16' && parseFloat(TS.compare[k].diff) > 0.05 && parseFloat(MJ.diff[k]) > 0.05);
  if (!mid || !half || !higher || MJ.diverged !== 0 || !KS.every((k) => FA.leg_fair[k].pairs === '12/12') || FA.leg_fair.k2.over || FA.fair_sym.k2.over) throw new Error('第 9 页标题、结论或讲稿不成立');
  const s = newSlide('换失效组合、换仿真器、统一输入后，共享网络仍更高');
  const y0 = s._by - 0.1, pw = cm(9.75), pg = (CW - 3 * pw) / 2, fh = 8.9;
  const u = (d) => pd(d).slice(1);
  const ALLUP = '各次训练两两比较全部更高';   // 依据：上面 16/16、16/16、12/12 的断言
  const panels = [
    ['P9_test', '测试集：换一批失效组合', ALLUP],
    ['P9_mujoco', '换到 MuJoCo，策略不重新训练', ALLUP],
    ['P9_fair', '让对称网络用同样的输入方式', ALLUP],
  ];
  // 图例一行，三幅图共用
  let lx = ML;
  [['plain', '整机网络'], ['sym', '对称网络'], ['fair', '对称网络（统一输入）'], ['leg', '共享网络']].forEach(([n, t]) => {
    s.addShape(pres.shapes.RECTANGLE, { x: lx, y: y0 + 0.05, w: 0.2, h: 0.2, fill: { color: n === 'fair' ? '6C9CC0' : NETC[n] }, line: { type: 'none' }, objectName: '图例-' + n });
    txt(s, t, { x: lx + 0.3, y: y0, w: 1.7, h: 0.3, fontSize: 16, valign: 'middle', wrap: false, name: '图例名-' + n });
    lx += 0.3 + t.length * 16 / 72 + 0.35;
  });
  txt(s, '第 10000 次迭代；行驶成功率（%）', { x: W - ML - 3.08, y: y0, w: 3, h: 0.3, fontSize: 14, color: GRAY, align: 'right', valign: 'middle', name: '纵轴说明' });
  panels.forEach(([f, t, body], i) => {
    const x = ML + i * (pw + pg);
    txt(s, t, { x, y: y0 + 0.5, w: pw + 0.1, h: 0.36, fontSize: 18, valign: 'middle', name: '小标题-' + (i + 1) });
    fig(s, f, x, y0 + 0.95, 9.75, fh);
    txt(s, body, { x, y: y0 + 0.95 + cm(fh) + 0.16, w: pw + 0.1, h: 0.36, fontSize: 18, name: '结论-' + (i + 1) });
  });
  cap(s, '测试集于方法确定后评测，与开发集不重合；统一输入：改用共享网络的输入路径和噪声参数；差值按未舍入的数计算');
  speak(s, '检验', 0,
    '再看三项检验。左边是测试集，方法确定后才评测，共享网络高八个和十三个百分点。中间换成MuJoCo，不重新训练，差距基本保持。右边看一个问题：差距是不是只来自输入方式不同？让对称网络用同样的输入，共享网络仍高四到五个百分点。',
    '测试集与开发集的失效组合都在训练的抽样范围内，被问到时照实说。八个和十三个指失效 2 个和 3 个电机；MuJoCo 中为 6.8 和 9.0 个百分点（Isaac Lab 为 7.9 和 10.0）。指图的顺序：左、中、右，每幅只指橙色数字；差值按未舍入的数计算。\n' +
    '测试集：' + FD.combos.test_total + ' 个失效类，与开发集的 ' + FD.combos.dev_total + ' 类不重合，方法确定以后才评测；这些组合训练时也可能抽到，所以不说“没见过的组合”。事先写定只用失效 3 个电机作判定，失效 2 个只报告；共享减对称 ' + TS.compare.k2.diff + '、' + TS.compare.k3.diff + '，16 组两两比较全部为正（读数表 T14b）。\n' +
    '换仿真器：11 个模型原样放入 MuJoCo，开发集 357 类；共享减对称 ' + MJ.diff.k2 + '、' + MJ.diff.k3 + '，16 组全部为正，比 Isaac Lab 中的 ' + MJ.isaac_diff.k2 + '、' + MJ.isaac_diff.k3 + ' 略小（B7、B7a）。' + MJ.episodes + ' 个回合（主设置加动摩擦设置）中发散 ' + MJ.diverged + ' 个。两者都是刚体仿真，不能据此推断实机表现。\n' +
    '统一输入的对称网络（论文中称“统一输入对称网络”）：它减对称 ' + FA.fair_sym.k2.diff + '、' + FA.fair_sym.k3.diff + '；共享减它 ' + FA.leg_fair.k2.diff + '、' + FA.leg_fair.k3.diff + '，12 组两两比较全部为正（读数表 T06b）。判别阈值 0.05：四个差值里只有共享网络减统一输入的对称网络在失效 3 个时刚过阈值，按事先的规则归为“未定”，所以页面只写数值。\n可能的追问：“统一输入后还剩多少，是不是参数共享带来的”——差距由 ' + J.k2.diff + '、' + J.k3.diff + ' 缩小到约一半，仍有 4.0 和 5.1 个百分点；主比较的差值由两部分相加，大小相近，对应的设计都是共享网络的组成（论文第 5 章“对照与消融”）；余下部分来自哪一项，现有数据不下结论；对称网络（统一输入）和共享网络之间除了参数共享与观测对齐，前向次数和参数量也不同（B4）。输入路径与噪声是同时改的，两者各占多少也分不开；口头只说“输入方式”，噪声写在页脚。\n' +
    '“失效标志不准怎么办”——标志晚到 0.2 s 或由检测器给出，仍高 7 个百分点以上；漏报一个电机时只高 1.7 个百分点，差别不明显，标志漏报或位置错误会使成功率明显下降（B5a、B6；漏报与错位的差值在 B5，成功率在 B5、B5a 备注）。“一半的速度标准是不是凑的”——换成 30% 或 70%，结论不变（B5a）。');
}

// ---- 10 总结
{
  const s = newSlide('有电机失效时，共享网络成功率更高，所需训练更少');
  const y0 = s._by, tx = 2.95, tw = 5.75, rh = 1.27, r0 = (v) => '+' + Math.round(parseFloat(v) * 100);
  // 三条结论：左侧一个最硬的数字，右侧说明
  [['+' + PP.k2 + '、+' + PP.k3, '个百分点', '失效 2、3 个电机时，成功率高于对称网络', '训练 10000 次；失效 4 个时为 ' + pc(M.leg[4]) + '% 对 ' + pc(M.sym[4]) + '%'],
    ['约 ' + effMid + ' 倍', '训练迭代次数', '对称网络达到共享网络第 5000 次水平所需', '整机网络到 2.35 万次仍未达到'],
    [r0(MJ.diff.k2) + '、' + r0(MJ.diff.k3), '个百分点', '换到 MuJoCo、不重新训练，仍高于对称网络', '换失效组合、由检测器给出失效标志，也都更高'],
  ].forEach(([n, u, a, b], i) => {
    const y = y0 + i * rh;
    txt(s, n, { x: ML, y, w: 2.2, h: 0.62, fontSize: 32, bold: true, color: ORANGE, valign: 'middle', name: '数字' + (i + 1) });
    txt(s, u, { x: ML, y: y + 0.62, w: 2.2, h: 0.32, fontSize: 18, color: GRAY, valign: 'middle', name: '单位' + (i + 1) });
    txt(s, a, { x: tx, y, w: tw, h: 0.62, fontSize: 20, valign: 'middle', name: '结论' + (i + 1) });
    txt(s, b, { x: tx, y: y + 0.62, w: tw, h: 0.32, fontSize: 18, color: GRAY, valign: 'middle', name: '补充' + (i + 1) });
  });
  if (FC.detector.k2.cat !== '高于' || FC.detector.k3.cat !== '高于' || !['tq075', 'tq150', 'res0', 'res2'].every((c) => ['k2', 'k3'].every((k) => FD.other_conditions[c][k].pairs === '4/4'))) throw new Error('第 10 页结论不成立');
  media(s, 'S4_final.jpg', W - ML - 3.6, y0 + 0.08, 3.6, 3.6 * 2.6 / 4.1, '共享网络末帧');
  txt(s, '第 ' + P6 + ' 页示例回合：共享网络的末帧', { x: W - ML - 3.6, y: y0 + 0.08 + 3.6 * 2.6 / 4.1 + 0.05, w: 3.6, h: 0.28, fontSize: 14, color: GRAY, valign: 'middle', name: '题注' });
  const row = (a, b, y) => { txt(s, a, { x: ML, y, w: 0.9, h: 0.36, fontSize: 18, color: GRAY, valign: 'middle', name: '行名-' + a }); txt(s, b, { x: ML + 0.9, y, w: CW - 0.9, h: 0.36, fontSize: 18, valign: 'middle', name: '行-' + a }); };
  row('工作', '在开源代码 GRAM 的基础上完成：失效仿真、评测方法、对称网络与共享网络', y0 + 3 * rh + 0.1);
  row('', (NS.leg + NS.sym + NS.plain) + ' 次有效训练，评测约 ' + Math.floor(WL.episodes_total / 10000) + ' 万个回合', y0 + 3 * rh + 0.5);
  row('验证', '已在两个仿真器的平地场景验证；主要结果中失效位置直接给出，另用检测器验证；下一步为实机', y0 + 3 * rh + 0.96);
  speak(s, '总结', 0,
    '有电机失效时，同样训练一万次，共享网络的成功率更高；达到同样水平，需要的训练也更少。我在开源代码的基础上完成失效仿真、评测方法和对称、共享两种网络。已在两个仿真器里得到验证，下一步是上实机。我的汇报完毕，请各位老师批评指正。',
    '“我在开源代码的基础上完成了……”与 B14 的划分一致，要能逐项讲清，并与人工智能工具使用声明保持一致。全部验证都在平地仿真中，主要结果以失效位置已知为前提，没有做实机，被问到时照实说。\n“训练效率高”指用更少的训练迭代达到同样的成功率，按迭代次数比较，未统计墙钟时间；其中多少来自四条腿共用本身，现有数据分不开；继续训练时对称网络会逐渐追上，最终谁更高，现有数据答不了（第 ' + P8 + ' 页、B3）。\n检测器闭环 ' + FC.detector.k2.diff + '、' + FC.detector.k3.diff + ' 取自读数表 T12b（种子 1、2），即分别高 7.9 和 10.6 个百分点，见 B6。差别在失效后能否继续按指令走，不在倒不倒：存活率之差 ' + neg(SJ.k2.diff) + '、' + SJ.k3.diff + '（T05b），见 B2。“方向不变”：失效时刻、力矩上限、被动阻力各 2 种设置，失效 2、3 个时两两比较全部为正（T13b，种子 1、2）；其中力矩上限降为 0.75 倍、失效 2 个时只差 ' + (parseFloat(FD.other_conditions.tq075.k2.diff) * 100).toFixed(1) + ' 个百分点，没过判别阈值，见 B5。\n工作量：主比较 ' + (NS.leg + NS.sym + NS.plain) + ' = ' + NS.plain + ' + ' + NS.sym + ' + ' + NS.leg + ' 次有效训练（整机、对称、共享）；' + WL.checkpoints + ' 个模型存档是这些训练在 5 个迭代次数上的存档中有评测值的（读数表 T03：共享 18、对称 18、整机 12），' + WL.checkpoints + ' × ' + WL.episodes_per_checkpoint + ' = ' + WL.episodes_total + ' 个回合。主比较之外还有统一输入的对称网络 3 次、无前后换位 3 次、无前后标志 2 次、已有方法组件 4 次、提高失效 4 个抽样比例 1 次（B14 备注），没有计入。\n右侧画面是第 ' + P6 + ' 页那个回合里共享网络的末帧。\n可能的追问：“你的创新和工作量是什么”——参数共享的思路不是我提出的；我做的是把它用到跨腿、行驶中突发的多电机失效上，让失效标志也跟着对齐，并建立按失效个数分层的评测，量出它好多少、好在哪、好到什么时候（B9、B14）。“能不能直接上实机”——还不能：阻力参数和力矩上限要先标定，失效标志要由检测器给出，实机精度没有验证（B16）。“失效标志错了怎么办”——标志晚到 0.2 s 或由检测器给出时仍高 7 个百分点以上；漏报一个失效电机时只高 1.7 个百分点，优势不明显，成功率也明显下降（差值在 B5，成功率在 B5、B5a 备注）。');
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

// ---- B1 逐次训练与判别规则
{
  const s = B('B1', '逐次训练的结果：失效 2、3 个电机时，共享网络每次都高于对照');
  const sd = FD.main.seeds, y0 = B1;
  table3(s, [
    ['网络', '有效训练', '无失效', '失效 1 个', '失效 2 个（各次）', '均值', '失效 3 个（各次）', '均值', '失效 4 个'],
    ...['leg', 'sym', 'plain'].map((n) => [NAME[n], NS[n] + ' 次', M[n][0], M[n][1], f3(sd[n][2]), M[n][2], f3(sd[n][3]), M[n][3], M[n][4]]),
  ], { x: ML, y: y0, colW: [1.0, 0.95, 0.8, 1.0, 2.92, 0.72, 2.92, 0.72, 1.0], fontSize: 14, rowH: 0.42, name: '逐次训练表' });
  tcap(s, '共享网络 − 对称网络（第 10000 次迭代）', ML, y0 + 1.95, 6);
  table3(s, [
    ['失效电机数', '差值', '判别阈值', '两两比较为正', '最小的一组', '只用第 3、4 次训练'],
    ['2', J.k2.diff, J.k2.threshold, J.k2.pairs, FD.main.min_pair.k2, FD.new_seeds_only.k2],
    ['3', J.k3.diff, J.k3.threshold, J.k3.pairs, FD.main.min_pair.k3, FD.new_seeds_only.k3],
  ], { x: ML, y: y0 + 2.3, colW: [1.6, 1.3, 1.4, 2.0, 1.7, 3.0], fontSize: 16, rowH: 0.42, name: '差值表' });
  bn(s, '判别规则：差值超过判别阈值（取 0.05 与 2 倍训练间标准差中较大的一个），并且两种网络各次训练两两比较方向一致，才判定为有差别；其余只报告数值。规则在补训第 3、4 次之前定下。', ML, y0 + 3.75, CW, 0.7);
  bn(s, '有效训练：无失效时的成功率不低于 0.90（事先规定）。共享网络和对称网络各 4 次训练全部有效；整机网络训练 5 次，其中 3 次有效，另 2 次为 0.728、0.749，不参与比较。', ML, y0 + 4.45, CW, 0.7);
  cap(s, '差值按未舍入的数计算');
  bnote(s, '逐次训练的主结果、判别规则', '读数表 T01、T02、T04、T16。没有做显著性检验。整机网络另有 2 次训练没有学会无失效行驶（成功率 0.728、0.749，低于 0.90 的下限），按事先的规则不参与比较。对应“差 8 个百分点可靠吗”“整机网络为什么只有 3 次”。');
}

// ---- B1a 逐类统计
{
  const s = B('B1a', '逐类统计：' + PCL.all.n + ' 类失效组合中，' + PCL.all.gt_sym + ' 类共享网络高于对称网络');
  const y0 = s._by - 0.1, rx = 6.35, rw = W - ML - rx;
  fig(s, 'B_classes', ML, y0, 13.6, 12.0);
  table3(s, [['失效', '类数', '高于对称', '高于整机', '高出 10 个\n百分点以上', '低出 10 个\n百分点以上', '中位差'],
    ...KA.concat('all').map((k, i) => { const c = PCL[k]; return [i < 4 ? (i + 1) + ' 个' : '合计', String(c.n), String(c.gt_sym), String(c.gt_plain), String(c.over01), String(c.under01), neg(c.med)]; })],
  { x: rx, y: y0 + 0.1, colW: [0.7, 0.62, 0.95, 0.95, 1.17, 1.17, 0.77], fontSize: 14, rowH: 0.42, name: '逐类表' });
  const HP = FD.hip;
  txt(s, [{ text: '失效 1 个电机时，差距集中在髋电机：两类髋电机失效的成功率平均为 ' + ['leg', 'sym', 'plain'].map((n) => pc(HP.rate[n]) + '%').join('、') + '（共享、对称、整机）；其余 6 类，共享与对称均不低于 94%', options: { breakLine: true } }, { text: '左图每点为一类失效组合，虚线上方为共享网络更高；后三列为共享减对称，中位差的单位是百分点', options: { color: GRAY } }], { x: rx, y: y0 + 3.2, w: rw, h: 1.5, fontSize: 16, paraSpaceAfter: 8, name: '读法' });
  bn(s, '第 10000 次迭代，开发集；各次训练平均后逐类比较', rx, y0 + 4.85, rw, 0.3);
  bnote(s, '逐类统计', '按各次训练合计的成功回合数逐类比较（figs/class_counts_10000.csv）；357 类中 ' + PCL.all.gt_sym + ' 类高于、' + PCL.all.tie_sym + ' 类持平、' + (PCL.all.n - PCL.all.gt_sym - PCL.all.tie_sym) + ' 类低于对称网络。每类每个模型的回合数：失效 1 个为 500，3 个、4 个为 100；2 个的 49 类中 ' + FD.k2_episodes[0] + ' 类为 100，其余 5 类为 1500 或 4100；单类只差几个百分点时不宜单独解读。失效 1 个电机的 8 类里只有 ' + PCL.k1.gt_sym + ' 类高于对称网络，要照实说。平均值高 3.4 个百分点来自髋电机：左前髋 86.4% 对 76.4%，左后髋 90.8% 对 70.9%；其余 6 类两者基本持平（差值 −1.4 到 +0.1 个百分点）。按髋电机分组是看过总体结果后做的进一步分析，只对失效 1 个、2 个成立，失效 3 个时不成立；为什么是髋，没有做机理实验。逐次训练看：' + FD.separated[0] + ' 类上共享网络 4 次训练全部高于对称网络的 4 次，相反的有 ' + FD.separated[1] + ' 类（只限第 10000 次迭代）。对应“是不是只在少数组合上好”。继续训练到第 23499 次时，共享网络只在 357 类中的 124 类高于对称网络，被问到要如实说。');
}

// ---- B2 存活率与行驶成功率
{
  const s = B('B2', '成功率的差距来自失效后能否继续按指令行驶');
  fig(s, 'B_survival', ML, s._by, 30.56, 9.4);
  const yt = s._by + cm(9.4) + 0.15;
  txt(s, [
    { text: '共享网络 − 对称网络：存活率之差 ' + pd(SJ.k2.diff) + '、' + pd(SJ.k3.diff) + ' 个百分点，行驶成功率之差 ' + pd(J.k2.diff) + '、' + pd(J.k3.diff) + ' 个百分点', options: { breakLine: true } },
    { text: '行驶成功 = 存活，并且失效后的平均速度不低于指令的一半', options: { color: GRAY } },
  ], { x: ML, y: yt, w: CW, h: 0.8, fontSize: 18, paraSpaceAfter: 6, name: '读法' });
  bn(s, '第 10000 次迭代；失效 2 个、3 个电机', ML, yt + 0.9, CW, 0.3);
  bnote(s, '存活率与行驶成功率的拆分', '读数表 T05、T05b。存活率之差没有超过判别阈值，即共享网络并不更不容易倒，差别在速度能否达标；要照实说。换成路程更直观：把未存活回合计 0，失效后约 14 s 内沿指令方向的平均行程，失效 3 个时为 ' + FD.travel.k3.join('、') + ' m，失效 4 个时为 ' + FD.travel.k4.join('、') + ' m（共享、对称、整机；第 10000 次迭代，看过总体结果后补算的指标）。对应“好在哪里”“为什么定在一半”。');
}

// ---- B3 各迭代次数的差值
{
  const s = B('B3', '共享网络训练 1 万次，与对称网络 2.35 万次的成功率相当');
  const y0 = s._by;
  tcap(s, '共享网络 − 对称网络（失效 2 个 / 3 个电机）', ML, y0, 6.3);
  const rowsL = [['迭代次数', '差值', '判别阈值', '两两比较为正', '超过阈值']];
  const yn = (e) => (e.cat === '高于' ? '是' : '否');
  LR.iters.forEach((it) => { const c = LR.compare[String(it)]; rowsL.push([it === 23499 ? '23500' : String(it), neg(c.k2.diff) + ' / ' + neg(c.k3.diff), c.k2.threshold + ' / ' + c.k3.threshold, c.k2.pairs + '；' + c.k3.pairs, yn(c.k2) + ' / ' + yn(c.k3)]); });
  table3(s, rowsL.map((r) => r.slice(0, 4)), { x: ML, y: y0 + 0.36, colW: [1.35, 2.1, 1.95, 2.05], fontSize: 14, rowH: 0.4, name: '差值表' });
  const rx = 8.4, inc = LR.increments.rows;
  tcap(s, '行驶成功率：共享网络更早达到', rx, y0, W - ML - rx);
  table3(s, [['', '共享网络\n10000 次', '对称网络\n19000 次', '对称网络\n23500 次'], ...KA.map((k, i) => ['失效 ' + (i + 1) + ' 个', EY[k].leg10000, EY[k].sym19000, EY[k].sym23499])],
    { x: rx, y: y0 + 0.36, colW: [1.05, 1.08, 1.08, 1.07], fontSize: 14, rowH: 0.4, name: '提前量表' });
  bn(s, '各为全部有效训练的平均，未作插值', rx, y0 + 3.0, W - ML - rx, 0.3);
  const rowsI = [];   // 同一次训练第 10000 到 23499 次的变化，第 3.9 版起只写进备注
  ['leg', 'sym', 'plain'].forEach((n) => { [...new Set(inc.filter((r) => r[0] === n).map((r) => r[1]))].forEach((sd_) => {
    const g = (k) => { const r = inc.find((x) => x[0] === n && x[1] === sd_ && x[2] === k); return r ? neg(r[5]) : '—'; };
    rowsI.push([NAME[n], String(sd_), g('k2'), g('k3')]);
  }); });
  bn(s, '主比较取第 10000 次迭代；曲线见正式页第 ' + (NINE ? 7 : 8) + ' 页。', ML, y0 + 3.0, 7.2, 0.9);
  bn(s, '有效训练次数（整机、对称、共享）：\n' + [[0, '前两点 '], [2, '第 14500 次 '], [3, '后两点 ']].map(([i, t]) => t + ['plain', 'sym', 'leg'].map((n) => LR.n_by_iter[n][i]).join('、')).join('，'), ML, y0 + 3.4, 7.45, 0.6);
  bnote(s, '各迭代次数的差值；同一批种子的增量', '差值是否超过判别阈值（失效 2 个 / 3 个）：' + rowsL.slice(1).map((r) => '第 ' + r[0] + ' 次 ' + r[4]).join('，') + '。读数表 T03b、T03c。第 5000–14500 次共享网络高于对称网络，第 19000 次起差值没有超过判别阈值，第 23499 次对称网络的均值略高；主结论限定在第 10000 次迭代。共享网络有一次训练（种子 3）在后段下降，原因没有查清。同一次训练第 10000 到 23499 次的变化（失效 2 个 / 3 个）：' + rowsI.map((r) => r[0] + '种子 ' + r[1] + ' ' + r[2] + ' / ' + r[3]).join('；') + '。右表：共享网络第 10000 次减对称网络第 19000 次为 ' + KA.map((k) => EY[k].d19000 + '（' + EY[k].pairs19000 + ' 为正）').join('、') + '；减第 23499 次为 ' + KA.map((k) => neg(EY[k].d23499)).join('、') + '，有高有低，只说“相当”。页面的 23500 次即存档编号 23499。对应“训练更久呢”。');
}

// ---- B3a 训练效率的估计方法
{
  const s = B('B3a', '达到共享网络第 5000 次的水平，\n对称网络约需 ' + Math.min(...KA.map((k) => +EF.common[k].at5000[1])).toFixed(1) + '–' + effHi + ' 倍的训练');
  const y0 = s._by, c = (e) => (e ? e[0] + '（' + e[1] + ' 倍）' : '23500 次内未达到');
  tcap(s, '以共享网络第 5000 次的行驶成功率为准', ML, y0, 8);
  table3(s, [['失效电机数', '该水平（同批）', '对称网络，同批训练', '对称网络，全部训练', '两两计算的范围', '整机网络'],
    ...KA.map((k, i) => [(i + 1) + ' 个', EF.common[k].level, c(EF.common[k].at5000), c(EF.all[k].at5000), EF.pair_range[k].lo + '–' + EF.pair_range[k].hi + ' 倍' + (EF.pair_range[k].miss ? '*' : ''), '未达到'])],
  { x: ML, y: y0 + 0.36, colW: [1.5, 2.0, 2.5, 2.5, 2.1, 1.43], fontSize: 16, rowH: 0.4, name: '效率表' });
  tcap(s, '以共享网络第 10000 次的行驶成功率为准（同批训练）', ML, y0 + 2.52, 8);
  table3(s, [['', '失效 1 个', '失效 2 个', '失效 3 个', '失效 4 个'], ['对称网络', ...KA.map((k) => c(EF.common[k].at10000).replace('（', '（约 '))]],
    { x: ML, y: y0 + 2.86, colW: [1.7, 2.58, 2.58, 2.58, 2.59], fontSize: 16, rowH: 0.4, name: '效率表2' });
  bn(s, '方法：在对称网络相邻两个读点（5000、10000、14500、19000、23500 次）之间线性插值；同批训练指五个读点都有数据的训练，两种网络各 3 次。两两计算：共享网络 4 次训练第 5000 次的值，分别对对称网络 3 次训练求倍数，共 12 组。' + (KA.some((k) => EF.pair_range[k].miss) ? '* 另有' + KA.map((k, i) => (EF.pair_range[k].miss ? '失效 ' + (i + 1) + ' 个时 ' + EF.pair_range[k].miss + ' 组' : '')).filter(Boolean).join('、') + '到 23500 次仍未达到。' : ''), ML, y0 + 3.8, CW, 1.0);
  bnote(s, '训练效率的估计方法', '只比较迭代次数，未比较训练用时；三种网络每次迭代的采样量相同。读点间隔约 4500 次，倍数为估计值。由读数表 T03 逐次训练的数值插值，与 favourable_analysis/out/s1.txt 核对一致。对应“3.5 倍怎么算的”“误差多大”。正式页的“约 3.5 倍”是四档 3.6、3.4、3.5、3.9 的概数。倍数与所选水平有关：以第 5000 次的水平为准是 3.4–3.9 倍，以第 10000 次的水平为准约 2.3 倍。不用插值的说法：共享网络第 5000 次的水平，失效 1–3 个电机时对称网络在第 14500 到 19000 次之间才达到。');
}

// ---- B4 对称网络（统一输入）
{
  const s = B('B4', '统一输入路径与噪声后，共享网络仍高 ' + pd(FA.leg_fair.k2.diff).slice(1) + ' 和 ' + pd(FA.leg_fair.k3.diff).slice(1) + ' 个百分点');
  const y0 = s._by;
  table3(s, [
    ['', '对称网络', '对称网络（统一输入）', '共享网络'],
    ['失效信息的输入', '经编码器的 8 维隐变量', '直接读 30 维部署条件向量', '直接读 30 维部署条件向量'],
    ['探索噪声参数', '8 个', '4 个（按关节类型）', '4 个'],
    ['策略网络参数量', '198032', '209296', '208260'],
    ['每个控制周期前向次数', '2', '2', '4'],
    ['四条腿共用参数并做观测对齐', '无', '无', '有'],
    ['成功率，失效 2 个 / 3 个', ...['sym', 'fair', 'leg'].map((n) => FA.nets[n].mean.k2 + ' / ' + FA.nets[n].mean.k3 + '（' + FA.nets[n].n + ' 次训练）')],
  ], { x: ML, y: y0, colW: [3.3, 2.7, 3.05, 2.98], fontSize: 14, rowH: 0.36, name: '差别清单' });
  const yd = y0 + 2.75, cell = (r) => [r.k2.diff, r.k3.diff, r.k2.pairs + '，' + r.k3.pairs, (r.k2.over ? '是' : '否') + ' / ' + (r.k3.over ? '是' : '否')];
  tcap(s, '差值', ML, yd, 6);
  const rowsF = [['比较', '失效 2 个', '失效 3 个', '两两比较为正', ''], ['对称网络（统一输入） − 对称网络', ...cell(FA.fair_sym)], ['共享网络 − 对称网络（统一输入）', ...cell(FA.leg_fair)]];
  table3(s, rowsF.map((r) => r.slice(0, 4)),
    { x: ML, y: yd + 0.34, colW: [4.2, 2.4, 2.4, 3.03], fontSize: 14, rowH: 0.36, name: '差值表' });
  bn(s, '第 10000 次迭代，开发集。统一前的差值为 ' + J.k2.diff + '、' + J.k3.diff + '。对称网络（统一输入）的输入路径与探索噪声参数改为与共享网络相同。', ML, yd + 1.6, 10.6, 0.95);
  bnote(s, '统一输入的对称网络：差别清单与成功率', '差值是否超过判别阈值（失效 2 个 / 3 个）：' + rowsF.slice(1).map((r) => r[0] + ' ' + r[4]).join('，') + '。论文中称“统一输入对称网络”。主比较的差值由两部分相加，大小相近，对应的设计都是共享网络的组成。判别阈值为 0.05。统一后的差值约为统一前的一半；余下部分来自哪一项，现有数据不下结论；输入路径与探索噪声同时改动，各自的作用分不开；参数量、前向次数仍有差别。差别清单取自论文第 4 章“对照网络”“共享网络”“消融用变体”三节；成功率与差值取自读数表 T06、T06b。共享网络减对称网络（统一输入）在失效 3 个时为 ' + FA.leg_fair.k3.diff + '，数值上略过阈值，但失效 2 个时没有过，按事先写定的联合规则归为“未定”。对应“是不是只因为输入不同”。');
}

// ---- B4a 结构消融
{
  const g = AB.leg_fix, q = AB.leg_nobit, dz = AB.nets;
  if (g.k2.pairs !== '12/12' || g.k3.pairs !== '12/12' || q.k2.over || q.k3.over || !['k2', 'k3'].every((k) => parseFloat(g[k].diff) > parseFloat(q[k].diff))) throw new Error('B4a 的结论不成立');
  const s = B('B4a', '取消前后换位，成功率下降 ' + pd(AB.leg_fix.k2.diff).slice(1) + ' 和 ' + pd(AB.leg_fix.k3.diff).slice(1) + ' 个百分点');
  fig(s, 'B_ablation', ML, s._by, 16.0, 9.6);
  const rx = 7.45, rw = W - ML - rx;
  const d0 = (n) => { const v = parseFloat(dz.leg.mean.none) - parseFloat(dz[n].mean.none); return (v < 0 ? '−' : '+') + Math.abs(v).toFixed(3); };
  table3(s, [['', '失效 2 个', '失效 3 个'], ...[['共享网络（' + dz.leg.n + ' 次）', 'leg'], ['无前后换位（' + dz.fix.n + ' 次）', 'fix']].map(([t, n]) => [t, dz[n].mean.k2, dz[n].mean.k3]),
    ['共享 − 无前后换位', g.k2.diff, g.k3.diff]],
  { x: rx, y: s._by + 0.1, colW: [2.43, 1.4, 1.4], fontSize: 16, rowH: 0.42, name: '消融表' });
  txt(s, [
    { text: '无前后换位：后腿只做左右镜像，不与前腿换位；保留前后腿标志位' },
  ], { x: rx, y: s._by + 2.42, w: rw, h: 1.7, fontSize: 16, paraSpaceAfter: 8, name: '读法' });
  bn(s, '第 10000 次迭代，开发集；圆点为每一次训练，括号内为训练次数。四格排列见 B13。', ML, s._by + cm(9.6) + 0.15, CW, 0.3);
  bnote(s, '结构消融：前后换位', '判别阈值为 0.05。读数表 T07、T08、T09。无失效时的成功率：共享网络 ' + dz.leg.mean.none + '，无前后换位 ' + dz.fix.mean.none + '，相差 ' + d0('fix') + '。无前后换位：12 组两两比较全部为正，失效 2 个时差值没有过阈值，按事先写定的联合规则归为“未定”。无前后标志（论文未收录）：去掉区分前后腿的 1 位输入，' + dz.nobit.n + ' 次训练，无失效、失效 2 个、3 个时成功率 ' + ['none', 'k2', 'k3'].map((k) => dz.nobit.mean[k]).join('、') + '，共享网络减它为 ' + d0('nobit') + '、' + q.k2.diff + '、' + q.k3.diff + '；失效 2 个、3 个时两两比较为正 ' + q.k2.pairs + '、' + q.k3.pairs + '，差值都没有过阈值，读不出差别，不等于证明标志位没有用。两个变体之间直接相差 ' + (parseFloat(dz.nobit.mean.k2) - parseFloat(dz.fix.mean.k2)).toFixed(3) + '、' + (parseFloat(dz.nobit.mean.k3) - parseFloat(dz.fix.mean.k3)).toFixed(3) + '，也没有超过 0.05，训练次数只有 3 次和 2 次。对应“观测对齐有没有用”。');
}

// ---- B5 敏感性一览
{
  const OC = FD.other_conditions, oc = (k) => OC[k].k2.diff + ' / ' + OC[k].k3.diff;
  if (OC.tq075.k2.over || OC.grid.k2.over || !['tq150', 'res0', 'res2'].every((k) => OC[k].k2.over && OC[k].k3.over)) throw new Error('B5 的“结果”一列不成立');
  const s = B('B5', '改变评测条件后，共享网络与对称网络的差值均为正');
  // 标题的依据：表中所列差值全部为正。是否超过阈值（依次为失效 2 个、3 个）只写进备注
  if (![...['d004', 'd010', 'd020', 'false_alarm', 'miss', 'same_leg', 'mirror', 'detector'].map((k) => FC[k]), ...['tq075', 'tq150', 'res0', 'res2', 'grid'].map((k) => OC[k]), FD.onset_step1, FD.onset_step500, SP['D0.3'], SP['D0.7']].every((e) => parseFloat(e.k2.diff) > 0 && parseFloat(e.k3.diff) > 0)) throw new Error('B5 标题不成立');
  const y1 = (e) => (e.over === undefined ? e.cat === '高于' : e.over);
  const ok = (...es) => { const r = es.map((e) => (y1(e.k2) ? '是' : '否') + ' / ' + (y1(e.k3) ? '是' : '否')); if (new Set(r).size !== 1) throw new Error('B5 同一行的结果不一致'); return r[0]; };
  const rows5 = [
    ['检验', '设置', '共享 − 对称（失效 2 个 / 3 个）', ''],
    ['失效标志延迟', '晚 0.04、0.10、0.20 s 才告知策略', fd('d004') + '；' + fd('d010') + '；' + fd('d020'), ok(FC.d004, FC.d010, FC.d020)],
    ['失效标志误报', '一个健康电机被报为失效', fd('false_alarm'), ok(FC.false_alarm)],
    ['失效标志漏报', '一个失效电机没有报出', fd('miss'), ok(FC.miss)],
    ['失效标志错位', '报到同腿另一电机；报到镜像电机', fd('same_leg') + '；' + fd('mirror'), ok(FC.same_leg, FC.mirror)],
    ['由检测器给出', '用故障检测器的输出代替真实标志', fd('detector'), ok(FC.detector)],
    ['失效时刻', '第 1 步、第 10 s（原为第 5 s）', FD.onset_step1.k2.diff + ' / ' + FD.onset_step1.k3.diff + '；' + FD.onset_step500.k2.diff + ' / ' + FD.onset_step500.k3.diff, ok(FD.onset_step1, FD.onset_step500)],
    ['力矩上限', '降为 0.75 倍', oc('tq075'), ok(OC.tq075)],
    ['', '提高到 1.5 倍', oc('tq150'), ok(OC.tq150)],
    ['被动阻力', '取零；加倍', oc('res0') + '；' + oc('res2'), ok(OC.res0, OC.res2)],
    ['速度指令', '固定网格（原为随机抽取）', oc('grid'), ok(OC.grid)],
    ['速度标准', '指令的 30%、70%（原为 50%）', SP['D0.3'].k2.diff + ' / ' + SP['D0.3'].k3.diff + '；' + SP['D0.7'].k2.diff + ' / ' + SP['D0.7'].k3.diff, ok(SP['D0.3'], SP['D0.7'])],
  ];
  const leg5 = (k) => FM[k].k2.leg.toFixed(3) + ' / ' + FM[k].k3.leg.toFixed(3);
  const off5 = ['速度指令'];   // 论文未收录，只写进备注；漏报、错位两行第 3.9 版起列入页面（只列差值）
  table3(s, rows5.filter((r) => !off5.includes(r[0])).map((r) => r.slice(0, 3)), { x: ML, y: s._by - 0.1, colW: [2.1, 4.2, 5.73], fontSize: 14, rowH: 0.4, name: '敏感性表' });
  bn(s, '第 10000 次迭代；速度标准为全部训练，其余为第 1、2 次训练；失效时刻、力矩上限、被动阻力各行两两比较全部为正', ML, s._by + 4.5, CW, 0.4);
  bnote(s, '敏感性检验全表', '差值是否超过判别阈值（失效 2 个 / 3 个）：' + rows5.slice(1).map((r) => (r[0] || '力矩上限') + '（' + r[1] + '）' + r[3]).join('，') + '；阈值算法见 B1。漏报、错位两行页面只列差值，论文没有列数值；固定指令一项论文未收录，页面不列，差值为：' + rows5.filter((r) => off5.includes(r[0])).map((r) => r[0] + '（' + r[1] + '）' + r[2]).join('，') + '。标志漏报或位置错误会使成功率明显下降：失效 2 个 / 3 个时，共享网络由 ' + leg5('d0') + ' 降到 ' + ['miss', 'same_leg', 'mirror'].map(leg5).join('、') + '（漏报、同腿错位、镜像错位）；出处是本人的评测数据（论文未收录），要照实说。论文 6.2 节局限第 2 条写的是策略依赖外部给出的失效标志、本身不估计失效位置，标志漏报或位置错误会降低行驶成功率。标题只说差值为正，被问到时要补一句：漏报、错位两项差别不明显，力矩减小和固定指令在失效 2 个时没过阈值。读数表 T12b、T13b、T05b。漏报、同腿错位、镜像错位时差值未超过判别阈值；力矩上限降为 0.75 倍时，失效 2 个只差 ' + (parseFloat(OC.tq075.k2.diff) * 100).toFixed(1) + ' 个百分点、没过阈值，失效 3 个过了阈值，按联合规则归为“未定”；固定指令网格同样是“未定”。这几项要如实说。漏报与错位每台机器人只改一个标志。被动阻力原值为 η = 0.2、τc = 0.5，加倍为 0.4、1.0。固定网格：前向 −0.5、0、0.5、1.0 m/s 与侧向 0、±0.5 m/s 的组合。');
}

// ---- B5a 失效标志与速度标准（第 2.2 版的第 9 页）
{
  const dmin = Math.min(...['d020', 'detector'].map((k) => parseFloat(FC[k].k2.diff)));
  const smin = Math.min(...['D0.3', 'D0.5', 'D0.7'].map((k) => parseFloat(SP[k].k2.diff))), smax = Math.max(...['D0.3', 'D0.5', 'D0.7'].map((k) => parseFloat(SP[k].k2.diff)));
  const miss = parseFloat(FC.miss.k2.diff) * 100;
  if (FC.d020.k2.cat !== '高于' || FC.detector.k2.cat !== '高于' || SP['D0.3'].k2.cat !== '高于' || SP['D0.7'].k2.cat !== '高于' || dmin * 100 < 7 || miss >= 2) throw new Error('B5a 标题不成立');
  const s = B('B5a', '失效标志晚到或由检测器给出，共享网络仍高 ' + Math.floor(dmin * 100) + ' 个百分点以上');
  const y0 = s._by, xb = W - ML - cm(11.4), fh = 8.8;
  txt(s, '失效标志的四种情形', { x: ML, y: y0, w: 6.9, h: 0.36, fontSize: 20, valign: 'middle', name: '小标题-a' });
  txt(s, '速度标准取 30%、50%、70%', { x: xb, y: y0, w: cm(11.4), h: 0.36, fontSize: 20, valign: 'middle', name: '小标题-b' });
  fig(s, 'B_flag', ML, y0 + 0.42, 17.6, fh);
  fig(s, 'B_speed', xb, y0 + 0.42, 11.4, fh);
  const yc = y0 + 0.42 + cm(fh) + 0.12;
  txt(s, '误报一个电机时仍高 ' + (parseFloat(FC.false_alarm.k2.diff) * 100).toFixed(1) + ' 个百分点', { x: ML, y: yc, w: 6.93, h: 0.66, fontSize: 18, name: '结论-a' });
  txt(s, '三种标准下均高 ' + pd(smin).slice(1) + '–' + pd(smax).slice(1) + ' 个百分点', { x: xb, y: yc, w: cm(11.4), h: 0.36, fontSize: 18, name: '结论-b' });
  cap(s, '失效 2 个电机，第 10000 次迭代；柱上为共享网络减对称网络（百分点）；左图用其中 2 次有效训练，右图用全部');
  bnote(s, '失效标志不理想、速度标准改变时的比较', '漏报一个电机（本页不画，差值在 B5）：共享网络由 ' + FM.d0.k2.leg.toFixed(3) + ' 降到 ' + FM.miss.k2.leg.toFixed(3) + '，对称网络由 ' + FM.d0.k2.sym.toFixed(3) + ' 降到 ' + FM.miss.k2.sym.toFixed(3) + '，只高 ' + miss.toFixed(1) + ' 个百分点，没有超过判别阈值，差别不明显；标志漏报或位置错误会使成功率明显下降，出处是本人的评测数据（论文未收录），要照实说。论文 6.2 节局限第 2 条写的是策略依赖外部给出的失效标志、本身不估计失效位置，标志漏报或位置错误会降低行驶成功率。误报指另把一个健康电机报为失效，共享网络也降到 ' + FM.false_alarm.k2.leg.toFixed(3) + '。读数表 T12b（种子 1、2）、T05b。检测器为累积和检测器，检出延迟中位数 ' + FD.detector.delay_median_s[0] + ' s（B6、B17）。左图“准确”一组 +8.3 与右图“50%”一组 +7.9、第 ' + (NINE ? 6 : 7) + ' 页的 +8 是同一条件：左图只用了其中两次训练，所以略有不同。失效 3 个电机的差值见 B5，错位的差值在 B5，成功率在 B5 备注。对应“检测不准怎么办”“为什么定在一半”。');
}

// ---- B6 检测器给出失效位置
{
  const s = B('B6', '失效标志由检测器给出时，共享网络仍高于两种对照');
  const row = (lab, key) => [lab, ...['leg', 'sym', 'plain'].map((n) => FM[key].k2[n].toFixed(3) + ' / ' + FM[key].k3[n].toFixed(3)), fd(key), FM[key].k2.diff_plain + ' / ' + FM[key].k3.diff_plain];
  tcap(s, '行驶成功率（失效 2 个 / 3 个电机）', ML, s._by, 8);
  table3(s, [['失效标志的来源', '共享网络', '对称网络', '整机网络', '共享 − 对称', '共享 − 整机'], row('真实标志', 'd0'), row('检测器的输出', 'detector')],
    { x: ML, y: s._by + 0.38, colW: [2.5, 1.9, 1.9, 1.9, 1.9, 1.93], fontSize: 16, rowH: 0.5, name: '检测器表' });
  txt(s, [
    { text: '评测时不向策略提供真实的失效标志，改用累积和检测器的输出。', options: { breakLine: true } },
    { text: '从失效发生到检出的延迟，中位数为 ' + FD.detector.delay_median_s[0] + ' s。', options: { breakLine: true } },
    { text: '检测器的输入为仿真中的力矩加高斯噪声，原理见 B17。' },
  ], { x: ML, y: s._by + 2.35, w: CW, h: 1.8, fontSize: 18, paraSpaceAfter: 8, name: '读法' });
  bn(s, '第 1、2 次训练的平均，第 10000 次迭代；差值按未舍入的数计算', ML, s._by + 4.3, CW);
  bnote(s, '检测器闭环的结果', '读数表 T12b、T12d。检测器用的是仿真中的力矩加噪声，实机上能否得到同等精度的力矩估计没有验证。检测器原理见 B17。对应“实际中怎么知道哪个电机坏了”。');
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
  ], { x: ML, y: s._by + 0.38, colW: [1.9, 2.5, 2.9], fontSize: 14, rowH: 0.5, name: '仿真器差别表' });
  const rx = 8.25, rw = W - ML - rx;
  tcap(s, '读结果的规则（评测前写定）', rx, s._by, rw);
  txt(s, [
    { text: '1　模型在 MuJoCo 中无失效成功率不低于 0.90 才参与比较', options: { breakLine: true } },
    { text: '2　两个仿真器用同一套判别规则', options: { breakLine: true } },
    { text: '3　两个仿真器的成功率并列报告', options: { breakLine: true } },
    { text: '4　不因结果调整物理参数、接口或种子' },
  ], { x: rx, y: s._by + 0.45, w: rw, h: 3.2, fontSize: 16, paraSpaceAfter: 8, name: '规则' });
  bnote(s, '换仿真器：差别表与规则', '取自 05_experiments/sim2sim_mujoco_2026-12-22/SIM2SIM_PLAN.md 第 2、4 节。结果见 B7a。对应“为什么没有做实机”。');
}

// ---- B7a MuJoCo 画面与结果
const MJ_CLIP_OK = true;    // 第 3.8 版：标红已修正（0+8+10），画面换回；false 时只出数据表
if (MJ_CLIP_OK) {
  const s = B('B7a', 'MuJoCo 中的结果：有电机失效时，共享网络仍高于两种对照');
  const y0 = s._by - 0.1, ph = CW * 640 / 2960, pw = CW * 960 / 2960, pg = CW * 40 / 2960, c = MJ.clip;
  ['plain', 'sym', 'leg'].forEach((n, i) => { const x = ML + i * (pw + pg); sw(s, n, x, y0 + 0.06, 0.18); txt(s, NAME[n], { x: x + 0.27, y: y0, w: 3, h: 0.3, fontSize: 18, valign: 'middle', name: '网络名-' + n }); });
  media(s, 'MJ_last.jpg', ML, y0 + 0.34, CW, ph, 'MuJoCo 示例回合第 15 s 的三格画面');
  const yt = y0 + 0.34 + ph + 0.14;
  const row = (t, src, d) => [t, ...['plain', 'sym', 'leg'].map((n) => src[n][2] + ' / ' + src[n][3]), d.k2 + ' / ' + d.k3];
  table3(s, [['成功率（失效 2 个 / 3 个）', '整机网络', '对称网络', '共享网络', '共享 − 对称'], row('Isaac Lab', MJ.isaac, MJ.isaac_diff), row('MuJoCo', MJ.mean, MJ.diff)],
    { x: ML, y: yt, colW: [3.23, 2.2, 2.2, 2.2, 2.2], fontSize: 14, rowH: 0.36, name: 'MuJoCo 结果表' });
  if (c.motors !== '0+8+10' || !(c.speed.leg >= c.cmd / 2 && c.speed.sym < c.cmd / 2 && c.speed.plain < c.cmd / 2)) throw new Error('B7a 的画面说明不成立');
  bn(s, '画面：MuJoCo 中同一失效类（左前髋、左前小腿、左后小腿）的示例回合，第 15 s；该失效类在 MuJoCo 中的成功率为 ' + ['plain', 'sym', 'leg'].map((n) => pc(FD.clip_class.mujoco[n]) + '%').join('、') + '（整机、对称、共享，各次训练的平均）。\n表：第 10000 次迭代，开发集；策略不重新训练，两个仿真器中各 16 组两两比较全部为正。', ML, yt + 1.2, CW, 0.75);
  if (MJ.pairs.k2 !== '16/16' || MJ.pairs.k3 !== '16/16' || J.k2.pairs !== '16/16' || J.k3.pairs !== '16/16') throw new Error('B7a 的配对数不成立');
  const five = (src) => ['plain', 'sym', 'leg'].map((n) => NAME[n] + ' ' + src[n].join('、')).join('；');
  bnote(s, 'MuJoCo 画面与结果', '成功率取自 05_experiments/sim2sim_mujoco_2026-12-22/results/analysis/report.json。五档成功率（无失效、失效 1–4 个）：Isaac Lab ' + five(MJ.isaac) + '；MuJoCo ' + five(MJ.mean) + '。无失效时共享网络略低于对称网络，标题只说有电机失效时。\n画面：与第 ' + (NINE ? 5 : 6) + ' 页是同一失效类、相同的三个模型，但不是同一回合：这里指令 ' + c.cmd + ' m/s，第 ' + (NINE ? 5 : 6) + ' 页指令 ' + VM.cmd.toFixed(2) + ' m/s。本回合第 6–20 s 平均速度为整机 ' + c.speed.plain + '、对称 ' + c.speed.sym + '、共享 ' + c.speed.leg + ' m/s，达标线为指令的一半。红色为失效电机所带动的连杆。机器人编号 ' + c.robot + '，选片规则见 07_thesis/media/mujoco/SELECTION_RULE.md。代表性：该类前进速度指令不低于 0.5 m/s 的 ' + c.n_vx + ' 个回合里，这种结局 ' + c.n_target + ' 个，三种网络都成功 ' + c.n_all_ok + ' 个，共享网络未成功而有对照成功 ' + c.n_leg_fail_ctrl_ok + ' 个；统计结论以表中数据为准。\n差值比 Isaac Lab 中略小，变化来自共享网络低了约 0.01，原因没有做实验区分。逐类看，357 类中有 ' + FD.both_sims[0] + ' 类在两个仿真器里都是共享网络高于对称网络，都相反的有 ' + FD.both_sims[1] + ' 类。两者都是刚体仿真，不能据此推断实机表现。全部 ' + MJ.episodes + ' 个回合（主设置加动摩擦设置）中数值发散 ' + MJ.diverged + ' 个。需要放视频时用 07_thesis/media/mujoco/V1_k3main_mujoco.mp4。对应“换个环境还行不行”。');
} else {
  const s = B('B7a', 'MuJoCo 中的结果：有电机失效时，共享网络仍高于两种对照');
  const y0 = s._by, KS5 = ['无失效', '失效 1 个', '失效 2 个', '失效 3 个', '失效 4 个'];
  const N3_ = ['plain', 'sym', 'leg'];
  if (!N3_.every((n) => MJ.mean[n].length === 5 && MJ.isaac[n].length === 5) || ![1, 2, 3, 4].every((i) => [MJ.mean, MJ.isaac].every((e) => +e.leg[i] > +e.sym[i] && +e.leg[i] > +e.plain[i]))) throw new Error('B7a 的标题不成立');
  const rows = [['仿真器', '网络', ...KS5]];
  [['Isaac Lab', MJ.isaac], ['MuJoCo', MJ.mean]].forEach(([t, src]) => N3_.forEach((n, i) => rows.push([i ? '' : t, NAME[n], ...src[n]])));
  table3(s, rows, { x: ML, y: y0, colW: [2.0, 2.03, 1.6, 1.6, 1.6, 1.6, 1.6], fontSize: 16, rowH: 0.42, name: 'MuJoCo 结果表' });
  tcap(s, '共享网络 − 对称网络', ML, y0 + 3.2, 6);
  table3(s, [['仿真器', '失效 2 个', '失效 3 个', '两两相比为正'], ['Isaac Lab', MJ.isaac_diff.k2, MJ.isaac_diff.k3, J.k2.pairs + '，' + J.k3.pairs], ['MuJoCo', MJ.diff.k2, MJ.diff.k3, MJ.pairs.k2 + '，' + MJ.pairs.k3]],
    { x: ML, y: y0 + 3.56, colW: [2.0, 2.03, 2.0, 2.6], fontSize: 16, rowH: 0.42, name: 'MuJoCo 差值表' });
  bn(s, '第 10000 次迭代，开发集；策略不重新训练；各网络有效训练的平均', ML, y0 + 4.95, CW, 0.3);
  bnote(s, 'MuJoCo 中的结果', '成功率取自 05_experiments/sim2sim_mujoco_2026-12-22/results/analysis/report.json。差值比 Isaac Lab 中略小，变化来自共享网络低了约 0.01，原因没有做实验区分。两者都是刚体仿真，不能据此推断实机表现。全部 ' + MJ.episodes + ' 个回合（主设置加动摩擦设置）中数值发散 ' + MJ.diverged + ' 个。对应“换个环境还行不行”。');
}

// ---- B8 失效 4 个电机
{
  const fall = FD.k4_outcomes.rows.map((r) => Math.round(r[4] * 100));
  const s = B('B8', '失效 4 个电机时，共享网络成功率为 ' + pc(M.leg[4]) + '%，三者中最高');
  fig(s, 'B_k4', ML + 0.8, s._by + 0.1, 26.0, 8.4);
  txt(s, '进一步分析：其中至少 2 个为轮电机的 ' + FD.k4_wheel2.n + ' 类，共享、对称、整机网络分别为 ' + ['leg', 'sym', 'plain'].map((n) => pc(FD.k4_wheel2[n]) + '%').join('、'), { x: ML, y: s._by + 3.65, w: CW, h: 0.4, fontSize: 18, name: '读法' });
  bn(s, '各网络有效训练的平均；第 10000 次迭代，150 类失效 4 个电机的组合。“未存活”包括机身触地被终止、髋/大腿/头触地、末步不直立。各项分别舍入。', ML, s._by + 4.2, CW, 0.7);
  bnote(s, '失效 4 个电机时的回合构成', '读数表 T05d；未存活的占 ' + Math.min(...fall) + '%–' + Math.max(...fall) + '%。这一档的成功率都不高，事先的判别规则不含这一档，只作描述，本文没有专门改进。按轮电机个数分组是看过总体结果后才做的，不属于事先写定的比较，而且只说第 10000 次迭代：这一组的领先到第 23499 次缩小到约 1.5 个百分点。对应“同时坏 4 个电机现实吗”。');
}

// ---- B9 相关工作
{
  const s = B('B9', '相关工作对比：本文针对跨腿、行驶中突发的多电机失效');
  table3(s, [
    ['文献', '机器人', '故障形式', '最多同时故障数', '网络结构', '验证方式'],
    ['Kim 等，2024', '四足', '零力矩/锁死', '1', '关节状态估计器 + 策略网络', '实机'],
    ['Xu 等，2025', '四足', '零力矩', '4', '编码器 + 解码器', '实机（1–2 关节）'],
    ['Zhang P 等，2025', '四足', '零力矩/锁死', '3（单腿内）', '中枢模式发生器 + 两个策略', '实机'],
    ['Wu 等，2026', '四足', '锁死', '6（测试）', '上下文编码器 + 模块化策略', '仿真'],
    ['Li 等，2026', '六足', '零力矩/锁死', '3（单腿内）', '关节级交叉注意力网络', '实机'],
    ['Fu 等，2025', '四足/六足', '零力矩/锁死', '3（六足）', '表征模块 + 前向预测模块', '实机'],
    ['Zhang H 等，2026', 'Go2', '出力退化（含完全失效）', '8', '关节健康估计 + 策略网络', '仿真'],
    ['Sun 等，2026', 'Go2', '零力矩/锁死', '2（同腿内）', '历史编码模块 + 策略网络', '实机'],
    ['ReLimb，2026', '轮足', '肢体截断/零力矩', '4 条腿（按肢体）', '整机网络，左右镜像取平均', '实机'],
    ['本文', 'Go2-W', '零力矩', '4（跨腿、行驶中突发）', '共享网络，失效标志随腿对齐', '仿真'],
  ], { x: ML, y: s._by - 0.1, colW: [1.93, 1.05, 2.32, 2.3, 2.75, 1.68], fontSize: 14, rowH: 0.395, name: '相关工作表' });
  bn(s, '本文把按部件共享参数的思路（见 MASA）用于跨腿、行驶中突发的多电机失效，并让失效标志随腿对齐；整机网络为开源代码 GRAM 的默认结构，对称网络的镜像取平均见 ReLimb 等。', ML, s._by + 4.45, CW, 0.7);
  bnote(s, '相关工作对比表', '前四列与末列取自论文第 1 章的相关工作对比表；年份取自参考文献；“网络结构”一列是对各文献原文的一句话概括，依据的章节为：Kim 等 III-A、III-C（教师、学生两个关节状态估计器加一个共用的策略网络）；Xu 等 III-B（学生策略为编码器加解码器，编码器识别故障类别）；Zhang P 等 III-A、III-B（正常、故障两个策略共同调节中枢模式发生器）；Wu 等 3.3、3.4（上下文编码器推断任务，门控网络给策略的各子模块加权）；Li 等 III-B（每个电机对应一个词元的交叉注意力编码器）；Fu 等 3.1–3.3（对比学习的表征模块与前向预测模块，输出供策略网络使用）；Zhang H 等 IV-B、IV-C（HealthNet 估计各关节健康度，策略以其为条件）；Sun 等 3.4（Ontology-Sense 模块编码短历史，供策略使用）；ReLimb 第 IV 节“Exact left–right equivariance”（对原输入与镜像输入的结果取平均）；本文见论文第 4 章。Sun 等的训练只含单关节失效，两个关节失效是测试时的情形。Xu 等即 AcL，Li 等即 JAT，Zhang P 等即 FT-CPG，Sun 等即 Damage-Aware。Zhang H 等最多同时 8 个关节，个数比本文多，不要说本文的失效个数最多；本文的特点是跨腿、行驶中突发、按失效个数分层评测。对应“为什么用强化学习”“你的新在哪”——答：网络结构的思路不是我提出的；我做的是把它用到跨腿、行驶中突发的多电机失效上，建了评测方法，量出它比对称网络好多少、好在哪、好到什么时候。ROLT 是思路最接近的工作，针对单关节故障；本文针对行驶中任意 1–4 个电机、跨腿的零力矩失效，把失效标志与观测一起按腿重排，并按失效个数分层评测。');
}

// ---- B10 已有方法组件：论文未收录，第 3.5 版起不设页面，数值写进 B14 备注
const rows10 = [
  ['迭代次数', '加组件的版本', '共享网络均值', '共享网络各次的范围', '差值', ''],
  ['5000', '0.776 / 0.492', '0.773 / 0.484', '0.745–0.792 / 0.464–0.505', '+0.003 / +0.008', '否 / 否'],
  ['10000', '0.817 / 0.531', '0.815 / 0.528', '0.798–0.839 / 0.521–0.540', '+0.002 / +0.003', '否 / 否'],
  ['14500', '0.828 / 0.560', '0.817 / 0.541', '0.799–0.852 / 0.503–0.579', '+0.011 / +0.019', '否 / 否'],
  ['19000', '0.855 / 0.572', '0.819 / 0.536', '0.813–0.823 / 0.522–0.554', '+0.036 / +0.037', '否 / 否'],
  ['23499', '0.880 / 0.624', '0.798 / 0.513', '0.770–0.815 / 0.459–0.564', '+0.081 / +0.111', '是 / 是'],
];
const NOTE10 = '已有方法组件（论文未收录具体数值）：任务归一化优势 + 价值网络层归一化加在共享网络上，1 次训练，仅作线索，不下结论。失效 2 个 / 3 个：' + rows10.slice(1).map((r) => '第 ' + r[0] + ' 次 ' + r[1] + '，共享网络均值 ' + r[2] + '（各次范围 ' + r[3] + '），差 ' + r[4] + '，是否超过阈值 ' + r[5]).join('；') + '。只与共享网络种子 2 相比，第 23499 次的差为 +0.065 / +0.060。分层优先级回放加在共享网络上，成功率未高于共享网络；镜像数据增广、镜像损失加在整机网络上，第 5000 次迭代时未高于对称网络。没有复现某个已发表方法的完整流程来比较。逐格取自读数表 T15。分层优先级回放（1 次训练）与共享网络均值之差，失效 2 个 / 3 个：第 5000 次 ' + neg(FD.plr[0][4]) + ' / ' + neg(FD.plr[1][4]) + '，第 10000 次 ' + neg(FD.plr[2][4]) + ' / ' + neg(FD.plr[3][4]) + '；四个读数里有三个低于共享网络各次训练的最小值，不能说“落在范围内”。口头可补充：共享网络不是已知最好的变体。对应“和已发表的方法比怎么样”“对手追上来怎么办”。';

// ---- B11 “自适应”与“实现”落在哪里（第 2.4 版新增，占用原 B11 的编号）
{
  const s = B('B11', '自适应：同一个策略根据失效标志调整动作，\n不为每种故障单独训练控制器');
  const y0 = s._by, d = FM.d0, ms = FM.miss, dt = FM.detector, lw = 8.5;
  if (!(ms.k2.leg < d.k2.leg - 0.2 && dt.k2.cat_plain === '高于')) throw new Error('B11 的文字不成立');
  table3(s, [
    ['题目用语', '本文中的内容'],
    ['自适应', '一个策略覆盖全部评测组合（开发集 ' + FD.combos.dev_total + ' 类），失效后不更换控制器'],
    ['', '策略输入含 16 位失效标志，失效发生后每 0.02 s 按新标志输出指令'],
    ['', '失效标志可由检测器给出，检出延迟的中位数为 ' + FD.detector.delay_median_s[0] + ' s'],
    ['实现', '失效仿真、对称与共享网络、评测程序与 MuJoCo 评测，均在仿真中'],
  ], { x: ML, y: y0, colW: [1.25, lw - 1.25], fontSize: 14, rowH: 0.46, name: '题目对应表' });
  tcap(s, '共享网络的行驶成功率（失效 2 个 / 3 个）', ML, y0 + 2.62, lw);
  const v = (e) => e.k2.leg.toFixed(3) + ' / ' + e.k3.leg.toFixed(3);
  table3(s, [['标志准确', '由检测器给出'], [v(d), v(dt)]], { x: ML, y: y0 + 2.98, colW: [lw / 2, lw / 2], fontSize: 16, rowH: 0.42, name: '标志作用表' });
  bn(s, '第 10000 次迭代，第 1、2 次训练的平均', ML, y0 + 3.95, lw);
  const ih = 2.05, iw = ih * 1.5, ix = W - ML - iw;   // 原图 960×640，等比放置
  [['V1_leg_t4.jpg', '第 4 s：失效前'], ['V1_leg_t8.jpg', '第 8 s：3 个电机失效后，仍在行驶']].forEach(([f, t], i) => {
    const y = y0 + i * (ih + 0.36);
    s.addImage({ path: path.join(MEDIA, f), x: ix, y, w: iw, h: ih, objectName: f, altText: t });
    txt(s, t, { x: ix, y: y + ih + 0.03, w: iw, h: 0.26, fontSize: 14, color: GRAY, valign: 'middle', name: '题注' + (i + 1) });
  });
  bnote(s, '“自适应”和“实现”体现在哪', '口头回答：自适应指同一个策略根据失效标志调整动作，不为每种故障单独训练控制器。同一个策略在 ' + FD.combos.dev_total + ' 类失效组合上评测；漏报一个标志时成功率明显下降（' + v(ms) + '，论文未列数值，差值在 B5），说明策略用到了这个标志（T12b，种子 1、2）。右侧两帧是第 ' + (NINE ? 5 : 6) + ' 页那个示例回合里的共享网络，第 5 s 失效，第 6–20 s 的平均速度为 ' + VM.mean_6_20.leg.toFixed(2) + ' m/s（指令 ' + VM.cmd.toFixed(2) + ' m/s）；只是一个回合，动作具体怎么变没有做统计分析，被追问时照实说。自适应不包括在线学习：部署时网络参数不变。“实现”在仿真中完成，没有做实机（B16）。');
}

// ---- B12 失效模型与 PPO
{
  const s = B('B12', '失效模型：主动力矩置零并保留被动阻力；\n三种网络用同一套 PPO 设置');
  const y0 = s._by;
  tcap(s, '失效模型', ML, y0, 6);
  txt(s, [
    { text: '失效：电机强度系数置零，主动力矩为零，关节仍可被外力带动', options: { breakLine: true } },
    { text: '被动阻力（滑动时）：τ ≈ −η·ω − τ' }, { text: 'c', options: { subscript: true } }, { text: '·sgn(ω)，ω 为关节角速度', options: { breakLine: true } },
    { text: '训练：η 在 [0, 0.2] N·m·s/rad、τ' }, { text: 'c', options: { subscript: true } }, { text: ' 在 [0, 0.5] N·m 内均匀抽取，有失效的回合以 0.30 的概率取上限；评测取上限', options: { breakLine: true } },
    { text: '失效标志：策略输入中对应电机的一位由 0 变为 1', options: { breakLine: true } },
    { text: '两个阻力系数为仿真设定值；取零和加倍时差值仍为正（B5）', options: { breakLine: true } },
    { text: '研究范围：电机失去力矩的失效' },
  ], { x: ML, y: y0 + 0.42, w: 6.6, h: 3.6, fontSize: 16, paraSpaceAfter: 9, name: '失效模型' });
  const rx = 7.7;
  tcap(s, 'PPO 主要超参数', rx, y0, 4);
  table3(s, [['并行环境数', '4096'], ['每次迭代每环境步数', '24'], ['每次迭代更新', '5 个周期 × 4 个小批量'], ['学习率', '初值 0.001，按 KL 散度自适应'], ['折扣因子 γ', '0.99'], ['GAE 参数 λ', '0.95'], ['裁剪系数 ε', '0.2'], ['熵系数', '0.01']],
    { x: rx, y: y0 + 0.4, colW: [2.4, 2.58], fontSize: 16, rowH: 0.42, header: false, firstColGray: true, name: 'PPO表' });
  bnote(s, '失效模型与被动阻力；PPO 超参数', '取自论文第 3 章“电机失效模型”一节与第 4 章的超参数表。摩擦力矩记作 τc，与论文符号一致。两个阻力系数未经实机辨识；电机卡死（关节锁住）、出力下降不在本文范围。对应“为什么不做电机卡死”——答：本文把范围限定为失去力矩，失效后关节仍可被外力带动；卡死时关节锁住，动力学不同，需要另外建模和训练，没有做（论文第 6 章局限）。');
}

// ---- B13 观测对齐
{
  const s = B('B13', '每条腿计算时，都把自己排在第 1 格，其余按相对位置排列');
  fig(s, 'B_align', ML, s._by, 26.0, 7.6);
  const y1 = s._by + cm(7.6) + 0.1;
  table3(s, [
    ['本腿', '视角变换', '第 1 格（本腿）', '第 2 格（对侧）', '第 3 格（同侧）', '第 4 格（对角）', '前后腿标志位'],
    ['左前', '不变', '左前', '右前', '左后', '右后', '0'],
    ['右前', '左右镜像', '右前', '左前', '右后', '左后', '0'],
    ['左后', '前后换位', '左后', '右后', '左前', '右前', '1'],
    ['右后', '左右镜像 + 前后换位', '右后', '左后', '右前', '左前', '1'],
  ], { x: ML, y: y1, colW: [0.9, 2.5, 1.75, 1.75, 1.75, 1.75, 1.63], fontSize: 14, rowH: 0.37, name: '槽位表' });
  bnote(s, '观测对齐的四格排列', '取自论文第 4 章“镜像变换与前后换位”“共享网络”两节与图 4-2。腿网络输入 84 维：53 维观测、30 维部署条件向量、1 位前后腿标志位。对应“前后腿结构不一样，怎么共用”。');
}

// ---- B14 本人工作与实验清单
{
  const s = B('B14', '在开源代码的基础上，完成了失效仿真、评测方法和两种网络');
  const y0 = s._by;
  txt(s, [
    { text: '本课题完成', options: { color: GRAY, breakLine: true } },
    { text: '1　仿真：移植到 16 个电机的 Go2-W，建立电机失效模型', options: { breakLine: true } },
    { text: '2　网络：对称网络、共享网络（观测对齐）与对称网络（统一输入）的实现', options: { breakLine: true } },
    { text: '3　评测：失效组合的评测集与评测程序，各项检验与换仿真器的评测程序', options: { breakLine: true } },
    { text: '4　检测：失效检测器', options: { breakLine: true } },
    { text: '沿用', options: { color: GRAY, breakLine: true } },
    { text: '开源代码 GRAM 的仿真环境与 PPO 训练框架（整机网络为其默认结构）；robot_lab 的 Go2-W 模型' },
  ], { x: ML, y: y0, w: CW, h: 2.6, fontSize: 16, paraSpaceAfter: 5, name: '分工' });
  table3(s, [
    ['内容', '说明'],
    ['主比较', '共享、对称、整机网络各 ' + NS.leg + '、' + NS.sym + '、' + NS.plain + ' 次有效训练；' + WL.checkpoints + ' 个模型，每个评测 ' + WL.episodes_per_checkpoint + ' 个回合'],
    ['统一输入与结构消融', '对称网络（统一输入）、无前后换位的共享网络，各 ' + FA.nets.fair.n + ' 次有效训练'],
    ['测试集与换仿真器', '测试集 ' + FD.combos.test_total + ' 类；MuJoCo 中评测主比较的 ' + (NS.leg + NS.sym + NS.plain) + ' 个模型'],
    ['评测条件检验', '失效标志：延迟 3 档、误报、漏报、错位、由检测器给出；失效时刻、力矩上限、被动阻力、速度标准各 2 种'],
  ], { x: ML, y: y0 + 2.85, colW: [2.4, 9.63], fontSize: 14, rowH: 0.4, name: '实验清单' });
  bnote(s, '本课题工作与实验清单', '“沿用 / 本课题完成”按相对开源代码新增的内容划分，依据代码包与论文第 3、4 章。整机网络是 GRAM 的默认结构，只作对照，不说“我实现了三种网络”；对称网络的镜像平均思路见 ReLimb 等，共享网络按部件共用策略的思路见 MASA。人工智能工具的使用情况，口头说法与声明页保持一致。训练次数取自读数表 T00，模型数取自 T03。以上训练与评测均已完成。三种网络的规模（整机、对称、共享）：策略网络参数量 198032、198032、208260，每个控制周期前向 1、2、4 次（第 ' + (NINE ? 3 : 4) + ' 页、B4）。论文未收录、页面不列的：无前后标志的共享网络 ' + AB.nets.nobit.n + ' 次训练（B4a 备注）；固定速度指令的评测（B5 备注）；已有方法组件 4 种配置，各 1 次；提高失效 4 个电机的抽样比例，1 次。提高失效 4 个的抽样比例（同时减少了失效 0–2 个的抽样）没有改善：失效 2、3、4 个的成功率为 ' + ['k2', 'k3', 'k4'].map((k) => FD.k4_sampling[k].value).join('、') + '，都低于共享网络（T10，1 次训练）。' + NOTE10 + '对应“哪些是你自己做的”“和已发表的方法比怎么样”“计算量大吗”“训练和推理要多久”——最后一问照实答：按迭代次数比较，没有在受控条件下统计用时。');
}

// ---- B15 视频的选取方法与代表性
{
  const s = B('B15', '第 ' + P6 + ' 页的示例回合按事先写定的步骤选取');
  const y0 = s._by;
  tcap(s, '选取步骤（先于选回合和渲染写定）', ML, y0, 7);
  txt(s, [
    { text: '1　档位：失效 3 个电机', options: { breakLine: true } },
    { text: '2　类：150 类中，三种网络的排序与总体一致，且成功率与各自该档均值之差的绝对值之和最小的一类', options: { breakLine: true } },
    { text: '3　模型：每种网络取该档成功率最接近本网络均值的那一次训练', options: { breakLine: true } },
    { text: '4　回合：三种网络逐机器人对应的回合中，前进速度指令不低于 0.5 m/s，结局为“共享网络行驶成功、两种对照速度不达标”（未倒，但平均速度不到指令的一半），取编号最小的一个', options: { breakLine: true } },
    { text: '5　选定后不更换类和回合' },
  ], { x: ML, y: y0 + 0.36, w: CW, h: 2.5, fontSize: 16, paraSpaceAfter: 7, name: '选取规则' });
  tcap(s, '所选失效类的行驶成功率（' + CLIP.motors + '）', ML, y0 + 2.95, CW);
  table3(s, [
    ['', '整机网络', '对称网络', '共享网络'],
    ['本失效类，各次训练的平均', ...['plain', 'sym', 'leg'].map((n) => pc(FD.clip_class.rate[n]) + '%')],
    ['本失效类，视频所用模型', ...CLIP.rate.map((v) => pc(v, 0) + '%')],
    ['失效 3 个电机总体（150 类）', ...['plain', 'sym', 'leg'].map((n) => pc(M[n][3]) + '%')],
  ], { x: ML, y: y0 + 3.32, colW: [4.2, 2.2, 2.2, 2.2], fontSize: 16, rowH: 0.4, name: '成功率表' });
  bnote(s, '视频的选取方法与代表性', '代表性：该类前进速度指令不低于 0.5 m/s 的对应回合共 ' + CLIP.n_vx + ' 个，三种网络都行驶成功 ' + CLIP.n_all_ok + ' 个，都未存活 ' + CLIP.n_all_fall + ' 个，正式视频的这种结局 ' + CLIP.n_target + ' 个，相反的结局（共享网络未成功、对称网络成功）' + CLIP.n_opp + ' 个；所以它不是该类最常见的组合，统计结论以正式页第 ' + P7 + ' 页为准。被问“是不是挑的”照此回答。规则见 07_thesis/media/SELECTION_RULE.md（2026-12-22 定稿，早于选回合和渲染），计数见 07_thesis/media/README.md 第 3.2 节：32 个回合里其余 11 个为另外 8 种结局组合。选回合用的是规则第一级，没有动用退路。三种网络逐机器人对应已核对（失效类、指令、初始状态、随机化参数完全相同）。' + CLIP.seeds + '，机器人编号 ' + CLIP.env + '。规则原文写“存活但速度不达标”，画面与本稿统一简写为“速度不达标”。B15d、B15e 的示例按评测结果挑选，条件见 07_thesis/media/SELECTION_RULE_examples_v2.md。对应“视频是不是挑的”。');
}
// ---- B15b 备用视频的静帧
const clipPage = (label, ttl, file, line, noteText, video) => {
  const s = B(label, ttl);
  const y0 = s._by, ph = CW * 640 / 2960, pw = CW * 960 / 2960, pg = CW * 40 / 2960;
  ['plain', 'sym', 'leg'].forEach((n, i) => { const x = ML + i * (pw + pg); sw(s, n, x, y0 + 0.06, 0.18); txt(s, NAME[n], { x: x + 0.27, y: y0, w: 3, h: 0.3, fontSize: 18, valign: 'middle', name: '网络名-' + n }); });
  media(s, file, ML, y0 + 0.36, CW, ph, label + ' 末帧（此处可插入 ' + video + '）');
  txt(s, line, { x: ML, y: y0 + 0.36 + ph + 0.2, w: CW, h: 0.8, fontSize: 18, name: '说明' });
  bn(s, '画面为第 15 s 的末帧；Isaac Lab 仿真，1 倍速，连续回合', ML, y0 + 0.36 + ph + 1.1, CW);
  bnote(s, ttl, noteText + ' 需要放视频时，把 07_thesis/media/isaac/defense_v2/' + video + ' 插在静帧的位置（左 ' + ML.toFixed(2) + '、上 ' + (y0 + 0.36).toFixed(2) + '、宽 ' + CW.toFixed(2) + '、高 ' + ph.toFixed(2) + ' 英寸）。');
};
if (A.V4) clipPage('B15b', '失效 2 个电机的回合：三种网络都行驶成功', 'V4_last.jpg',
  '失效电机：' + CLIP.v4.motors + '。该类前进速度指令不低于 0.5 m/s 的 ' + CLIP.v4.n_vx + ' 个对应回合中，三种网络都成功的有 ' + CLIP.v4.n_all_ok + ' 个；所用模型在该类的成功率为 ' + CLIP.v4.rate.map((v) => pc(v, 0) + '%').join('、') + '（整机、对称、共享）。',
  '机器人编号 ' + CLIP.v4.env + '。类与模型的选法同正式视频（档位换成失效 2 个电机）。', 'V4_k2.mp4');

// ---- B15d、B15e 三段示例回合：按逐类评测结果挑选（media/SELECTION_RULE_examples_v2.md），选片方式写在备注
const N3 = ['plain', 'sym', 'leg'];
const EXR = (e) => N3.map((n) => pc(e.rate[n]) + '%');
if (!(A.V6 && A.V78)) throw new Error('缺 V6–V8 示例素材：先运行 figs/prep_media_v2.py');
{
  const e = FD.examples.k4, s = B('B15d', '示例回合：失效 4 个电机，共享网络行驶成功');
  const y0 = s._by - 0.1, ph = CW * 816 / 2960;      // 网络名称、失效电机在视频画面内，页面不再重复画
  s.addMedia({ type: 'video', path: path.join(VID_DIR, 'V6_k4_example_labeled.mp4'), extn: 'mp4', cover: 'data:image/jpeg;base64,' + fs.readFileSync(path.join(MEDIA, 'V6_last.jpg')).toString('base64'), x: ML, y: y0, w: CW, h: ph, objectName: 'V6视频' });
  const y1 = y0 + ph + 0.12;
  table3(s, [
    ['', '整机网络', '对称网络', '共享网络'],
    ['本回合第 6–20 s 平均速度（指令 ' + e.cmd + ' m/s）', ...N3.map((n) => e.speed[n] + ' m/s')],
    ['本失效类行驶成功率', ...EXR(e)],
    ['失效 4 个电机总体行驶成功率（150 类）', ...N3.map((n) => pc(M[n][4]) + '%')],
  ], { x: ML, y: y1, colW: [5.4, 2.21, 2.21, 2.21], fontSize: 16, rowH: 0.37, name: '示例数据表' });
  bn(s, '成功率为第 10000 次迭代各次训练的平均', ML, y1 + 1.6, CW, 0.6);
  bnote(s, '示例回合：失效 4 个电机', '失效电机：' + e.motors + '。视频已嵌入本页（07_thesis/media/isaac/defense_v2/V6_k4_example_labeled.mp4，2960×816，14 s，第 3–15 s 加末帧定格 2 s），单击播放。失效组合 ' + e.cls + '；整机网络种子 2、对称网络种子 4、共享网络种子 4，机器人编号 5619；指令几乎正侧向（v_x −0.02、v_y −0.74 m/s）。成功率取自 per_class_dev_10000.csv，MuJoCo 中该类为 ' + N3.map((n) => e.mujoco[n]).join('、') + '（整机、对称、共享）。平均速度由本回合的逐步数据计算。这一段选自共享网络领先幅度较大的失效类，是看过逐类结果后按写明的条件挑出来的，不代表平均水平（07_thesis/media/SELECTION_RULE_examples_v2.md），用来说明共享网络在什么情形下优势明显；被问“是不是挑的”要直接说是，并说明失效 4 个电机时总体是 ' + pc(M.leg[4]) + '%，多数回合仍不成功（B8）。');
}
{
  const s = B('B15e', '示例回合：失效 2 个和 3 个电机，共享网络行驶成功');
  const y0 = s._by, w1 = 8.0, bp = 2.25, ph = w1 * 640 / 2960, pw = w1 * 960 / 2960, pg = w1 * 40 / 2960, rx = ML + w1 + 0.25, rw = W - ML - rx;
  N3.forEach((n, i) => { const x = ML + i * (pw + pg); sw(s, n, x, y0 + 0.06, 0.18); txt(s, NAME[n], { x: x + 0.27, y: y0, w: 2.3, h: 0.3, fontSize: 18, valign: 'middle', name: '网络名-' + n }); });
  [['k2', 'V7_last.jpg', 2], ['k3', 'V8_last.jpg', 3]].forEach(([k, f, kn], i) => {
    const e = FD.examples[k], y = y0 + 0.36 + i * bp;
    media(s, f, ML, y, w1, ph, k + ' 示例末帧');
    txt(s, '失效 ' + kn + ' 个电机：\n' + e.motors, { x: rx, y, w: rw, h: 0.55, fontSize: 14, bold: true, name: k + ' 失效电机' });
    table3(s, [
      ['', '整机', '对称', '共享'],
      ['平均速度', ...N3.map((n) => e.speed[n])],
      ['本类成功率', ...EXR(e)],
      ['总体成功率', ...N3.map((n) => pc(M[n][kn]) + '%')],
    ], { x: rx, y: y + 0.56, colW: [1.35, 0.81, 0.81, 0.81], fontSize: 14, rowH: 0.36, name: k + ' 数据表' });
  });
  bn(s, '画面为第 15 s；成功率为第 10000 次迭代各次训练的平均；平均速度取第 6–20 s，单位 m/s，指令为 ' + FD.examples.k2.cmd + '（失效 2 个）和 ' + FD.examples.k3.cmd + ' m/s（失效 3 个）', ML, y0 + 0.36 + 2 * bp - 0.08, CW, 0.56);
  bnote(s, '示例回合：失效 2 个和 3 个电机', '两个回合中整机、对称网络都没有倒，但速度不达标；共享网络行驶成功。失效组合 ' + FD.examples.k2.cls + '（机器人编号 1581，种子 2、2、3）和 ' + FD.examples.k3.cls + '（机器人编号 808，种子 2、4、4）。这两段同 B15d 一样，是按逐类评测结果从共享网络领先幅度较大的失效类中挑选的示例，不代表平均水平，条件见 07_thesis/media/SELECTION_RULE_examples_v2.md；“总体成功率”是该档全部失效类的平均。视频文件：07_thesis/media/isaac/defense_v2/V7_k2_example.mp4、V8_k3_example.mp4。');
}

// ---- B16 未做实机
{
  const s = B('B16', '从仿真到实机：需要完成的步骤');
  txt(s, [
    { text: '验证方式', options: { color: GRAY, breakLine: true } },
    { text: '已在 Isaac Lab 与 MuJoCo 两个仿真器的平地场景验证', options: { breakLine: true } },
    { text: '实机上需要完成', options: { color: GRAY, breakLine: true } },
    { text: '1　力矩上限：按厂商的分关节数据设置（仿真中 16 个电机统一取 23.5 N·m）', options: { breakLine: true } },
    { text: '2　被动阻力：在实机上辨识失效电机的两个阻力系数（仿真中为设定值）', options: { breakLine: true } },
    { text: '3　检测器：标定力矩估计（仿真中使用实际力矩加噪声）', options: { breakLine: true } },
    { text: '后续步骤', options: { color: GRAY, breakLine: true } },
    { text: '在实机上选取典型失效组合验证', options: { breakLine: true } },
    { text: '研究从历史观测中在线估计失效位置的方法' },
  ], { x: ML, y: s._by, w: CW, h: 4.6, fontSize: 18, paraSpaceAfter: 8, name: '正文' });
  bnote(s, '实机验证的安排与后续步骤', '全部结果来自平地仿真，没有做实机验证；检测器的实机精度没有验证。被问“为什么没有做实机”时：开题时把实机验证列为条件允许时开展的内容；研究中期估算过，加入实机验证还需约 3 至 6 周；本文完成了仿真和换仿真器的验证，实机作为后续工作。只说这些有记录的安排，不另编原因；换仿真器不能代替实机。后续步骤取自论文第 6 章“展望”第（1）（2）条；力矩上限一条见论文第 2 章：仿真中统一取 23.5 N·m，与厂商给出的分关节数据不同，被问到时照实说。换仿真器的做法与结果见 B7、B7a。');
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
  bn(s, '仿真中的检测结果；对行驶成功率的影响见 B6', ML, s._by + 3.7, CW, 0.4);
  bnote(s, '检测器的原理', '取自论文第 3 章“电机失效模型”一节中“失效标志的序贯检测”一段。检测器使用仿真中的实际力矩加噪声；实机上能否获得同等精度的力矩估计尚未验证。结果见 B6。');
}

// ---- B18 奖励函数
{
  const s = B('B18', '三种网络用同一套奖励函数，共 11 项');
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
  const ids = ['P5_right', '页底结论', '页底补充'].map((n) => { const m = xa.match(new RegExp('<p:cNvPr id="(\\d+)" name="' + n + '"')); if (!m) throw new Error('观测对齐页找不到 ' + n); return m[1]; });
  let tid = 3;
  const eff = (spid, node) => {
    const c = tid++, d = tid++;
    return `<p:par><p:cTn id="${c}" presetID="1" presetClass="entr" presetSubtype="0" fill="hold" nodeType="${node}"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:set><p:cBhvr><p:cTn id="${d}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="${spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set></p:childTnLst></p:cTn></p:par>`;
  };
  const a = tid++, b = tid++;
  const click = `<p:par><p:cTn id="${a}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="${b}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>${eff(ids[0], 'clickEffect')}${ids.slice(1).map((d) => eff(d, 'withEffect')).join('')}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>`;
  const timing = `<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>${click}</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>`;
  if (!xa.includes('</p:sld>') || xa.includes('<p:timing>')) throw new Error('观测对齐页结构与预期不符');
  zip.file(pa, xa.replace('</p:sld>', timing + '</p:sld>'));
  // 两个视频页（示例回合页、B15d）：单击（或翻页键）播放视频，播完停在末帧
  const wireVideo = async (page, vname, VID, descr) => {
  const pv = 'ppt/slides/slide' + page + '.xml';
  let xv = await zip.file(pv).async('string');
  // pptxgenjs 给视频的编号会与页内其他对象重复，换成不重复的编号，时间线才指得准
  xv = xv.replace(new RegExp('<p:cNvPr id="\\d+" name="' + vname + '">'), `<p:cNvPr id="${VID}" name="${vname}" descr="${descr}">`);
  // 封面图是 JPEG，pptxgenjs 写成了 .png 后缀，改正
  const pr = 'ppt/slides/_rels/slide' + page + '.xml.rels';
  let xr = await zip.file(pr).async('string');
  const rid = xv.slice(xv.indexOf('name="' + vname + '"')).match(/<a:blip r:embed="(rId\d+)"/)[1];
  const old = xr.match(new RegExp('Id="' + rid + '"[^>]*Target="../media/([^"]+)\\.png"'))[1];
  zip.file('ppt/media/' + old + '.jpeg', await zip.file('ppt/media/' + old + '.png').async('nodebuffer')); zip.remove('ppt/media/' + old + '.png');
  zip.file(pr, xr.replace(old + '.png', old + '.jpeg'));
  const mv = xv.match(new RegExp('<p:cNvPr id="(' + VID + ')" name="' + vname + '"'));
  if (!mv || xv.includes('<p:timing>') || !xv.includes('<a:videoFile')) throw new Error('示例回合页的视频结构与预期不符');
  const tgt = `<p:tgtEl><p:spTgt spid="${mv[1]}"/></p:tgtEl>`;
  const vt = `<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst><p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="5" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="clickEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="6" dur="14000" fill="hold"/>${tgt}</p:cBhvr></p:cmd></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq><p:video><p:cMediaNode vol="80000"><p:cTn id="7" fill="hold" display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn>${tgt}</p:cMediaNode></p:video></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>`;
  zip.file(pv, xv.replace('</p:sld>', vt + '</p:sld>'));
  };
  await wireVideo(P6, 'V1视频', '901', '示例回合视频：失效 3 个电机，整机、对称、共享网络');
  await wireVideo(N_MAIN + BL.indexOf('B15d') + 1, 'V6视频', '902', '示例回合视频：失效 4 个电机，整机、对称、共享网络');
  for (const n of Object.keys(zip.files)) if (zip.files[n].dir) delete zip.files[n];
  fs.writeFileSync(OUT, await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));

  // 讲稿.md（只由 10 页版改写）
  const main = scripts.filter((r) => !/^B/.test(r[0]));
  const total = main.reduce((x, r) => x + count(r[3]), 0), secs = main.reduce((x, r) => x + r[2], 0);
  const mmss = (t) => Math.floor(t / 60) + ' 分 ' + String(t % 60).padStart(2, '0') + ' 秒';
  fs.writeFileSync(path.join(OUT_DIR, 'build', 'deck_meta_' + (NINE ? '9' : '10') + '.json'), JSON.stringify({ n_main: N_MAIN, anim: ANIM_PAGE, labels: BL, chars: total, secs, assets: A, per_page: main.map((r) => [r[0], r[1], count(r[3]), r[2]]) }, null, 1));
  if (!NINE) {
    const md = ['# 答辩讲稿（第 4.1 版）', '',
      '由 `build/build_deck_v2.js` 生成，与 `答辩PPT_v4.1.pptx` 各页的演讲者备注一致；改讲稿请改脚本后重新生成。稿子以 `REVIEW_v2.1.md` 第 5.3 节的改稿为底本。', '',
      '- 正式页 ' + main.length + ' 页，讲稿共 **' + total + ' 字**（只计汉字、字母、数字；括号里的动作提示不计），合计 **' + mmss(secs) + '**。',
      '- 计时算法：每页秒数 = 字数 ÷ ' + CPM + ' × 60（向上取整）＋ 翻页 2 秒；第 5 页点击另加 2 秒，第 6 页视频另加 6 秒（视频 14 秒，边放边讲）。这是估算，请用秒表试讲三遍，目标不超过 4 分 40 秒。',
      '- 第 9 页讲三项检验：测试集、换仿真器、统一输入的对称网络；检测器给出失效标志的结果在第 10 页结论中一并说明，数值见备用页 B6、B5a。',
      '- 再删的顺序：第 5 页“对称网络只能合并左右”半句 → 第 7 页最后一句 → 第 2 页最后半句。仍超时改用 9 页版（`PAGES=9` 重建，系统页并入网络页）。可以加回的句子写在各页备注里（第 3、7 页）。', '',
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
