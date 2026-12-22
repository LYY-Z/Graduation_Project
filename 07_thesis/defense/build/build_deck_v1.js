// 答辩 PPT 第 1 版的生成脚本（第 0 版见 build_deck.js，不改动）。
// 用法：  NODE_PATH=<装有 pptxgenjs 的 node_modules>  node build_deck_v1.js
// 产出：  ../答辩PPT_v1.pptx、../讲稿.md
// 依赖：  pptxgenjs（及其自带的 jszip）；pptx 技能目录下的 scripts/apply_theme.js（路径由环境变量 PPTX_SKILL 给出）。
// 图：    ../figs/v1/*.png（由 ../figs/make_defense_figs_v1.py 生成）。
// 数字：  页面上的数字全部取自 ../figs/defense_fig_data.json（由 ../figs/read_readout.py 从读数表更新）。
const pptxgen = require('pptxgenjs');
const path = require('path');
const fs = require('fs');

const HERE = __dirname;
const OUT_DIR = path.join(HERE, '..');
const FIG = path.join(HERE, '..', 'figs', 'v1');
const TFIG = path.join(HERE, '..', '..', 'thesis_draft', 'figs');
const OUT = path.join(OUT_DIR, '答辩PPT_v1.pptx');
const FD = JSON.parse(fs.readFileSync(path.join(HERE, '..', 'figs', 'defense_fig_data.json'), 'utf8'));

// ---------------------------------------------------------------- 主题
const THEME = {
  name: 'Defense',
  headFontFace: 'Arial',
  bodyFontFace: 'Arial',
  colors: {
    dk1: '1A1A1A', lt1: 'FFFFFF', dk2: '666666', lt2: 'F1F3F5',
    accent1: 'D9731A', accent2: '1B4965', accent3: '8F8F8F', accent4: '7A4E9E', accent5: 'B03A2E', accent6: 'D0D4D8',
    hlink: '1B4965', folHlink: '7A4E9E',
  },
};
const EA_FONT = 'Microsoft YaHei'; // 中文字体，写入主题的东亚字体位（见文件末尾 patch）

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE'; // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = '机器人自适应运动控制方法研究与实现';
pres.author = '';
pres.company = '';
const S = pres.SchemeColor;
const INK = S.text1, GRAY = S.text2, ORANGE = S.accent1, RED = S.accent5;
const HEX = THEME.colors; // 只收十六进制的选项（表格线）用

// ---------------------------------------------------------------- 版面常量（英寸）
const W = 13.333, H = 7.5;
const ML = 0.63, CW = W - 2 * ML;       // 左右边距 1.6 cm
const TY = 0.42, TH = 0.62;             // 标题区：一行
const BY = 1.3;                         // 主体区顶；主体区到 6.85 为止
const FY = 7.02;                        // 页码
const cm = (v) => v / 2.54;
const N_MAIN = 9;

pres.defineSlideMaster({
  title: 'COVER', background: { color: 'FFFFFF' },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: ML, y: 1.75, w: 6.3, h: 1.5, fontSize: 36, bold: true, color: INK, align: 'left', valign: 'top', margin: 0, lang: 'zh-CN' }, text: '' } },
  ],
});
pres.defineSlideMaster({
  title: 'CONTENT', background: { color: 'FFFFFF' },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: ML, y: TY, w: CW, h: TH, fontSize: 28, bold: true, color: INK, align: 'left', valign: 'top', margin: 0, lang: 'zh-CN' }, text: '' } },
  ],
});

// ---------------------------------------------------------------- 元件
const scripts = []; // [页码, 小标题, 秒数, 讲稿, 备注]

// 文本中的 <k> 写成 Times New Roman 斜体的 k
function runs(text, base = {}) {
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
function title(s, text) { s.addText(runs(text), { placeholder: 'title', lang: 'zh-CN' }); }
function img(s, file, x, y, w, h, name, alt) {
  s.addImage({ path: file, x, y, w, h, objectName: name, altText: alt || name });
  if (!fs.existsSync(file)) throw new Error('缺图：' + file);
}
function fig(s, name, x, y, wcm, hcm, alt) { img(s, path.join(FIG, name + '.png'), x, y, cm(wcm), cm(hcm), name, alt); }
function note(s, text, x, y, w, h = 0.3, fs = 14) { txt(s, text, { x, y, w, h, fontSize: fs, color: GRAY, name: '条件说明' }); }
const bn = (s, text, x, y, w, h = 0.3) => note(s, text, x, y, w, h, 16);   // 备用页的说明小字 16 磅
// 画面占位：浅灰底、虚线框、居中说明。成片到位后删掉，换成图或视频
function ph(s, x, y, w, h, label, name) {
  s.addText(label, { shape: pres.shapes.RECTANGLE, x, y, w, h, fill: { color: S.background2 }, line: { color: HEX.accent3, width: 1, dashType: 'dash' }, fontSize: 16, color: GRAY, align: 'center', valign: 'middle', margin: 8, lang: 'zh-CN', objectName: name || '画面占位' });
}
function bullets(s, items, o) {
  const { fontSize = 18, ...rest } = o;
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: { indent: 16 }, breakLine: i < items.length - 1 } })), { fontSize, color: INK, align: 'left', valign: 'top', margin: 0, isTextBox: true, lang: 'zh-CN', paraSpaceAfter: 9, ...rest, objectName: o.name });
}

const SECTIONS = ['问题', '方法', '实验', '结果', '总结'];
function footer(s, sec, page) {
  txt(s, page, { x: W - ML - 1.5, y: FY, w: 1.5, h: 0.28, fontSize: 12, color: GRAY, align: 'right', valign: 'middle', name: '页码' });
}
// 右上角角标：“占位数据”（定稿前统一去掉）、“备用”
function badges(s, list) {
  let x = W - ML;
  list.slice().reverse().forEach((b) => {
    const w = b.length * 0.19 + 0.3;
    x -= w;
    const c = b === '备用' ? GRAY : RED;
    s.addText(b, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.05, x, y: 0.1, w, h: 0.28, fontSize: 12, bold: b !== '备用', color: c, fill: { color: 'FFFFFF' }, line: { color: c, width: 1 }, align: 'center', valign: 'middle', margin: 0, lang: 'zh-CN', objectName: '角标-' + b });
    x -= 0.1;
  });
}
// 三线表。rows[0] 为表头（header=false 时没有表头）
function table3(s, rows, o) {
  const { x, y, colW, fontSize = 16, rowH = 0.42, header = true, align = [], name, firstColGray = false } = o;
  const none = { type: 'none' };
  const thick = { type: 'solid', pt: 1.5, color: HEX.dk1 }, thin = { type: 'solid', pt: 0.75, color: HEX.dk1 };
  const data = rows.map((r, ri) => r.map((c, ci) => {
    const top = ri === 0 ? thick : none;
    const bottom = ri === rows.length - 1 ? thick : (header && ri === 0 ? thin : none);
    const cell = (c && typeof c === 'object' && !Array.isArray(c)) ? c : { text: c };
    const col = cell.color || ((firstColGray && ci === 0) || (header && ri === 0 && o.headerGray) ? GRAY : INK);
    return {
      text: runs(cell.text, {}),
      options: { border: [top, none, bottom, none], fontSize, color: col, align: align[ci] || 'left', valign: 'middle', margin: [3, 5, 3, 5], lang: 'zh-CN', bold: false },
    };
  }));
  s.addTable(data, { x, y, w: colW.reduce((a, b) => a + b, 0), colW, rowH, objectName: name || '表' });
}
function swatch(s, net, x, y, size = 0.2) { img(s, path.join(FIG, 'swatch_' + net + '.png'), x, y, size, size, '色块-' + net, net); }

function newSlide(kind, page, sec, ttl, opt = {}) {
  const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: kind });
  title(s, ttl);
  footer(s, sec, page);
  const b = [];
  if (opt.placeholder) b.push(opt.placeholder === true ? '占位数据' : opt.placeholder);
  if (kind === '备用页') b.push('备用');
  if (b.length) badges(s, b);
  return s;
}
// 讲稿：字数只计汉字、字母、数字，不计（舞台提示）与【待填】；秒数 = 字数 ÷ 230 × 60，再加停顿（点击、视频）
const count = (t) => (t.replace(/（[^（）]*）/g, '').replace(/【[^【】]*】/g, '').match(/[\u4e00-\u9fffA-Za-z0-9]/g) || []).length;
function speak(s, page, head, pause, text, extra) {
  const sec = Math.ceil(count(text) / 230 * 60) + pause + (page === '1' ? 0 : 2);   // 每次翻页另计 2 秒
  const lines = [text];
  if (extra) lines.push('', '——备注——', extra);
  s.addNotes(lines.join('\n'));
  scripts.push([page, head, sec, text, extra || '']);
}

// ---------------------------------------------------------------- 数据（与 figs/defense_fig_data.json 一致）
const M = FD.main.mean, J = FD.main.judge;
const FC = FD.flag_checks, FM = FD.flag_means, SJ = FD.survival_split.survival.judge;
const PP = FD.main.pp, WL = FD.workload, LR = FD.longrun;
if (!(FD.all_pairs.k2.holds && FD.all_pairs.k3.holds)) throw new Error('“每一次都高于”一句不成立，改第 6 页与讲稿');
const K4fall = FD.k4_outcomes.rows.map((r) => Math.round(r[4] * 100)), K4min = Math.min(...K4fall), K4max = Math.max(...K4fall);
const PEND = '待数据';


// ================================================================ 正式页
pres.addSection({ title: '正式页' });
const fmtN = (n) => String(n);

// ---- 1 封面
{
  const s = pres.addSlide({ masterName: 'COVER', sectionTitle: '正式页' });
  s.addText('机器人自适应运动控制方法\n研究与实现', { placeholder: 'title', lang: 'zh-CN' });
  txt(s, '轮足机器人多电机失效下的容错行驶控制', { x: ML, y: 3.3, w: 6.3, h: 0.45, fontSize: 20, color: GRAY, name: '题下说明' });
  txt(s, [
    { text: '（姓名）', options: { breakLine: true } },
    { text: '（专业班级）', options: { breakLine: true } },
    { text: '指导教师：（指导教师）', options: { breakLine: true } },
    { text: '（日期）', options: {} },
  ], { x: ML, y: 4.55, w: 6.3, h: 1.8, fontSize: 20, name: '答辩人信息', lineSpacingMultiple: 1.3 });
  ph(s, 7.3, 0, W - 7.3, H, 'Isaac Lab 渲染画面：Go2-W 在平地上行驶\n（由录像流程提供，到位后铺满右半幅）', '封面画面占位');
  badges(s, ['占位画面']);
  speak(s, '1', '标题', 0,
    '各位老师好，我是（姓名），指导教师是（指导教师）老师。我的题目是机器人自适应运动控制方法研究与实现。',
    '占位：姓名、专业班级、指导教师、日期；右半幅画面。题目下一行说明为暂定，待答辩人确认。学校名与校徽由答辩人自行添加。');
}

// ---- 2 问题
{
  const s = newSlide('正式页', '2', null, '行驶中任意 1–4 个电机突然失效，机器人要继续行驶', { placeholder: '占位画面' });
  const fh = cm(10.9), fw = cm(16.5), gx = 0.22;
  ph(s, ML, BY, CW - fw - gx, fh, 'Isaac Lab 渲染画面：Go2-W\n（由录像流程提供；一条腿上引线标出\n髋、大腿、小腿、轮）', '机器人画面占位');
  fig(s, 'P2_motors', W - ML - fw, BY, 16.5, 10.9, '16 个电机的编号与失效示例');
  const y2 = BY + fh + 0.2;
  txt(s, fmtN(WL.fault_cases), { x: ML, y: y2 - 0.08, w: 2.25, h: 0.95, fontSize: 54, bold: true, valign: 'middle', name: '大数字' });
  txt(s, '种失效情形', { x: ML + 2.35, y: y2 + 0.02, w: 4.2, h: 0.4, fontSize: 20, name: '大数字说明' });
  txt(s, '失效 1 / 2 / 3 / 4 个：' + FD.combos.per_k.join('、') + ' 种', { x: ML + 2.35, y: y2 + 0.47, w: 4.7, h: 0.35, fontSize: 16, color: GRAY, name: '分档' });
  const rx = 7.75, rw = W - ML - rx;
  txt(s, [{ text: '失效', options: { color: GRAY } }, { text: '　电机输出力矩突降为零，行驶中发生' }], { x: rx, y: y2 + 0.02, w: rw, h: 0.4, fontSize: 18, name: '失效定义' });
  txt(s, [{ text: '要求', options: { color: GRAY } }, { text: '　不倒，并按速度指令继续行驶' }], { x: rx, y: y2 + 0.47, w: rw, h: 0.4, fontSize: 18, name: '要求' });
  speak(s, '2', '问题', 0,
    '这是我研究的轮足机器人，四条腿，每条腿三个关节电机加一个轮电机，一共十六个。行驶中如果有几个电机突然没了力矩，它就可能失稳。同时失效一到四个，一共有两千五百一十六种情形。我想用一个控制策略应对所有这些情形，不光不能倒，还要接着往前开。',
    '左侧画面位：' + (CW - fw - gx).toFixed(2) + ' × ' + fh.toFixed(2) + ' 英寸，左上角 (' + ML + ', ' + BY + ')。渲染图到位后替换，并在一条腿上引线标出髋、大腿、小腿、轮。');
}

// ---- 3 三种网络
{
  const s = newSlide('正式页', '3', null, '三种网络的结构约束逐级增加：整机、左右对称、四腿共享');
  txt(s, '论文表 1-1 所列的 9 项已有工作中，明确为跨腿且在行驶中发生故障的有 2 项：Xu 等（限一至两条腿）、ReLimb（以整条肢体为单位）。本文以任意 1–4 个电机的组合为单位，比较下面三种网络。', { x: ML, y: BY, w: CW, h: 0.75, fontSize: 18, color: GRAY, name: '已有工作定位' });
  fig(s, 'P3_networks', ML, BY + 0.9, 30.6, 11.4, '三种网络结构：整机网络、对称网络、共享网络');
  speak(s, '3', '三种网络', 0,
    '这么多情形，网络怎么设计？左边是常见的整机网络，一次算出十六个电机的指令。中间的对称网络，在它的基础上加了左右对称。右边是我采用的共享网络，四条腿共用同一个小网络，一个控制周期调用四次。三种网络用同样的算法、奖励和训练次数来比较。',
    '图上方一行按论文表 1-1 现行内容写：跨腿一列为“是”或“一至两腿”、且行驶中发生一列为“是”的只有 Xu 等与 ReLimb 两行。完整对比表在备用页 B9。');
}

// ---- 4 方法：观测对齐（分三步出现）
{
  const s = newSlide('正式页', '4', null, '共享网络让每条腿都把自己排在第一格，四条腿共用一组参数');
  const ws = [9.0, 14.2, 7.4];
  let x = ML;
  ws.forEach((wc, i) => { fig(s, 'P4_step' + (i + 1), x, BY + 0.35, wc, 10.6, ['左前腿小腿电机失效的例子', '左前腿、右后腿计算时的四格输入', '两次输入进入同一个腿网络'][i]); x += cm(wc); });
  txt(s, '任一条腿的数据，都在训练同一组参数', { x: ML, y: 6.0, w: CW, h: 0.5, fontSize: 24, name: '结论句' });
  speak(s, '4', '方法', 4,
    '四条腿怎么共用一个网络？关键是统一输入的顺序：每条腿都把自己排在第一格，后面依次是对侧腿、同侧腿和对角腿。（点击）比如左前腿的小腿电机失效。轮到左前腿计算，失效在第一格，是它自己；轮到右后腿，失效在第四格，是对角腿。（点击）两次用的是同一个网络，所以每条腿的数据都在训练同一组参数。',
    '两次点击：“比如”之前点第一次（出现两条输入带），“两次用的是同一个网络”之前点第二次（出现腿网络）。动画只用“出现”。右侧腿的左右镜像、后腿的前后换位与标志位不在本页讲，见备用页 B13。');
}

// ---- 5 评测
{
  const s = newSlide('正式页', '5', null, '每个回合第 5 s 注入失效，不倒且继续行驶才算成功');
  fig(s, 'P5_timeline', ML, BY + 0.15, 30.6, 6.6, '单个评测回合的时间线');
  txt(s, '行驶成功 ＝ 全程不倒 ＋ 失效后的平均速度不低于指令的一半', { x: ML, y: 4.3, w: CW, h: 0.55, fontSize: 24, bold: true, name: '成功判据' });
  txt(s, '评测集：' + FD.combos.total + ' 种失效组合按左右镜像归并为 ' + FD.combos.classes_total + ' 类，选取 ' + FD.combos.dev_total + ' 类；每个模型评测 ' + FD.combos.episodes_per_model + ' 个回合', { x: ML, y: 5.25, w: CW, h: 0.4, fontSize: 18, name: '评测规模' });
  txt(s, [{ text: 'Isaac Lab 仿真，PPO 算法；各训练 10000 次迭代；有效训练：共享、对称网络各 ' + FD.main.n_seeds.leg + ' 次，整机网络 ' + FD.main.n_seeds.plain + ' 次', options: { breakLine: true } }, { text: '判定：两种网络的成功率之差超过 0.05，才算有差别' }], { x: ML, y: 5.8, w: CW, h: 0.85, fontSize: 18, color: GRAY, paraSpaceAfter: 4, name: '训练设置' });
  speak(s, '5', '评测', 0,
    '评测是这样做的：先正常行驶五秒，第五秒电机失效，再行驶十五秒。全程没倒，而且失效后的平均速度达到指令的一半，才算成功。我选了三百五十七类失效，每个模型测五万五千多个回合。',
    '被问到判定规则是什么时候定的：规则在补训新的随机种子（种子 3、4）之前定下；只看新补训的种子，差值仍为 ' + FD.new_seeds_only.k2 + '、' + FD.new_seeds_only.k3 + '（备用页 B1）。整机网络另有 2 次训练无效，见 B1。357 类是“选取”的，其中部分类为指定纳入。');
}

// ---- 6 主结果
{
  const s = newSlide('正式页', '6', null, '失效 2、3 个电机时，共享网络的行驶成功率高约 ' + PP.k2 + ' 和 ' + PP.k3 + ' 个百分点');
  fig(s, 'P6_main', ML, BY, 30.6, 11.6, '各失效电机数下三种网络的行驶成功率');
  table3(s, [
    ['<k>', '差值', '阈值', '判定'],
    ['2', J.k2.diff, J.k2.threshold, J.k2.cat],
    ['3', J.k3.diff, J.k3.threshold, J.k3.cat],
  ], { x: W - ML - 3.0, y: 1.78, colW: [0.45, 0.95, 0.75, 0.85], fontSize: 16, rowH: 0.34, name: '判定小表' });
  txt(s, '共享网络 4 次训练的每一次，都高于两种对照的每一次（失效 2 个、3 个电机）', { x: ML, y: 5.95, w: CW, h: 0.4, fontSize: 18, name: '逐次比较' });
  note(s, '平地仿真；357 类失效；第 10000 次迭代；有效训练：整机 ' + FD.main.n_seeds.plain + '、对称 ' + FD.main.n_seeds.sym + '、共享 ' + FD.main.n_seeds.leg + ' 次；差值 = 共享网络 − 对称网络，由未舍入的数计算', ML, 6.45, CW, 0.3, 16);
  speak(s, '6', '主结果', 0,
    '这是主要结果。橙色是共享网络，圆点是每一次独立训练。都训练一万次迭代，失效两个电机时，共享网络比较好的对照高约八个百分点，失效三个时高约十个百分点。它的四次训练，每一次都高于两种对照的每一次。没有失效时，三种网络差不多。',
    '数据：读数表 T01、T02。“每一次都高于”已核对：失效 2 个时共享网络最低 ' + FD.all_pairs.k2.leg_min.toFixed(3) + '，对照最高 ' + FD.all_pairs.k2.ctrl_max.toFixed(3) + '；失效 3 个时 ' + FD.all_pairs.k3.leg_min.toFixed(3) + ' 对 ' + FD.all_pairs.k3.ctrl_max.toFixed(3) + '。屏幕上 0.815 − 0.735 = 0.080 与表中 ' + J.k2.diff + ' 的出入来自舍入，图下已注明。有余量时可加一句：“共享网络训练五千次的成功率，对称网络大约要一万九千次才达到。”超时先删本页最后一句。');
}

// ---- 7 视频（占位）
{
  const s = newSlide('正式页', '7', null, '同一失效组合、同一速度指令下，三种网络的一个回合', { placeholder: '占位画面' });
  const gap = 0.118, pw = (CW - 2 * gap) / 3, ph_ = pw * 3 / 4, y0 = BY + 0.25;
  const names = [['plain', '整机网络'], ['sym', '对称网络'], ['leg', '共享网络']];
  names.forEach(([net, nm], i) => {
    const x = ML + i * (pw + gap);
    swatch(s, net, x, y0 + 0.08, 0.24);
    txt(s, nm, { x: x + 0.36, y: y0, w: pw - 0.4, h: 0.4, fontSize: 22, valign: 'middle', name: '网络名-' + net });
    ph(s, x, y0 + 0.55, pw, ph_, 'Isaac Lab 录像（待提供）\n画面内烧录计时、失效电机、结局', '视频位-' + net);
    txt(s, '结局：（录像选定后填写）', { x, y: y0 + 0.55 + ph_ + 0.12, w: pw, h: 0.38, fontSize: 18, color: GRAY, name: '结局-' + net });
  });
  note(s, 'Isaac Lab 仿真；同一失效组合、同一速度指令；1 倍速，单次连续回合，未剪接；片段按事先写定的规则选取', ML, 6.25, CW, 0.3, 16);
  speak(s, '7', '视频', 14,
    '来看一个具体的回合，三种网络遇到的失效组合和速度指令都一样。（点击播放）先是正常行驶。第五秒，红色的【电机名】失效。【按画面说一句看得到的事实】。这一段是按事先写好的规则选的。',
    '视频位：三个画面各 ' + pw.toFixed(2) + ' × ' + ph_.toFixed(2) + ' 英寸（4:3），左上角 x = ' + names.map((_, i) => (ML + i * (pw + gap)).toFixed(2)).join('、') + '，y = ' + (y0 + 0.55).toFixed(2) + ' 英寸。成片放在 07_thesis/media/isaac/；在 PowerPoint 中删去占位框，“插入—视频—此设备”嵌入（不用链接），拉到同一位置，“播放”选“单击时”；若是一条三联并排的视频，占满三个画面位的总宽 ' + CW.toFixed(2) + ' 英寸。\n“随机条件相同”的说法等录像方核实逐机器人配对后再定，目前只写同一失效组合、同一速度指令。标题定稿时写三种网络各自的结局；所选类的回合数按实际值写。视频放不出来时直接讲静帧。');
}

// ---- 8 三项补充检验
{
  const dmin = Math.min(...['d0', 'd004', 'd010', 'd020'].map((k) => parseFloat(FC[k].k2.diff)));
  const s = newSlide('正式页', '8', null, '三项补充检验：信号晚到 0.2 s 仍更高，漏报时优势读不出', { placeholder: true });
  fig(s, 'P8_checks', ML, BY + 0.05, 30.6, 9.6, '三项补充检验并排小图');
  const fw = cm(30.6), yr = 5.2;
  txt(s, '做法：把对称网络的输入路径与探索噪声的设置拉平后再比较', { x: ML + 0.25, y: yr, w: 3.75, h: 1.1, fontSize: 18, color: GRAY, name: '读法-a' });
  txt(s, '信号晚到 0.2 s 以内，共享网络仍高 ' + (Math.floor(dmin * 100) / 100).toFixed(2) + ' 以上；漏报时差值 ' + FC.miss.k2.diff + '，未超过阈值 0.05', { x: ML + fw * 0.345, y: yr, w: 4.75, h: 1.1, fontSize: 18, name: '读法-b' });
  txt(s, '做法：策略不重新训练，直接放入 MuJoCo 评测', { x: 9.85, y: yr, w: W - ML - 9.85, h: 1.1, fontSize: 18, color: GRAY, name: '读法-c' });
  note(s, '失效 2 个电机，第 10000 次迭代；（b）为随机种子 1、2 的均值，柱上数字 = 共享网络 − 对称网络；其余结果见备用页 B5、B6', ML, 6.5, CW, 0.3, 16);
  speak(s, '8', '三项补充检验', 0,
    '我还做了三项检验。第一，把对称网络的输入路径和探索噪声的设置拉平，再和共享网络比，【结果】。第二，失效信号晚到零点二秒，共享网络仍然更高；但信号漏报时，这个优势就看不出来了。第三，把策略直接放进另一个仿真器，【结果】。',
    '（a）公平对照与消融的数据约 12-23 上午到位，（c）换仿真器约 12-22 晚到位；到位后把数字填入 defense_fig_data.json 的 checks 节并补画两幅分图，标题按实际判定补一句。数据截止时仍缺的分图换成已有结果：速度阈值取 0.3、0.5、0.7 时差值为 ' + FD.speed_threshold['D0.3'].k2.diff + '、' + FD.speed_threshold['D0.5'].k2.diff + '、' + FD.speed_threshold['D0.7'].k2.diff + '（失效 2 个电机），或备用页 B3 的训练曲线。\n（b）数据：读数表 T12b，种子 1、2。同腿错位、镜像错位时差值同样未超过阈值（B5）；检测器给出失效位置时差值 ' + FC.detector.k2.diff + '（B6）。');
}

// ---- 9 总结
{
  const s = newSlide('正式页', '9', null, '总结：失效 2、3 个电机时，共享网络的行驶成功率高于两种对照');
  const big = [
    [fmtN(WL.fault_cases), '种失效情形\n同时失效 1–4 个电机'],
    [fmtN(WL.main_runs), '次主比较训练\n其中 ' + WL.main_runs_valid + ' 次有效'],
    [fmtN(WL.checkpoints), '个模型检查点\n参与主比较评测'],
    [Math.round(WL.episodes_total / 10000) + ' 万', '个评测回合\n' + WL.checkpoints + ' × ' + WL.episodes_per_checkpoint],
  ];
  const bw = CW / 4;
  big.forEach(([n, cap], i) => {
    txt(s, n, { x: ML + i * bw, y: BY + 0.05, w: bw - 0.2, h: 0.8, fontSize: 44, bold: true, valign: 'middle', name: '工作量数字' + (i + 1) });
    txt(s, cap, { x: ML + i * bw, y: BY + 0.9, w: bw - 0.2, h: 0.7, fontSize: 16, color: GRAY, name: '工作量说明' + (i + 1) });
  });
  const cy = 3.3, cw2 = (CW - 0.5) / 2;
  txt(s, '结果', { x: ML, y: cy, w: cw2, h: 0.4, fontSize: 20, bold: true, name: '结果栏头' });
  bullets(s, [
    '训练 10000 次迭代时，失效 2 个、3 个电机的行驶成功率，共享网络比较好的对照高约 ' + PP.k2 + ' 和 ' + PP.k3 + ' 个百分点',
    '共享网络训练 5000 次的成功率，对称网络约到 19000 次才达到',
    '失效信号晚到 0.2 s 以内，上述比较结果不变',
  ], { x: ML, y: cy + 0.5, w: cw2, h: 2.3, name: '结果栏' });
  txt(s, '不足', { x: ML + cw2 + 0.5, y: cy, w: cw2, h: 0.4, fontSize: 20, bold: true, name: '不足栏头' });
  bullets(s, [
    '仅平地仿真，未做实机实验',
    '依赖失效位置已知：信号漏报或错位时，优势读不出',
    '训练更久后差值未超过阈值（第 19000 次迭代起）',
  ], { x: ML + cw2 + 0.5, y: cy + 0.5, w: cw2, h: 2.3, name: '不足栏' });
  txt(s, '请各位老师批评指正', { x: ML, y: 6.3, w: CW, h: 0.45, fontSize: 20, align: 'center', name: '结束语' });
  const L5 = LR.nets.leg, Sy = LR.nets.sym;
  speak(s, '9', '总结', 0,
    '总结一下。我完成了失效建模、评测方法、网络设计和对比检验。失效两个、三个电机时，共享网络的行驶成功率高于两种对照；它训练五千次的成功率，对称网络大约要一万九千次才达到。不足有三点：全部是平地仿真，没有上实机；需要知道哪个电机失效；训练到一万九千次迭代时，它和对称网络的差别已经不到判断线。下一步想做在线诊断和实机验证。请各位老师批评指正。',
    '工作量四个数的算法见 BUILD_NOTES.md 第 5 节。“5000 次对 19000 次”已核对（读数表 T03，失效 2 个 / 3 个电机）：共享网络第 5000 次 ' + L5.k2.mean[0].toFixed(3) + ' / ' + L5.k3.mean[0].toFixed(3) + '；对称网络第 14500 次 ' + Sy.k2.mean[2].toFixed(3) + ' / ' + Sy.k3.mean[2].toFixed(3) + '，第 19000 次 ' + Sy.k2.mean[3].toFixed(3) + ' / ' + Sy.k3.mean[3].toFixed(3) + '。这是按迭代次数的描述，不能说成训练时间，也不说“证明”“追平”。公平对照与换仿真器的结果到位后，在结果栏补一条。\n长训练的口头回答：“共享网络学得更快，训练五千次的成功率，对称网络大约要一万九千次才达到。训练更久以后两者的差别变小，到一万九千次时已经不到我定的判断线。所以我的结论限定在一万次迭代。”');
}

// ================================================================ 备用页
pres.addSection({ title: '备用页' });
let BN = 0;
const B = (ttl, opt) => { BN += 1; return newSlide('备用页', 'B' + BN, null, ttl, opt); };
const bnote = (s, head, text) => { s.addNotes('备用页 B' + BN + '（不讲，答疑时用）\n' + text); scripts.push(['B' + BN, head, 0, '', text]); };
const cap = (s, text, x, y, w) => txt(s, text, { x, y, w, h: 0.34, fontSize: 16, color: GRAY, name: '表题' });
const f3 = (a) => a.map((v) => v.toFixed(3)).join('、');
const P = (when) => ({ text: when ? '待数据（' + when + '）' : PEND, color: GRAY });
const fd = (k) => FC[k].k2.diff + ' / ' + FC[k].k3.diff;

// ---- 逐种子主结果与判定
{
  const s = B('逐次训练结果：失效 2、3 个电机时，共享网络每次都高于对照');
  const sd = FD.main.seeds;
  cap(s, '每一次训练的行驶成功率（第 10000 次迭代，开发集）', ML, BY, 8);
  table3(s, [
    ['网络', '有效训练次数', '失效 2 个电机', '失效 3 个电机'],
    ['共享网络', String(FD.main.n_seeds.leg), f3(sd.leg[2]), f3(sd.leg[3])],
    ['对称网络', String(FD.main.n_seeds.sym), f3(sd.sym[2]), f3(sd.sym[3])],
    ['整机网络', String(FD.main.n_seeds.plain), f3(sd.plain[2]), f3(sd.plain[3])],
  ], { x: ML, y: BY + 0.4, colW: [1.5, 1.8, 4.35, 4.35], fontSize: 16, rowH: 0.44, name: '逐种子表' });
  cap(s, '各档均值与判定', ML, 3.75, 7);
  table3(s, [
    ['网络', '无失效', '<k> = 1', '<k> = 2', '<k> = 3', '<k> = 4'],
    ['共享网络', ...M.leg], ['对称网络', ...M.sym], ['整机网络', ...M.plain],
  ], { x: ML, y: 4.15, colW: [1.5, 1.05, 1.05, 1.05, 1.05, 1.05], fontSize: 16, rowH: 0.42, name: '均值表' });
  table3(s, [
    ['<k>', '共享 − 对称', '阈值', '配对为正', '判定'],
    ['2', J.k2.diff, J.k2.threshold, J.k2.pairs, J.k2.cat],
    ['3', J.k3.diff, J.k3.threshold, J.k3.pairs, J.k3.cat],
  ], { x: 7.75, y: 4.15, colW: [0.5, 1.5, 0.8, 1.3, 0.85], fontSize: 16, rowH: 0.42, name: '判定表' });
  bn(s, '判定规则在补训新的随机种子（种子 3、4）之前定下；只用新补训的种子，差值为 ' + FD.new_seeds_only.k2 + '、' + FD.new_seeds_only.k3 + '（整机网络仅种子 4）。整机网络另有 2 次训练未通过有效性检查（无失效行驶成功率 0.728、0.749，低于 0.90 的下限），不参与比较。', ML, 5.95, CW, 0.85);
  bnote(s, '逐次训练的主结果表与判定表', '读数表 T01、T02、T04、T16。整机网络无效的两次训练为种子 3、5。');
}

// ---- 存活率与行驶成功率拆分
{
  const s = B('领先体现在继续按指令行驶上；存活率之差未超过阈值');
  fig(s, 'B_survival', ML, BY + 0.55, 22.0, 10.2, '存活率与行驶成功率拆分');
  txt(s, '行驶成功 = 存活 + 速度达标。共享网络与对称网络的存活率之差为 ' + SJ.k2.diff.replace('-', '−') + '、' + SJ.k3.diff + '（失效 2 个、3 个电机），未超过判别阈值 0.05；行驶成功率之差为 ' + J.k2.diff + '、' + J.k3.diff + '。差距来自存活回合中的速度条件。', { x: 9.6, y: BY + 1.25, w: W - ML - 9.6, h: 3.0, fontSize: 16, name: '读法' });
  bn(s, '第 10000 次迭代，开发集；训练次数同主结果', 9.6, 5.45, W - ML - 9.6, 0.6);
  bnote(s, '存活率与行驶成功率的拆分', '对应“好在哪里”。读数表 T05、T05b。速度阈值取 0.3、0.5、0.7 时读法一致。');
}

// ---- 长训练
{
  const s = B('行驶成功率随训练迭代次数的变化（失效 2 个、3 个电机）');
  fig(s, 'B_longrun', ML, BY + 0.1, 20.5, 10.6, '三种网络的行驶成功率随训练迭代次数的变化');
  const rx = 8.57, rw = W - ML - rx;
  cap(s, '共享网络 − 对称网络', rx, BY + 0.1, rw);
  const rowsL = [['迭代次数', '<k> = 2', '<k> = 3', '判定']];
  LR.iters.forEach((it) => {
    const c = LR.compare[String(it)];
    rowsL.push(c.k2 ? [String(it), c.k2.diff, c.k3.diff, c.k2.cat === c.k3.cat ? c.k2.cat : c.k2.cat + ' / ' + c.k3.cat] : [String(it), P(), P(), P()]);
  });
  table3(s, rowsL, { x: rx, y: BY + 0.5, colW: [1.15, 0.85, 0.85, 1.28], fontSize: 16, rowH: 0.42, name: '长训练差值表' });
  const ns = (net, i) => LR.nets[net].seed_ids[i].length;
  txt(s, '主结论限定在第 10000 次迭代。第 19000 次迭代时差值仍为正，但未超过阈值 0.05。', { x: rx, y: 4.6, w: rw, h: 1.1, fontSize: 16, name: '读法' });
  bn(s, '各迭代次数下有效训练的组成不同：第 14500 次为共享 ' + ns('leg', 2) + '、对称 ' + ns('sym', 2) + '、整机 ' + ns('plain', 2) + ' 次，第 19000 次为 ' + ns('leg', 3) + '、' + ns('sym', 3) + '、' + ns('plain', 3) + ' 次。第 23499 次迭代的判定待整机网络的评测完成后补入。纵轴不从 0 开始。', ML, 5.95, CW, 0.7);
  bnote(s, '训练迭代次数的影响', '对应“训练更久还更好吗”。读数表 T03、T03b。口头回答见第 9 页备注。第 23499 次迭代共享与对称网络的读数已有（均值差为负），正式判定待数据，到位前不写结论。');
}

// ---- 公平对照
{
  const s = B('公平对照网络：把输入路径与探索噪声的设置拉平', { placeholder: true });
  table3(s, [
    ['', '对称网络', '公平对照网络', '共享网络'],
    ['失效信息的输入', '经编码器的 8 维隐变量', '直接读 30 维部署条件向量', '直接读 30 维部署条件向量'],
    ['探索噪声参数', '8 个', '4 个（按关节类型）', '4 个'],
    ['策略网络参数量', '198032', '209296', '208260'],
    ['每步前向次数', '2', '2', '4'],
    ['四条腿共用权重与观测对齐', '无', '无', '有'],
  ], { x: ML, y: BY, colW: [3.1, 2.8, 3.1, 3.07], fontSize: 16, rowH: 0.42, name: '差别清单' });
  cap(s, '行驶成功率（第 10000 次迭代）', ML, 4.15, 6);
  table3(s, [
    ['网络', '训练次数', '<k> = 2', '<k> = 3', '判定'],
    ['共享网络', String(FD.main.n_seeds.leg), M.leg[2], M.leg[3], '—'],
    ['公平对照网络', String(WL.other_runs.A1), P('12-23 上午'), P('12-23 上午'), P()],
    ['无前后换位的共享网络', String(WL.other_runs.FIX), P('12-23 上午'), P('12-23 上午'), P()],
  ], { x: ML, y: 4.55, colW: [3.3, 1.3, 2.9, 2.9, 1.67], fontSize: 16, rowH: 0.42, name: '消融表' });
  bn(s, '输入路径与探索噪声两处同时改动，各自的贡献不能分开；改动后仍有剩余差别（参数量、前向次数）', ML, 6.35, CW, 0.4);
  bnote(s, '公平对照网络与共享网络的差别清单；消融表', '对应“是不是只因为输入不同”。差别清单取自论文第 4 章的变体表与规模表；训练次数取自读数表 T00；成功率待数据（约 12-23 上午）。');
}

// ---- 敏感性一览
{
  const s = B('信号延迟与误报下比较结果不变；漏报与错位时优势读不出');
  const SP = FD.speed_threshold;
  table3(s, [
    ['检验', '设置', '共享 − 对称（<k> = 2 / <k> = 3）', '判定'],
    ['失效信号延迟', '晚 0.04、0.10、0.20 s 才告知策略', fd('d004') + '；' + fd('d010') + '；' + fd('d020'), '高于'],
    ['失效信号误报', '一个健康电机被报为失效', fd('false_alarm'), FC.false_alarm.k2.cat],
    ['失效信号漏报', '一个失效电机没有报出', fd('miss'), FC.miss.k2.cat],
    ['失效信号错位', '报到同腿另一电机；报到镜像电机', fd('same_leg') + '；' + fd('mirror'), FC.same_leg.k2.cat],
    ['检测器给出失效位置', '用故障检测器的输出代替真实标志', fd('detector'), FC.detector.k2.cat],
    ['失效时刻', '第 1 步（原为第 5 s）', FD.onset_step1.k2.diff + ' / ' + FD.onset_step1.k3.diff, FD.onset_step1.k2.cat],
    ['速度阈值', '0.3、0.7（原为 0.5）', SP['D0.3'].k2.diff + ' / ' + SP['D0.3'].k3.diff + '；' + SP['D0.7'].k2.diff + ' / ' + SP['D0.7'].k3.diff, SP['D0.3'].k2.cat],
    ['其余三项', '失效时刻第 10 s；力矩上限；被动阻力', P(), ''],
  ], { x: ML, y: BY, colW: [2.4, 4.0, 3.97, 1.7], fontSize: 16, rowH: 0.48, name: '敏感性表' });
  bn(s, '第 10000 次迭代，开发集。速度阈值一行为全部有效训练，其余各行为随机种子 1、2（只作描述）。漏报与错位每台机器人只改一个标志。', ML, 6.15, CW, 0.65);
  bnote(s, '敏感性检验全表', '读数表 T12b、T13b、T05b。漏报、同腿错位、镜像错位下共享网络对对称网络的差值未超过阈值，要如实说明。失效时刻第 10 s、力矩上限、被动阻力三项待数据。');
}

// ---- 检测器闭环
{
  const s = B('失效位置由检测器给出时，共享网络仍高于两种对照');
  const row = (lab, key) => [lab, FM[key].k2.leg.toFixed(3) + ' / ' + FM[key].k3.leg.toFixed(3), FM[key].k2.sym.toFixed(3) + ' / ' + FM[key].k3.sym.toFixed(3), FM[key].k2.plain.toFixed(3) + ' / ' + FM[key].k3.plain.toFixed(3), fd(key), FM[key].k2.diff_plain + ' / ' + FM[key].k3.diff_plain];
  cap(s, '行驶成功率（失效 2 个 / 3 个电机）', ML, BY + 0.1, 8);
  table3(s, [
    ['失效位置的来源', '共享网络', '对称网络', '整机网络', '共享 − 对称', '共享 − 整机'],
    row('真实标志（主评测）', 'd0'),
    row('检测器的输出', 'detector'),
  ], { x: ML, y: BY + 0.5, colW: [2.6, 1.9, 1.9, 1.9, 1.88, 1.89], fontSize: 16, rowH: 0.5, name: '检测器表' });
  txt(s, [
    { text: '做法：评测时不向策略提供真实的失效标志，改用故障检测器（CUSUM）的输出。', options: { breakLine: true } },
    { text: '检测器从失效发生到检出的延迟，中位数为 ' + FD.detector.delay_median_s.join('、') + ' s，三种网络相同。', options: { breakLine: true } },
    { text: '两种来源下，共享网络与两种对照的比较结果相同。', options: { breakLine: true } },
    { text: '检测器假定可获得带噪声的力矩估计，未经实机验证。', options: {} },
  ], { x: ML, y: 3.75, w: CW, h: 2.3, fontSize: 18, paraSpaceAfter: 8, name: '读法' });
  bn(s, '随机种子 1、2，第 10000 次迭代，开发集；只作描述', ML, 6.3, CW, 0.35);
  bnote(s, '失效位置由检测器给出时的结果', '对应“失效位置怎么知道”。读数表 T12b（检测器闭环）、T12d（检出延迟）。检测器的设置见论文第 5 章“检测器闭环”一节（累积和检测器，力矩估计含 5% 噪声、2 步滞后）。');
}

// ---- 换仿真器
{
  const s = B('换仿真器：策略不重新训练，直接放入 MuJoCo 评测', { placeholder: true });
  cap(s, '两个仿真器的主要差别', ML, BY, 6);
  table3(s, [
    ['项', 'Isaac Lab（PhysX）', 'MuJoCo'],
    ['接触与求解器', 'TGS', '软接触，Newton 求解，椭圆摩擦锥'],
    ['摩擦系数', '静 0.8、动 0.6 两个值', '一个值（取静摩擦值）'],
    ['失效关节被动阻力', '关节摩擦 0.5 N·m + 黏性 0.2', '同样两个系数，按软约束实现'],
    ['关节限速', '求解器内强制', '每步后截断'],
    ['随机量', '质量、摩擦、强度、零偏、指令、噪声', '范围与分布相同，抽样值不同'],
  ], { x: ML, y: BY + 0.4, colW: [2.2, 3.1, 3.2], fontSize: 16, rowH: 0.48, name: '仿真器差别表' });
  const rx = 9.45, rw = W - ML - rx;
  cap(s, '判读规则（评测前写定）', rx, BY, rw);
  txt(s, [
    { text: '1　每个模型在 MuJoCo 中无失效成功率不低于 0.90，才参与比较', options: { breakLine: true } },
    { text: '2　两个仿真器用同一套判定规则', options: { breakLine: true } },
    { text: '3　两边判定相同记为一致；成功率下降多少照实报告', options: { breakLine: true } },
    { text: '4　不因结果调整物理参数、接口或种子', options: {} },
  ], { x: rx, y: BY + 0.45, w: rw, h: 3.2, fontSize: 16, paraSpaceAfter: 8, name: '规则' });
  txt(s, [{ text: '三种网络在两个仿真器中的成功率：' }, { text: '待数据（12-22 晚到位）', options: { color: GRAY } }], { x: ML, y: 5.6, w: CW, h: 0.45, fontSize: 18, name: '结果' });
  bnote(s, '换仿真器：差别表与判读规则', '差别表与规则取自 05_experiments/sim2sim_mujoco_2026-12-22/SIM2SIM_PLAN.md 第 2、4 节；结果待数据。');
}

// ---- 失效 4 个电机
{
  const s = B('失效 4 个电机时，' + K4min + '%–' + K4max + '% 的回合未存活，其余多为速度不达标');
  fig(s, 'B_k4', ML, BY + 0.2, 26.0, 8.6, '失效 4 个电机时的回合构成');
  txt(s, '三种网络在这一档的行驶成功率都不高（共享 ' + M.leg[4] + '，对称 ' + M.sym[4] + '，整机 ' + M.plain[4] + '）；论文对这一档只作描述，不参与判定。', { x: ML, y: 5.2, w: CW, h: 0.8, fontSize: 18, name: '读法' });
  bn(s, '各网络有效训练的平均；第 10000 次迭代，开发集 150 个失效 4 个电机的类。“未存活”包括机身触地被终止、髋/大腿/头触地、末步不直立', ML, 6.2, CW, 0.6);
  bnote(s, '失效 4 个电机时的回合构成', '读数表 T05d。');
}

// ---- 相关工作对比（论文表 1-1）
{
  const s = B('相关工作对比（论文表 1-1）：本文以任意电机组合为单位，未做实机');
  table3(s, [
    ['文献', '机器人', '故障形式', '最多同时故障数', '跨腿', '行驶中发生', '实机'],
    ['Wu 等', '四足', '锁死', '训练 0–3，测试 6', '未说明', '未说明', '否'],
    ['Kim 等', '四足', '零力矩/锁死', '1', '—', '未说明', '是（Go1）'],
    ['Zhang 等', '四足', '零力矩/锁死', '3（单腿内）', '否', '训练为否', '是（Go1，零样本迁移）'],
    ['Xu 等', '四足', '零力矩', '4', '一至两腿', '是', '是（Go2）'],
    ['Li 等', '六足', '零力矩/锁死', '3（单腿内）', '否', '未说明', '是（JetHexa）'],
    ['Fu 等', '四足仿真 + 六足实机', '零力矩/锁死', '仿真 1，实机 2', '未报告', '未报告', '是'],
    ['Sun 等', 'Go2', '零力矩/锁死', '2（训练仅单关节）', '否', '是', '是'],
    ['Wei 等', 'Go2', '零力矩', '1', '—', '否', '否'],
    ['ReLimb', '轮足', '肢体截断/失力/断电', '整腿（4 条）', '是', '是', '是'],
    ['本文', 'Go2-W', '零力矩', '4', '是', '是', '否'],
  ], { x: ML, y: BY, colW: [1.2, 2.25, 2.3, 2.25, 1.05, 1.3, 1.72], fontSize: 16, rowH: 0.42, name: '相关工作表' });
  bnote(s, '相关工作完整对比表', '逐格取自论文 v4_staging/ch1.md 表 1-1（10 行）。');
}

// ---- 已有方法组件
{
  const s = B('已有方法组件的评测：加入两个训练组件的版本在长训练后更高');
  table3(s, [
    ['方法', '基础网络', '迭代次数', '<k> = 2', '<k> = 3', '相对同基础参照'],
    ['共享网络（种子 2，参照）', '—', '23499', '0.815', '0.564', '—'],
    ['任务归一化优势 + 价值网络层归一化', '共享网络', '5000', '0.776', '0.492', '未超过阈值'],
    ['同上（从头重训）', '共享网络', '10000', '0.817', '0.531', '与共享网络均值相当'],
    ['同上', '共享网络', '14500', '0.828', '0.560', '−0.024 / −0.019'],
    ['同上', '共享网络', '23499', '0.880', '0.624', '+0.065 / +0.060'],
    ['分层优先级回放', '共享网络', '9999', '0.802', '0.498', '未超过阈值'],
    ['镜像数据增广', '整机网络', '4999', '0.382', '0.198', '<k> = 2 低 0.154'],
    ['镜像损失', '整机网络', '4999', '0.549', '0.263', '未超过阈值'],
  ], { x: ML, y: BY, colW: [4.2, 1.45, 1.3, 1.0, 1.0, 3.12], fontSize: 16, rowH: 0.44, name: '组件评测表' });
  txt(s, '在共享网络上加入两个训练组件的版本，第 23499 次迭代时比共享网络种子 2 高 0.065、0.060，共享网络不是已知最好的变体。本文没有把某个已发表方法的完整流程复现后直接比较。', { x: ML, y: 5.5, w: CW, h: 0.8, fontSize: 18, name: '读法' });
  bn(s, '单个随机种子，仅供参考；取自论文第 5 章“已发表方法组件”一表', ML, 6.4, CW, 0.35);
  bnote(s, '已有方法组件在同一训练基础上的评测', '逐格取自论文 v4_staging/ch5.md 表 tbl:c5-litcomp（表号以论文定稿为准）；读数表 T15 中 5000–19000 次迭代的值与之一致，第 23499 次迭代的正式对比在读数表中仍为待数据，页面数字以论文表为准。');
}

// ---- 未见失效组合
{
  const s = B('未见过的三腿失效组合上，参评三种网络的成功率下降均未超过阈值');
  fig(s, 'B_probe', ML, BY + 0.1, 15.5, 9.6, '见过与未见的三腿失效组合上的行驶成功率');
  const rx = 7.15, rw = W - ML - rx, pr = FD.probe;
  cap(s, '256 种三腿失效组合上的行驶成功率', rx, BY + 0.1, rw);
  table3(s, [
    ['网络', '见过', '未见', '差值', '阈值'],
    ['共享网络', pr.leg.seen, pr.leg.unseen, pr.leg.diff, pr.leg.threshold],
    ['对称网络', pr.sym.seen, pr.sym.unseen, pr.sym.diff, pr.sym.threshold],
    ['无前后换位的共享网络', pr.fix.seen, pr.fix.unseen, pr.fix.diff, pr.fix.threshold],
  ], { x: rx, y: BY + 0.5, colW: [2.45, 0.75, 0.75, 0.85, 0.75], fontSize: 16, rowH: 0.44, name: '未见组合表' });
  txt(s, '“未见”指已知电机以新的三腿搭配出现；每个电机、每对跨腿电机在训练中都出现过。本评测不含整机网络。', { x: rx, y: 4.0, w: rw, h: 1.2, fontSize: 16, name: '读法' });
  bn(s, '随机种子 1，10000 次迭代；四条腿选三条、每腿一个失效电机，共 256 种，分两组互相留出，每种网络训练 2 次', ML, 5.6, CW, 0.65);
  bnote(s, '未见失效组合的小规模评测', '论文第 5 章“未见失效组合”一节，表“未见失效组合评测的交叉差值”。');
}

// ---- 失效模型与训练设置
{
  const s = B('失效模型（主动力矩置零、保留被动阻力）与 PPO 设置');
  cap(s, '失效模型', ML, BY, 6);
  txt(s, [
    { text: '失效：电机强度系数置零，主动力矩为零，关节仍可被外力带动', options: { breakLine: true } },
    { text: '被动阻力（滑动时）：τ ≈ −η·ω − τ', options: {} }, { text: 'f', options: { subscript: true } }, { text: '·sgn(ω)，ω 为关节角速度', options: { breakLine: true } },
    { text: '训练：η 在 [0, 0.2] N·m·s/rad、τ', options: {} }, { text: 'f', options: { subscript: true } }, { text: ' 在 [0, 0.5] N·m 内均匀抽取；评测取上限', options: { breakLine: true } },
    { text: '失效标志：策略输入中对应电机的一位由 0 变为 1', options: { breakLine: true } },
    { text: '两个阻力系数为仿真取值，未经实机辨识', options: {} },
  ], { x: ML, y: BY + 0.45, w: 6.6, h: 3.6, fontSize: 16, paraSpaceAfter: 9, name: '失效模型' });
  const rx = 7.7;
  cap(s, 'PPO 主要超参数', rx, BY, 4);
  table3(s, [
    ['并行环境数', '4096'],
    ['每次迭代每环境步数', '24'],
    ['每次迭代更新', '5 个周期 × 4 个小批量'],
    ['学习率', '初值 0.001，按 KL 散度自适应'],
    ['折扣因子 γ', '0.99'],
    ['GAE 参数 λ', '0.95'],
    ['裁剪系数 ε', '0.2'],
    ['熵系数', '0.01'],
  ], { x: rx, y: BY + 0.42, colW: [2.4, 2.6], fontSize: 16, rowH: 0.42, header: false, firstColGray: true, name: 'PPO表' });
  bn(s, '奖励函数共 11 项，见论文第 4 章', rx, BY + 0.42 + 0.42 * 8 + 0.25, 5);
  bnote(s, '失效模型与被动阻力；PPO 超参数', '取自论文第 3 章“电机失效模型”一节与第 4 章的超参数表。被动阻力的敏感性检验待数据（见敏感性一览页）。');
}

// ---- 观测对齐细节
{
  const s = B('观测对齐：各腿计算时，四格输入依次对应哪条腿');
  cap(s, '四格输入的排列（左前 FL、右前 FR、左后 RL、右后 RR）', ML, BY, 8);
  table3(s, [
    ['本腿', '视角变换', '第 1 格（本腿）', '第 2 格（对侧）', '第 3 格（同侧）', '第 4 格（对角）', '前后腿标志位'],
    ['FL', '不变', 'FL', 'FR', 'RL', 'RR', '0'],
    ['FR', '左右镜像', 'FR', 'FL', 'RR', 'RL', '0'],
    ['RL', '前后换位', 'RL', 'RR', 'FL', 'FR', '1'],
    ['RR', '左右镜像 + 前后换位', 'RR', 'RL', 'FR', 'FL', '1'],
  ], { x: ML, y: BY + 0.4, colW: [0.9, 2.5, 1.75, 1.75, 1.75, 1.75, 1.67], fontSize: 16, rowH: 0.44, name: '槽位表' });
  cap(s, '三种网络的规模', ML, 4.2, 6);
  table3(s, [
    ['网络', '策略网络参数量', '每个控制周期的前向次数', '输出'],
    ['整机网络', '198032', '1', '16 个电机指令'],
    ['对称网络', '198032', '2', '16 个电机指令（两路取平均）'],
    ['共享网络', '208260', '4', '每次 4 个，共 16 个电机指令'],
  ], { x: ML, y: 4.6, colW: [1.8, 2.3, 3.3, 4.67], fontSize: 16, rowH: 0.42, name: '规模表' });
  bnote(s, '观测对齐的四格排列与三种网络的规模', '四格排列取自论文图 4-2，参数量取自论文表 4-5。腿网络输入 84 维：53 维观测、30 维部署条件向量、1 位前后腿标志位。');
}

// ---- 工作量与实验清单
{
  const s = B('工作量与实验清单');
  const r = WL.main_runs_by_net;
  table3(s, [
    ['内容', '说明', '数量或状态'],
    ['主比较训练', '共享网络 ' + r.leg + ' 次、对称网络 ' + r.sym + ' 次、整机网络 ' + r.plain + ' 次（其中 ' + (WL.main_runs - WL.main_runs_valid) + ' 次无效）', WL.main_runs + ' 次'],
    ['主比较评测', WL.checkpoints + ' 个模型检查点，每个 ' + WL.episodes_per_checkpoint + ' 个回合', '约 ' + Math.round(WL.episodes_total / 10000) + ' 万个回合'],
    ['公平对照与消融', '公平对照网络 ' + WL.other_runs.A1 + ' 次、无前后换位 ' + WL.other_runs.FIX + ' 次、无前后腿标志位 ' + WL.other_runs.NOBIT + ' 次', '评测结果 12-23 上午到位'],
    ['失效信号检验', '延迟 3 档、误报、漏报、两种错位、检测器给出位置', '已完成'],
    ['未见失效组合', '3 种网络各训练 2 次，互相留出', '6 次训练，已完成'],
    ['已有方法组件', '4 种配置，单个随机种子', '已完成'],
    ['换仿真器', '策略不重新训练，在 MuJoCo 中评测', '12-22 晚到位'],
  ], { x: ML, y: BY, colW: [2.4, 6.6, 3.07], fontSize: 16, rowH: 0.48, name: '实验清单' });
  txt(s, [
    { text: '沿用：', options: { color: GRAY } }, { text: '基础代码 GRAM（Isaac Lab 环境与 PPO 训练框架）。', options: { breakLine: true } },
    { text: '本文完成：', options: { color: GRAY } }, { text: '电机失效模型、失效组合的分层评测集与评测流程、对称网络与共享网络（观测对齐）、公平对照网络、各项检验。' },
  ], { x: ML, y: 5.45, w: CW, h: 1.2, fontSize: 16, paraSpaceAfter: 6, name: '分工' });
  bnote(s, '工作量与实验清单', '对应“你自己做了什么”。训练次数取自读数表 T00，检查点数取自 T03（有评测值的有效检查点），回合数 = 检查点数 × 每个模型的评测回合数；未见组合与组件评测取自论文第 5 章。“沿用 / 本文完成”一栏按论文第 3、4 章整理，请答辩人核对。');
}

// ---- 视频片段的选取方法
{
  const s = B('正式片段的选取方法', { placeholder: '占位画面' });
  ph(s, ML, BY + 0.1, 5.6, 4.2, '备用视频（待录制）\n失效 3 个电机的三联画面；\n共享网络失败的一个回合', '备用视频占位');
  const rx = 6.7, rw = W - ML - rx;
  cap(s, '第 7 页片段的选取规则（录制前写定）', rx, BY + 0.1, rw);
  txt(s, [
    { text: '1　候选：开发集中失效 2 个电机的全部 49 类', options: { breakLine: true } },
    { text: '2　对每一类，算三种网络在该类上的成功率与各自平均成功率之差的绝对值之和，取最小的一类', options: { breakLine: true } },
    { text: '3　每种网络取最接近本网络均值的那一次训练', options: { breakLine: true } },
    { text: '4　在指令速度不低于 0.5 m/s 的回合里，取最常见的结局组合中编号最小的回合', options: { breakLine: true } },
    { text: '5　选定后不再更换', options: {} },
  ], { x: rx, y: BY + 0.55, w: rw, h: 3.9, fontSize: 16, paraSpaceAfter: 9, name: '选取规则' });
  bn(s, '所选类的成功率、结局组合的占比在片段选定后填入', ML, 5.9, CW, 0.4);
  bnote(s, '备用视频；正式片段的选取过程', '对应“是不是挑的”。Isaac Lab 评测是否逐机器人配对由录像方核实。');
}
// ================================================================ 写文件
(async () => {
  await pres.writeFile({ fileName: OUT });
  const skill = process.env.PPTX_SKILL;
  if (!skill) throw new Error('请把环境变量 PPTX_SKILL 设为 pptx 技能目录');
  const { applyTheme } = require(path.join(skill, 'scripts', 'apply_theme.js'));
  await applyTheme(OUT, THEME);

  // 后处理：主题的东亚字体；第 4 页两幅图的“出现”动画（单击）
  const JSZip = require(require.resolve('jszip', { paths: [require.resolve('pptxgenjs')] }));
  const zip = await JSZip.loadAsync(fs.readFileSync(OUT));
  let th = await zip.file('ppt/theme/theme1.xml').async('string');
  const n0 = (th.match(/<a:ea typeface="[^"]*"\/>/g) || []).length;
  th = th.replace(/<a:ea typeface="[^"]*"\/>/g, `<a:ea typeface="${EA_FONT}"/>`);
  if (n0 < 2) throw new Error('主题里没有找到东亚字体位');
  th = th.replace(/<a:font script="Hans" typeface="[^"]*"\/>/g, `<a:font script="Hans" typeface="${EA_FONT}"/>`); // 简体中文按脚本取字体时也用同一字体
  zip.file('ppt/theme/theme1.xml', th);

  const p4 = 'ppt/slides/slide4.xml';
  let x4 = await zip.file(p4).async('string');
  const ids = ['P4_step2', 'P4_step3'].map((n) => { const m = x4.match(new RegExp('<p:cNvPr id="(\\d+)" name="' + n + '"')); if (!m) throw new Error('第 4 页找不到 ' + n); return m[1]; });
  let tid = 3;
  const click = (spid) => {
    const a = tid++, b = tid++, c = tid++, d = tid++;
    return `<p:par><p:cTn id="${a}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="${b}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="${c}" presetID="1" presetClass="entr" presetSubtype="0" fill="hold" nodeType="clickEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:set><p:cBhvr><p:cTn id="${d}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="${spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>`;
  };
  const timing = `<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>${ids.map(click).join('')}</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>`;
  if (!x4.includes('</p:sld>') || x4.includes('<p:timing>')) throw new Error('第 4 页结构与预期不符');
  x4 = x4.replace('</p:sld>', timing + '</p:sld>');
  zip.file(p4, x4);
  for (const n of Object.keys(zip.files)) if (zip.files[n].dir) delete zip.files[n]; // 不留文件夹条目
  fs.writeFileSync(OUT, await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));


  // 讲稿.md
  const main = scripts.filter((r) => !/^B/.test(r[0]));
  const total = main.reduce((a, r) => a + count(r[3]), 0), secs = main.reduce((a, r) => a + r[2], 0);
  const mmss = (t) => Math.floor(t / 60) + ' 分 ' + String(t % 60).padStart(2, '0') + ' 秒';
  const md = [];
  md.push('# 答辩讲稿（第 1 版）', '',
    '由 `build/build_deck_v1.js` 生成，与 `答辩PPT_v1.pptx` 各页的演讲者备注一致；改讲稿请改脚本后重新生成。第 0 版讲稿见 `讲稿_v0.md`。', '',
    '- 正式页 ' + main.length + ' 页，讲稿共 **' + total + ' 字**（只计汉字、字母、数字；不计括号里的舞台提示与【待填】），合计 **' + mmss(secs) + '**，留给限时 5 分钟约 ' + (300 - secs) + ' 秒余量。',
    '- 计时算法：每页秒数 = 字数 ÷ 230 × 60（向上取整）＋ 停顿；翻页每次 2 秒，第 4 页两次点击加 4 秒，第 7 页播放视频加 14 秒。语速放慢到每分钟 200 字时，总时长约多 ' + Math.round(total / 200 * 60 - total / 230 * 60) + ' 秒。',
    '- 【 】里是数据或录像到位后要填的话；（ ）里是动作提示，不念。',
    '- 超时的删减顺序：第 6 页最后一句 → 第 9 页“下一步……”一句 → 第 5 页最后一句。', '',
    '| 页 | 内容 | 字数 | 秒数 | 累计 |', '|---|---|---|---|---|');
  let acc = 0;
  main.forEach((r) => { acc += r[2]; md.push('| ' + r[0] + ' | ' + r[1] + ' | ' + count(r[3]) + ' | ' + r[2] + ' | ' + mmss(acc) + ' |'); });
  md.push('', '## 正式页', '');
  main.forEach((r) => {
    md.push('### 第 ' + r[0] + ' 页　' + r[1] + '（' + count(r[3]) + ' 字，约 ' + r[2] + ' 秒）', '', r[3], '');
    if (r[4]) md.push('> 备注：' + r[4].replace(/\n/g, '\n>\n> '), '');
  });
  md.push('## 备用页（不讲，答疑时翻到）', '');
  scripts.filter((r) => /^B/.test(r[0])).forEach((r) => { md.push('- **' + r[0] + '　' + r[1] + '**：' + r[4].replace(/\n/g, ' ')); });
  md.push('');
  fs.writeFileSync(path.join(OUT_DIR, '讲稿.md'), md.join('\n'), 'utf8');
  console.log('written', OUT, '| slides', main.length + scripts.length - main.length, '| 讲稿', total, '字', secs, '秒');
})().catch((e) => { console.error(e); process.exit(1); });
