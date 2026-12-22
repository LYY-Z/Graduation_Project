// 答辩 PPT 第 0 版的生成脚本。
// 用法：  NODE_PATH=<装有 pptxgenjs 的 node_modules>  node build_deck.js
// 产出：  ../答辩PPT_v0.pptx、../讲稿.md
// 依赖：  pptxgenjs（及其自带的 jszip）；pptx 技能目录下的 scripts/apply_theme.js（路径由环境变量 PPTX_SKILL 给出）。
// 图：    ../figs/*.png（由 ../figs/make_defense_figs.py 与 make_media.py 生成）；论文图取自 ../../thesis_draft/figs/。
// 数字：  页面上的数字与 ../figs/defense_fig_data.json 一致；改数先改该文件并重画图，再改本文件 DATA 段。
const pptxgen = require('pptxgenjs');
const path = require('path');
const fs = require('fs');

const HERE = __dirname;
const OUT_DIR = path.join(HERE, '..');
const FIG = path.join(HERE, '..', 'figs');
const TFIG = path.join(HERE, '..', '..', 'thesis_draft', 'figs');
const OUT = path.join(OUT_DIR, '答辩PPT_v0.pptx');
const FD = JSON.parse(fs.readFileSync(path.join(FIG, 'defense_fig_data.json'), 'utf8'));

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
const TY = 0.47, TH = 0.95;             // 标题区：上边距 1.2 cm，最多两行
const BY = 1.6;                         // 主体区顶
const FY = 6.92;                        // 页脚
const cm = (v) => v / 2.54;
const N_MAIN = 9;

pres.defineSlideMaster({
  title: 'COVER', background: { color: 'FFFFFF' },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: ML, y: 2.0, w: 6.7, h: 1.5, fontSize: 36, bold: true, color: INK, align: 'left', valign: 'top', margin: 0, lang: 'zh-CN' }, text: '' } },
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
}
function fig(s, name, x, y, wcm, hcm, alt) { img(s, path.join(FIG, name + '.png'), x, y, cm(wcm), cm(hcm), name, alt); }
function note(s, text, x, y, w, h = 0.3) { txt(s, text, { x, y, w, h, fontSize: 14, color: GRAY, name: '条件说明' }); }

const SECTIONS = ['问题', '方法', '实验', '结果', '总结'];
function footer(s, sec, page) {
  if (sec) {
    const r = [];
    SECTIONS.forEach((n, i) => { r.push({ text: n + (i < SECTIONS.length - 1 ? '　' : ''), options: { color: n === sec ? INK : GRAY, bold: n === sec } }); });
    txt(s, r, { x: ML, y: FY, w: 5, h: 0.28, fontSize: 12, valign: 'middle', name: '导航' });
  }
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
function speak(s, page, head, sec, text, extra) {
  const lines = [text];
  if (extra) lines.push('', '——备注——', extra);
  s.addNotes(lines.join('\n'));
  scripts.push([page, head, sec, text, extra || '']);
}

// ---------------------------------------------------------------- 数据（与 figs/defense_fig_data.json 一致）
const M = FD.main.mean, J = FD.main.judge;
const FC = FD.flag_checks, SJ = FD.survival_split.survival.judge;
const K4fall = FD.k4_outcomes.rows.map((r) => Math.round(r[4] * 100)), K4min = Math.min(...K4fall), K4max = Math.max(...K4fall);
const PEND = '待数据';

// ================================================================ 正式页
pres.addSection({ title: '正式页' });

// ---- 1 封面
{
  const s = pres.addSlide({ masterName: 'COVER', sectionTitle: '正式页' });
  s.addText('机器人自适应运动控制方法\n研究与实现', { placeholder: 'title', lang: 'zh-CN' });
  txt(s, '轮足机器人多电机突发失效下的腿间参数共享控制策略', { x: ML, y: 3.55, w: 6.7, h: 0.8, fontSize: 20, color: GRAY, name: '副标题' });
  txt(s, [
    { text: '（姓名）', options: { breakLine: true } },
    { text: '（专业班级）', options: { breakLine: true } },
    { text: '指导教师：（指导教师）', options: { breakLine: true } },
    { text: '（日期）', options: {} },
  ], { x: ML, y: 4.75, w: 6.7, h: 1.7, fontSize: 20, name: '答辩人信息', lineSpacingMultiple: 1.25 });
  img(s, path.join(FIG, 'media', 'cover_frame_placeholder.png'), 7.75, 1.75, 4.95, 4.95 * 632 / 842, '封面画面', '机器人在仿真中行驶的一帧（占位）');
  note(s, 'Unitree Go2-W，仿真中行驶的一帧（占位画面：MuJoCo 渲染）', 7.75, 1.75 + 4.95 * 632 / 842 + 0.12, 4.95);
  badges(s, ['占位画面']);
  speak(s, '1', '标题', 10,
    '各位老师好，我是（姓名）。我的毕业设计题目是机器人自适应运动控制方法研究与实现，指导教师是（指导教师）老师。',
    '占位：姓名、专业班级、指导教师、日期；右侧画面定稿时换成 Isaac Lab 中共享网络无失效行驶的一帧截图（分镜 V0），图下小字改为“Unitree Go2-W，Isaac Lab 仿真”。副标题为建议，需与论文封面一致。学校名与校徽由答辩人自行添加。');
}

// ---- 2 问题与要求
{
  const s = newSlide('正式页', '2 / 9', '问题', '行驶中任意 1–4 个电机失效：2516 种情形，要求继续行驶');
  fig(s, 'fig3-1_slide', ML, BY, 16.5, 10.9, '16 个电机的编号与失效示例');
  const rx = 7.45, rw = W - ML - rx;
  fig(s, 'N1_combos', rx, BY + 0.05, 13.0, 6.0, '失效组合数：16、120、560、1820，合计 2516');
  txt(s, [{ text: '失效', options: { color: GRAY } }, { text: '　电机输出力矩突降为零，行驶中发生' }], { x: rx, y: 4.45, w: rw, h: 0.4, fontSize: 18, name: '失效定义' });
  txt(s, [{ text: '要求', options: { color: GRAY } }, { text: '　保持直立，并继续按速度指令行驶' }], { x: rx, y: 4.98, w: rw, h: 0.4, fontSize: 18, name: '要求' });
  note(s, '失效位置已知；失效后不恢复；平地', rx, 5.62, rw);
  speak(s, '2', '问题与要求', 34,
    '我研究的对象是这台轮足机器人。它有四条腿，每条腿上有髋、大腿、小腿三个关节电机和一个轮电机，一共十六个。行驶中如果有电机突然失去力矩，比如图中红色的这三个，机器人就可能失稳。我考虑同时失效一到四个电机的全部情形，共两千五百一十六种。目标是用一个控制策略应对所有这些情形，并且失效之后不只是不倒，还要继续按指令行驶。',
    '翻到下一页时说：“这么多情形，已有的工作是怎么处理的？”');
}

// ---- 3 定位与三种网络
{
  const s = newSlide('正式页', '3 / 9', '问题', '已有工作多针对单关节或单腿故障；本文比较三种网络结构');
  txt(s, '代表性工作的故障设定', { x: ML, y: BY + 0.25, w: 4.5, h: 0.35, fontSize: 16, color: GRAY, name: '表题' });
  table3(s, [
    ['工作', '故障数', '跨腿', '行驶中'],
    ['Kim 等，2024', '1', '—', '否'],
    ['Xu 等，2025', '4', '一至两腿', '是'],
    ['ReLimb，2026', '整腿（4 条）', '是', '是'],
    ['本文', '任意 4 个电机', '是', '是'],
  ], { x: ML, y: BY + 0.7, colW: [1.52, 1.52, 0.98, 0.78], fontSize: 14, rowH: 0.46, name: '文献小表' });
  note(s, '故障数为最多同时故障的个数；完整对比见论文表 1-1', ML, BY + 0.7 + 0.46 * 5 + 0.15, 4.8, 0.55);
  fig(s, 'N2_three_networks', W - ML - cm(18.5), BY - 0.02, 18.5, 12.7, '三种网络结构：整机网络、对称网络、共享网络');
  speak(s, '3', '已有工作的定位与三种网络', 30,
    '已有的容错控制工作，多数针对单个关节，或者同一条腿内的几个关节；以任意几个电机为单位、可以跨腿的评测，在我查到的文献里还比较少。网络结构上，常见的是左边的整机网络，一次输出十六个电机的指令；中间是在它的基础上加入左右对称。我采用右边这种，让四条腿共用一个网络，论文中称为共享网络。前两种作为对照。',
    '页末说：“四条腿具体怎么共用一个网络，看下一页。”表中三行文献取自论文表 1-1 中已逐行更正的条目（Kim、Xu、ReLimb）。');
}

// ---- 4 方法：观测对齐（分三步出现）
{
  const s = newSlide('正式页', '4 / 9', '方法', '共享网络：同一个腿网络调用四次，各腿读入自身视角的观测');
  const ws = [9.0, 12.4, 9.2];
  let x = ML;
  ws.forEach((wc, i) => { fig(s, 'N3_step' + (i + 1), x, BY, wc, 10.9, ['例：左前腿小腿电机失效', '左前腿、右后腿两个视角', '汇入同一个腿网络'][i]); x += cm(wc); });
  txt(s, '右侧腿做左右镜像；后腿做前后换位，并附加 1 位前后腿标志位', { x: ML, y: 6.08, w: CW, h: 0.4, fontSize: 18, name: '补充说明' });
  speak(s, '4', '方法：共享网络与观测对齐', 42,
    '共享网络只有一个腿网络，每个控制周期调用四次，每次输出一条腿四个电机的指令。四条腿要共用，输入的排列必须一致，所以把整机观测按每条腿自己的视角重排：自己排第一，然后是对侧腿、同侧腿、对角腿。（点击）看这个例子，失效的是左前腿的小腿电机。轮到左前腿计算时，失效在它自己身上；轮到右后腿时，失效在它的对角腿上。（点击）两次用的是同一个网络。右侧的腿再做左右镜像，后腿另加一位标志区分前后。这样，每条腿的经验都在训练同一组参数。',
    '本页有两次点击：“看这个例子”之前点第一次（出现中间两个视角），“两次用的是同一个网络”之前点第二次（出现右侧腿网络）。动画只用“出现”。导出 PDF 时三部分同时显示。翻页时说：“方法讲完了，下面说怎么评测。”');
}

// ---- 5 实验设计
{
  const s = newSlide('正式页', '5 / 9', '实验', '行驶 5 s 后注入失效，以行驶成功率在 357 类失效上比较');
  fig(s, 'fig3-3_slide', ML, BY - 0.05, 30.6, 4.5, '单个评测回合的时间线');
  txt(s, '行驶成功 = 全程未倒 + 判定窗内沿指令方向的平均速度 ≥ 指令的一半', { x: ML, y: 3.5, w: CW, h: 0.45, fontSize: 20, name: '成功判据' });
  fig(s, 'N4_eval_scale', ML, 4.4, 15.0, 4.4, '评测规模：2516 种组合，1276 个镜像类，开发集 357 类，每个模型 55100 个回合');
  table3(s, [
    ['仿真与算法', 'Isaac Lab；PPO；4096 个并行环境'],
    ['训练', '各 10000 次迭代；有效随机种子：共享、对称网络各 4 个，整机网络 3 个'],
    ['比较对象', '整机网络、对称网络、共享网络'],
    ['判定', '差值超过判别阈值 0.05 才算有差别；规则在取得数据前确定'],
  ], { x: 6.95, y: 4.3, colW: [1.45, 4.3], fontSize: 16, rowH: 0.4, header: false, firstColGray: true, name: '实验设置表' });
  speak(s, '5', '实验设计', 28,
    '实验在 Isaac Lab 仿真中用 PPO 算法训练。评测时，机器人先正常行驶五秒，第五秒注入失效，再行驶十五秒。行驶成功要求全程不倒，并且失效后沿指令方向的平均速度不低于指令的一半。失效组合按左右镜像归并后，抽取三百五十七类做比较。两种网络的成功率相差超过零点零五才算有差别，这条规则在看数据之前就定下了。',
    '种子数取自解封读数表：共享网络 4 个、对称网络 4 个、整机网络 3 个有效种子；整机网络另有 2 次训练未通过事先规定的有效性检查，说明在备用页 B1。翻页时说：“按这个办法评下来，结果是这样的。”');
}

// ---- 6 主结果
{
  const s = newSlide('正式页', '6 / 9', '结果', '失效 2 个和 3 个电机时，共享网络的行驶成功率高于两种对照');
  fig(s, 'N5_main_result', ML, BY - 0.05, 21.8, 11.6, '各失效电机数下三种网络的行驶成功率');
  note(s, '平地仿真；开发集 357 类；第 10000 次迭代；共享、对称网络各 4 个随机种子，整机网络 3 个有效种子；柱高为均值，圆点为单个种子', ML, 6.18, 8.6, 0.55);
  const rx = 9.5, rw = W - ML - rx;
  txt(s, '共享网络 − 较好的对照（对称网络）', { x: rx, y: 2.25, w: rw, h: 0.35, fontSize: 14, color: GRAY, name: '表题' });
  table3(s, [
    ['<k>', '差值', '阈值', '判定'],
    ['2', J.k2.diff, J.k2.threshold, J.k2.cat],
    ['3', J.k3.diff, J.k3.threshold, J.k3.cat],
  ], { x: rx, y: 2.65, colW: [0.5, 1.05, 0.8, 0.85], fontSize: 18, rowH: 0.5, align: ['left', 'left', 'left', 'left'], name: '判定小表' });
  txt(s, '16 个交叉配对全部为正', { x: rx, y: 4.35, w: rw, h: 0.4, fontSize: 18, name: '交叉配对' });
  txt(s, '领先体现在继续按指令行驶上；存活率之差未超过阈值', { x: rx, y: 4.95, w: rw, h: 0.8, fontSize: 18, name: '拆分读法' });
  speak(s, '6', '主结果', 36,
    '这是主要结果。横轴是同时失效的电机数，纵轴是行驶成功率，橙色是共享网络，蓝色和灰色是两种对照，圆点是各个随机种子。没有失效时，三种网络相互接近。失效两个电机时，共享网络是零点八一五，较好的对照是零点七三五；失效三个时，是零点五二八和零点四二八。按事先定好的阈值，共享网络在这两档上都高于两种对照。失效四个电机的情形，我在最后说明。',
    '数据：解封读数表 T01_main10000_values.csv（逐种子与均值）与 T02_main10000_compare.csv（判定），由 figs/read_readout.py 读入；判定类别“高于”。\n其余判定情形的备选标题（结果若有变动时用）：\n· 未超过阈值：失效 2 个和 3 个电机时，共享网络与对称网络之差未超过判别阈值\n· 只有一档超过：失效（2 或 3）个电机时共享网络高于对照，另一档未超过判别阈值\n· 低于：失效 2 个和 3 个电机时，共享网络的行驶成功率低于对称网络\n翻页时说：“成功率是统计出来的数，下面看一个具体的回合。”');
}

// ---- 7 视频对比（占位）
{
  const s = newSlide('正式页', '7 / 9', '结果', '同一失效、同一指令、同一随机条件下，三种网络的一个回合', { placeholder: '占位画面' });
  const gap = 0.118, pw = (CW - 2 * gap) / 3, ph = pw * 3 / 4;
  const names = [['plain', '整机网络'], ['sym', '对称网络'], ['leg', '共享网络']];
  names.forEach(([net, nm], i) => {
    const x = ML + i * (pw + gap);
    swatch(s, net, x, BY + 0.07, 0.22);
    txt(s, nm, { x: x + 0.32, y: BY, w: pw - 0.4, h: 0.36, fontSize: 20, valign: 'middle', name: '网络名-' + net });
    img(s, path.join(FIG, 'media', 'v1_slot_' + net + '.png'), x, BY + 0.48, pw, ph, '视频位-' + net, nm + '的画面（占位）');
    txt(s, '结局：待片段选定', { x, y: BY + 0.48 + ph + 0.08, w: pw, h: 0.32, fontSize: 16, color: GRAY, name: '结局-' + net });
  });
  note(s, 'Isaac Lab 仿真；同一失效组合、同一速度指令、同一组随机条件；1 倍速，单次连续回合，未剪接；片段选取规则见论文', ML, 5.62, CW);
  txt(s, '当前为占位画面：MuJoCo 中无失效行走的同一时刻截图。成片录制后替换三个画面，并补上失效电机名称、本类成功率与结局。', { x: ML, y: 5.95, w: CW, h: 0.6, fontSize: 14, color: RED, name: '占位说明' });
  speak(s, '7', '视频对比', 34,
    '下面看一个具体的回合。三个画面是同一个失效组合、同一个速度指令、同样的随机条件，只有网络不同。这个组合是按规则选的：三种网络在它上面的成功率，最接近各自的平均水平。（点击播放，12 秒。播放中说下面两句。）第五秒，红色标出的【数据位：电机名】失效。【数据位：按实际画面写一句，只描述看得到的事实】。（视频停在最后一帧。）画面右上角是这一类一百个回合的成功率，供对照。',
    '视频位：三个画面各 ' + pw.toFixed(2) + ' × ' + ph.toFixed(2) + ' 英寸（' + (pw * 2.54).toFixed(1) + ' × ' + (ph * 2.54).toFixed(1) + ' 厘米，4:3），左上角分别在 x = ' + names.map((_, i) => (ML + i * (pw + gap)).toFixed(2)).join('、') + '，y = ' + (BY + 0.48).toFixed(2) + ' 英寸，间隔 0.3 厘米。\n嵌入方法：成片（V1，三画面合成为一个 mp4，约 1920 × 480，H.264）放在 07_thesis/media/isaac/；在 PowerPoint 中删去三张占位图，“插入—视频—此设备”选入该 mp4（嵌入，不用链接），拉到三个画面合起来的位置（x = ' + ML.toFixed(2) + '，宽 ' + CW.toFixed(2) + ' 英寸）；“播放”选“单击时”，“海报框架”设为关键帧拼图；若三段视频是分开的文件，则各放入一个画面位并设为“与上一动画同时”。视频内应烧录计时、失效提示、本类成功率与结局（分镜 4.3 节）。若画面来自 MuJoCo，条件说明第一项改为“MuJoCo 仿真（策略未重新训练）”。\n标题定稿写法：“同一失效、同一指令下的一个回合：电机（名称）失效后，（三种网络各自的结局）”；若三种网络结局相同，写“……三种网络在这个回合都（结局）”。\n视频放不出来时：不等待、不重试，直接讲静帧。翻页时说：“一个回合说明不了全部，所以还做了下面三项检验。”');
}

// ---- 8 三项检验（占位）
{
  const s = newSlide('正式页', '8 / 9', '结果', '补充检验：公平对照下结论不变，延迟与换仿真器后顺序一致', { placeholder: true });
  fig(s, 'N6_three_checks', ML, BY - 0.05, 30.6, 9.2, '三项检验并排小图（数据待填）');
  const lefts = [0.075, 0.405, 0.735], fw = cm(30.6);
  const reads = [
    [{ text: '占位：', options: { color: RED } }, { text: '共享网络高于公平对照网络和无前后换位的变体' }],
    [{ text: '延迟 0.2 s 时共享网络仍高出 ' + FC.d020.k2.diff.replace('+', '') + '，判定不变' }],
    [{ text: '占位：', options: { color: RED } }, { text: '换仿真器后，三种网络的高低顺序一致' }],
  ];
  reads.forEach((r, i) => txt(s, r, { x: ML + fw * lefts[i], y: 5.28, w: 3.45, h: 0.8, fontSize: 18, name: '读法-' + 'abc'[i] }));
  note(s, [{ text: '（a）种子数待定；（b）种子 1、2；（c）策略未重新训练；' }, { text: 'k', options: { italic: true, fontFace: 'Times New Roman' } }, { text: ' = 3 及其余检验见备用页 B4–B6' }], ML, 6.3, CW);
  speak(s, '8', '三项检验', 38,
    '为了确认结果靠得住，我做了三项检验。第一，三种网络在输入方式和参数量上也有差别，所以补了一个把这些差别拉平的公平对照网络，并做了去掉前后换位的消融，结果是【数据位】。第二，把失效标志延迟零点零四到零点二秒，模拟失效信号来得晚的情况，判定类别没有变化。第三，把策略原样放到另一个仿真器 MuJoCo 里评测，【数据位：无失效与有失效各半句】。',
    '占位处：（a）公平对照与消融、（c）换仿真器均无数据，图中为“待数据”虚线框，读法句按“高于”情形先写并标了红色“占位：”；（b）标志延迟已填实数（读数表 T12、T12b，种子 1、2）：共享 − 对称在延迟 0.04、0.10、0.20 s 下，k = 2 为 ' + FC.d004.k2.diff + '、' + FC.d010.k2.diff + '、' + FC.d020.k2.diff + '，k = 3 为 ' + FC.d004.k3.diff + '、' + FC.d010.k3.diff + '、' + FC.d020.k3.diff + '，判定均不变。注意：同一张读数表里，漏报、同腿错位、镜像错位三种标志错误下差值未超过阈值（见备用页 B5），被问到标志不准时要如实说。标题按三项都支持主结果的情形写。\n备选标题：\n· 两项支持、一项未能判断：补充检验：两项支持主结果，（某项）未能判断\n· 公平对照未超过阈值：补充检验：公平对照下差值未超过阈值，（其余两项如实写）\n· 换仿真器大幅退化：写明绝对成功率下降多少，不用“稳健”一词\n· 若 Isaac 主结果为“未超过阈值”，（c）只并列两边数值，不作一致性判断（现已不适用）\n翻页时说：“最后总结。”');
}

// ---- 9 总结
{
  const s = newSlide('正式页', '9 / 9', '总结', '总结：建立评测方法并完成受控比较；结果限于平地仿真', { placeholder: true });
  table3(s, [
    ['完成的工作', '电机失效仿真模型与分层评测方法；腿间参数共享与观测对齐的策略网络；与整机网络、对称网络的受控比较及检验'],
    ['主要结果', [{ text: '失效 2 个、3 个电机时，共享网络的行驶成功率高于两种对照，与较好对照之差为 ' + J.k2.diff + '、' + J.k3.diff + '；标志延迟 0.2 s 以内判定不变；公平对照与换仿真器的结果' }, { text: '【待数据】', options: { color: RED } }]],
    ['不足与后续', '结果全部来自平地仿真，未做实机实验；失效位置假定已知；失效 4 个电机时行驶成功率仍低（共享网络 ' + M.leg[4] + '）'],
  ], { x: ML, y: BY + 0.05, colW: [1.55, 5.35], fontSize: 18, rowH: 1.25, header: false, firstColGray: true, name: '总结表' });
  fig(s, 'N5_main_result_small', W - ML - cm(12.9), BY, 12.9, 9.6, '主结果（缩小版）');
  txt(s, '请各位老师批评指正', { x: ML, y: 6.3, w: CW, h: 0.42, fontSize: 20, align: 'center', name: '结束语' });
  speak(s, '9', '总结', 28,
    '最后总结。这项工作建立了多电机失效的仿真模型和评测方法，设计了四条腿共用的共享网络，并与两种整机网络做了受控比较和检验。失效两个和三个电机时，共享网络的行驶成功率高于两种对照。不足有三点：结果全部来自平地仿真，没有实机实验；失效位置假定已知；失效四个电机时成功率仍然偏低。这些是后续要做的工作。我的汇报到这里，请各位老师批评指正。',
    '占位处只剩“主要结果”一行中的公平对照与换仿真器一句（红字【待数据】），填实后去掉角标。标题可在定稿时补入一句主结果，但不超过 30 个字。');
}

// ================================================================ 备用页
pres.addSection({ title: '备用页' });
const B = (n, ttl, opt) => newSlide('备用页', 'B' + n, null, ttl, opt);
const bnote = (s, n, head, text) => { s.addNotes('备用页 B' + n + '（不讲，答疑时用）\n' + text); scripts.push(['B' + n, head, 0, '', text]); };

// ---- B1 逐种子主结果与判定
{
  const s = B(1, '逐种子看：<k> = 2、3 上共享网络的每个种子都高于对照的每个种子');
  const sd = FD.main.seeds, f = (a) => a.map((v) => v.toFixed(3)).join('、');
  txt(s, '逐随机种子的行驶成功率（第 10000 次迭代，开发集）', { x: ML, y: BY, w: 7, h: 0.32, fontSize: 14, color: GRAY, name: '表题' });
  table3(s, [
    ['网络', '有效种子数', '<k> = 2 各种子', '<k> = 3 各种子'],
    ['共享网络', '4', f(sd.leg[2]), f(sd.leg[3])],
    ['对称网络', '4', f(sd.sym[2]), f(sd.sym[3])],
    ['整机网络', '3', f(sd.plain[2]), f(sd.plain[3])],
  ], { x: ML, y: BY + 0.4, colW: [1.5, 1.5, 4.5, 4.5], fontSize: 16, rowH: 0.46, name: '逐种子表' });
  txt(s, '各档均值与判定', { x: ML, y: 4.0, w: 7, h: 0.32, fontSize: 14, color: GRAY, name: '表题2' });
  table3(s, [
    ['网络', '无失效', '<k> = 1', '<k> = 2', '<k> = 3', '<k> = 4'],
    ['共享网络', ...M.leg], ['对称网络', ...M.sym], ['整机网络', ...M.plain],
  ], { x: ML, y: 4.4, colW: [1.5, 1.05, 1.05, 1.05, 1.05, 1.05], fontSize: 16, rowH: 0.42, name: '均值表' });
  table3(s, [
    ['<k>', '共享 − 对称', '阈值', '交叉配对为正', '判定'],
    ['2', J.k2.diff, J.k2.threshold, J.k2.pairs, J.k2.cat],
    ['3', J.k3.diff, J.k3.threshold, J.k3.pairs, J.k3.cat],
  ], { x: 7.75, y: 4.4, colW: [0.5, 1.4, 0.8, 1.55, 0.7], fontSize: 16, rowH: 0.42, name: '判定表' });
  note(s, '整机网络另有 2 次训练未通过事先规定的有效性检查（无失效行驶成功率为 0.728、0.749，低于 0.90 的下限），不参与比较', ML, 6.22, CW, 0.55);
  bnote(s, 1, '逐随机种子的主结果表与判定表', '数据取自解封读数表 T01、T02；无失效、k = 1、k = 4 的逐种子值在 figs/defense_fig_data.json 的 main.seeds 中。整机网络无效的两次训练为种子 3、5（读数表 T16：第 10000 次迭代无失效行驶成功率 0.728、0.749）。');
}

// ---- B2 存活率与行驶成功率拆分
{
  const s = B(2, '领先体现在继续按指令行驶上；存活率之差未超过阈值');
  fig(s, 'B2_survival_split', ML, BY, 22.0, 10.2, '存活率与行驶成功率拆分');
  txt(s, '行驶成功 = 存活 + 速度达标。共享网络与对称网络的存活率之差为 ' + SJ.k2.diff.replace('-', '−') + '、' + SJ.k3.diff + '（失效 2 个、3 个电机），未超过判别阈值 0.05；行驶成功率之差为 ' + J.k2.diff + '、' + J.k3.diff + '。差距来自存活回合中的速度条件。', { x: 9.6, y: BY + 0.75, w: W - ML - 9.6, h: 2.9, fontSize: 16, name: '读法' });
  note(s, '第 10000 次迭代，开发集；种子数同主结果', 9.6, 4.75, W - ML - 9.6, 0.55);
  bnote(s, 2, '存活率与行驶成功率的拆分', '对应问题“好在哪里”。数据取自解封读数表 T05（存活率）与 T05b（判定）。速度阈值取 0.3、0.5、0.7 时读法一致。');
}

// ---- B3 训练迭代次数
{
  const s = B(3, '训练到 23499 次迭代时，共享与对称网络之差缩小到阈值以内', { placeholder: true });
  img(s, path.join(TFIG, 'fig5-3_longrun.png'), ML, BY, 8.4, 8.4 * 8.0 / 13.97, '论文图5-3', '行驶成功率随训练迭代次数的变化');
  const rx = 9.3, rw = W - ML - rx;
  txt(s, '共享（种子 2）− 对称（种子 1）', { x: rx, y: BY + 0.1, w: rw, h: 0.32, fontSize: 14, color: GRAY, name: '表题' });
  table3(s, [
    ['迭代次数', '<k> = 2', '<k> = 3'],
    ['14500', '+0.053', '+0.080'],
    ['19000', '+0.034', '+0.077'],
    ['23499', '+0.002', '+0.034'],
  ], { x: rx, y: BY + 0.5, colW: [1.3, 1.05, 1.05], fontSize: 16, rowH: 0.42, name: '长训练差值表' });
  txt(s, '结论限定在 10000 次迭代；长训练每种网络只有一次训练，不能判断充分训练后的差别。', { x: rx, y: 4.15, w: rw, h: 1.3, fontSize: 16, name: '读法' });
  note(s, '每条曲线为一次训练；共享网络种子 1 只训练到 14500 次迭代；纵轴不从 0 开始（论文图 5-3）', ML, BY + 8.4 * 8.0 / 13.97 + 0.1, 8.4, 0.55);
  bnote(s, 3, '行驶成功率随训练迭代次数的变化', '对应问题 7。现为每种网络一次训练的旧结果（论文图 5-3 原图）；四种子长训练结果若有，替换图与差值表。');
}

// ---- B4 公平对照与消融
{
  const s = B(4, '公平对照网络拉平了输入路径、噪声参数个数与参数量', { placeholder: true });
  table3(s, [
    ['', '对称网络', '公平对照网络', '共享网络'],
    ['失效信息的输入', '经编码器的 8 维隐变量', '直接读 30 维部署条件向量', '直接读 30 维部署条件向量'],
    ['探索噪声参数', '8 个', '4 个（按关节类型）', '4 个'],
    ['策略网络参数量', '198032', '209296', '208260'],
    ['每步前向次数', '2', '2', '4'],
    ['四腿共用权重与观测对齐', '无', '无', '有'],
  ], { x: ML, y: BY, colW: [2.9, 2.9, 3.2, 3.07], fontSize: 14, rowH: 0.38, name: '差别清单' });
  txt(s, '行驶成功率', { x: ML, y: 4.2, w: 6, h: 0.3, fontSize: 14, color: GRAY, name: '表题' });
  const P = { text: PEND, color: GRAY };
  table3(s, [
    ['网络', '种子数', '<k> = 2', '<k> = 3', '判定'],
    ['共享网络（完整）', '4', M.leg[2], M.leg[3], '—'],
    ['公平对照网络', '3', P, P, P],
    ['无前后换位的共享网络', '3', P, P, P],
    ['无前后腿标志位的共享网络', '2', P, P, '仅供参考'],
  ], { x: ML, y: 4.55, colW: [3.6, 1.2, 1.4, 1.4, 1.6], fontSize: 14, rowH: 0.36, name: '消融表' });
  bnote(s, 4, '公平对照网络与共享网络的差别清单；消融全表', '对应问题 2。差别清单取自论文 4.5 节、5.4 节与表 4-5；公平对照、两项消融的数值均待数据（论文表 5-5、5-6）。种子数为论文表 5-1 所列的计划数。');
}

// ---- B5 稳健性一览
{
  const s = B(5, '标志延迟与误报下判定不变；漏报与错位时差值未超过阈值', { placeholder: true });
  const fd = (k) => FC[k].k2.diff + ' / ' + FC[k].k3.diff;
  const P = { text: PEND, color: GRAY };
  table3(s, [
    ['检验', '设置', '结果'],
    ['失效标志延迟', '延迟 0.04、0.10、0.20 s 后才把失效标志给策略', '共享 − 对称为 ' + fd('d004') + '、' + fd('d010') + '、' + fd('d020') + '，判定均不变'],
    ['标志误报', '随机一个健康电机被报为失效', '共享 − 对称为 ' + fd('false_alarm') + '，判定不变'],
    ['标志漏报与错位', '一个失效电机漏报；标志错到同腿另一电机；错到镜像电机', '共享 − 对称为 ' + fd('miss') + '、' + fd('same_leg') + '、' + fd('mirror') + '，均未超过阈值'],
    ['失效时刻', '第 1 步、第 10 s（原为第 5 s）', P],
    ['力矩上限', '全部电机 ×0.75、×1.5', P],
    ['被动阻力', '无阻力 (0, 0)、双倍上限 (0.4, 1.0)', P],
    ['速度阈值', '0.3、0.7（原为 0.5）', '两个种子：共享 − 对称为 +0.060 / +0.110（0.3）、+0.083 / +0.083（0.7），交叉配对均为正'],
  ], { x: ML, y: BY, colW: [1.9, 5.0, 5.17], fontSize: 14, rowH: 0.5, name: '稳健性表' });
  note(s, [{ text: '开发集，第 10000 次迭代，种子 1、2；差值按 ' }, { text: 'k', options: { italic: true, fontFace: 'Times New Roman' } }, { text: ' = 2 / ' }, { text: 'k', options: { italic: true, fontFace: 'Times New Roman' } }, { text: ' = 3 列出；完整数值见论文 5.6 节各表' }], ML, 6.3, CW);
  bnote(s, 5, '稳健性全表', '对应问题 4、8。标志延迟、误报、漏报与错位三行取自解封读数表 T12b（种子 1、2，2×2 交叉配对，只作描述）；漏报与两种错位下，共享网络对对称网络的差值未超过阈值，即标志不准确时优势不再能读出，要如实说明。速度阈值一行是已有的两个种子结果（论文 5.6 节）。失效时刻、力矩上限、被动阻力三项待数据。');
}

// ---- B6 换仿真器
{
  const s = B(6, '换仿真器：策略原样放入 MuJoCo，判读规则在评测前写定', { placeholder: true });
  txt(s, '两个仿真器的主要差别', { x: ML, y: BY, w: 6, h: 0.3, fontSize: 14, color: GRAY, name: '表题' });
  table3(s, [
    ['项', 'Isaac Lab（PhysX）', 'MuJoCo'],
    ['接触与求解器', 'TGS', '软接触，Newton 求解，椭圆摩擦锥'],
    ['摩擦系数', '静 0.8、动 0.6 两个值', '一个值（主设置取静摩擦值）'],
    ['失效关节被动阻力', '关节摩擦 0.5 N·m + 黏性 0.2', '同样两个系数，按软约束实现'],
    ['关节限速', '求解器内强制', '每步后截断'],
    ['随机量', '质量、摩擦、强度、零偏、指令、噪声', '范围与分布相同，抽样值不同'],
  ], { x: ML, y: BY + 0.35, colW: [1.9, 2.6, 2.9], fontSize: 14, rowH: 0.42, name: '仿真器差别表' });
  const rx = 8.45, rw = W - ML - rx;
  txt(s, '判读规则（事先写定）', { x: rx, y: BY, w: rw, h: 0.3, fontSize: 14, color: GRAY, name: '表题2' });
  txt(s, [
    { text: '1　先查有效性：每个模型在 MuJoCo 中无失效成功率不低于 0.90', options: { breakLine: true } },
    { text: '2　两个仿真器用同一套定义给出类别：更高、较低、未超过阈值、未定', options: { breakLine: true } },
    { text: '3　两边类别相同记为一致；成功率大幅下降时照实标注，不用“稳健”一词', options: { breakLine: true } },
    { text: '4　不因结果调整物理参数、接口或种子', options: {} },
  ], { x: rx, y: BY + 0.42, w: rw, h: 3.0, fontSize: 14, paraSpaceAfter: 8, name: '规则' });
  txt(s, [{ text: '无失效（审查前代码，种子 1、2）：三种网络在两个仿真器中的成功率相差不超过 0.012。有失效的结果' }, { text: '【待数据】', options: { color: RED } }], { x: ML, y: 5.55, w: CW, h: 0.7, fontSize: 16, name: '结果' });
  bnote(s, 6, '换仿真器：差别表、无失效对照、判读规则', '对应问题 1。差别表与规则取自 05_experiments/sim2sim_mujoco_2026-12-22/SIM2SIM_PLAN.md 第 2、4 节；无失效的 0.012 来自 NO_FAULT_VALIDATION.md（审查前代码跑出，正式值以 results/formal/ 为准，解封后替换）。');
}

// ---- B7 k = 4 回合构成
{
  const s = B(7, '失效 4 个电机时，' + K4min + '%–' + K4max + '% 的回合摔倒，其余多为速度不达标');
  fig(s, 'B7_k4_outcomes', ML, BY, 26.0, 9.6, '失效 4 个电机时的回合构成');
  txt(s, '三种网络在这一档的行驶成功率都不高（共享 ' + M.leg[4] + '，对称 ' + M.sym[4] + '，整机 ' + M.plain[4] + '）；论文对这一档只作描述，不参与判定。', { x: ML, y: 5.55, w: CW, h: 0.7, fontSize: 16, name: '读法' });
  note(s, '各网络有效种子的平均（共享、对称网络各 4 个，整机网络 3 个）；第 10000 次迭代，开发集 150 个失效 4 个电机的类，每类 100 个回合', ML, 6.3, CW);
  bnote(s, 7, '失效 4 个电机时的回合构成', '对应问题 3。数据取自解封读数表 T05d（第 10000 次迭代，失效 4 个电机），图中每行是该网络各有效种子的平均。');
}

// ---- B8 相关工作完整对比
{
  const s = B(8, '相关工作对比：本文以任意电机子集为单位，但没有实机实验');
  table3(s, [
    ['文献', '机器人', '故障形式', '最多同时故障数', '跨腿', '行驶中发生', '实机'],
    ['Wu 等，2026', '四足', '锁死', '6', '是', '未说明', '否'],
    ['Kim 等，2024', '四足', '零力矩 / 锁死', '1', '—', '否', '是（Go1）'],
    ['Zhang 等，2025', '四足', '零力矩 / 锁死', '3（单腿内）', '否', '训练为否', '是（Go1）'],
    ['Xu 等，2025', '四足', '零力矩', '4', '一至两腿', '是', '是（Go2）'],
    ['Li 等，2026', '六足', '零力矩 / 锁死', '3（单腿内）', '否', '未说明', '是（JetHexa）'],
    ['Sun 等，2026', 'Go2', '零力矩 / 锁死', '2（训练仅单关节）', '否', '是', '是'],
    ['Wei 等，2025', 'Go2', '零力矩', '1', '—', '未说明', '否'],
    ['ReLimb，2026', '轮足', '肢体截断 / 失力 / 断电', '整腿（4 条）', '是', '是', '是'],
    ['本文', 'Go2-W', '零力矩', '4（任意电机）', '是', '是', '否'],
  ], { x: ML, y: BY - 0.05, colW: [1.75, 1.0, 2.5, 2.3, 1.2, 1.5, 1.82], fontSize: 13, rowH: 0.34, name: '相关工作表' });
  txt(s, '已有方法的组件在同一训练基础上的评测（单个随机种子，仅供参考）：镜像损失、分层优先级回放与同基础参照之差未超过阈值；镜像数据增广在失效 2 个电机时低 0.154。本文没有把某个已发表方法的完整流程复现后直接比较。', { x: ML, y: 5.35, w: CW, h: 0.95, fontSize: 14, name: '组件评测' });
  note(s, '取自论文表 1-1（其中 1 行原文尚待核对，未列）与表 5-13', ML, 6.38, CW);
  bnote(s, 8, '相关工作完整对比表；已有方法组件的评测', '对应问题 2、5。论文表 1-1 中 Fu 等一行标着待核对原文，本页未列；其余行照表 1-1。年份取自论文引用键，定稿前对照参考文献表核对一遍。');
}

// ---- B9 未见失效组合
{
  const s = B(9, '未见过的三腿失效组合上，三种网络的成功率下降均未超过阈值');
  img(s, path.join(TFIG, 'fig5-5_probe_result.png'), ML, BY, 7.3, 7.3 * 8.0 / 13.97, '论文图-未见组合', '六次训练在见过与未见的三腿组合上的行驶成功率');
  const rx = 8.25;
  txt(s, '见过与未见组合的行驶成功率（256 种三腿组合）', { x: rx, y: BY + 0.1, w: W - ML - rx, h: 0.3, fontSize: 14, color: GRAY, name: '表题' });
  table3(s, [
    ['网络', '见过', '未见', '差值', '阈值'],
    ['共享网络', '0.596', '0.587', '+0.009', '0.050'],
    ['对称网络', '0.478', '0.469', '+0.009', '0.065'],
    ['无前后换位', '0.472', '0.462', '+0.010', '0.050'],
  ], { x: rx, y: BY + 0.5, colW: [1.55, 0.72, 0.72, 0.78, 0.68], fontSize: 14, rowH: 0.42, name: '未见组合表' });
  txt(s, '“未见”指已知电机以新的三腿搭配出现；每个电机、每对跨腿电机在训练中都出现过。', { x: rx, y: 4.2, w: W - ML - rx, h: 1.2, fontSize: 16, name: '读法' });
  note(s, '种子 1，10000 次迭代；每组柱为一次训练；四条腿选三条、每腿一个失效电机，共 256 种，分两组互相留出', ML, BY + 7.3 * 8.0 / 13.97 + 0.12, 7.3, 0.55);
  bnote(s, 9, '未见失效组合的小规模评测', '对应“泛化”类提问。数据为已有结果（论文表 5-7 与对应图），非占位。');
}

// ---- B10 失效模型与训练设置
{
  const s = B(10, '失效模型：力矩置零并加被动阻力；三种网络用同一套 PPO 设置');
  img(s, path.join(TFIG, 'fig3-4_fault_scene.png'), ML, BY, 6.6, 6.6 * 5.6 / 13.97, '论文图-失效场景', '电机失效场景示意');
  txt(s, [
    { text: '失效：电机强度系数置零，主动力矩为零，关节仍可被外力带动', options: { breakLine: true } },
    { text: '被动阻力（滑动时）：τ ≈ −η·ω − τ', options: {} }, { text: 'f', options: { subscript: true } }, { text: '·sgn(ω)，ω 为关节角速度', options: { breakLine: true } },
    { text: '训练：η 在 [0, 0.2] N·m·s/rad、τ', options: {} }, { text: 'f', options: { subscript: true } }, { text: ' 在 [0, 0.5] N·m 内均匀抽取；评测取上限', options: { breakLine: true } },
    { text: '两个系数为仿真取值，未经实机辨识', options: {} },
  ], { x: ML, y: 4.45, w: 6.9, h: 2.0, fontSize: 14, paraSpaceAfter: 6, name: '失效模型' });
  const rx = 8.0;
  txt(s, 'PPO 主要超参数', { x: rx, y: BY, w: 4, h: 0.3, fontSize: 14, color: GRAY, name: '表题' });
  table3(s, [
    ['并行环境数', '4096'],
    ['每次迭代每环境步数', '24'],
    ['每次迭代更新', '5 个周期 × 4 个小批量'],
    ['学习率', '初值 0.001，按 KL 散度自适应'],
    ['折扣因子 γ', '0.99'],
    ['GAE 参数 λ', '0.95'],
    ['裁剪系数 ε', '0.2'],
    ['熵系数', '0.01'],
  ], { x: rx, y: BY + 0.38, colW: [2.1, 2.6], fontSize: 14, rowH: 0.38, header: false, firstColGray: true, name: 'PPO表' });
  note(s, '奖励函数共 11 项，见论文表 4-7', rx, BY + 0.38 + 0.38 * 8 + 0.3, 4.7);
  bnote(s, 10, '失效模型与被动阻力；奖励与 PPO 超参数', '对应问题 8。取自论文 3.2 节与表 4-6；被动阻力敏感性检验的结果待数据（见 B5）。');
}

// ---- B11 网络结构细节
{
  const s = B(11, '三种网络的详细结构，以及观测对齐下各腿的位置顺序');
  const h1 = 4.6, w1 = h1 * 13.97 / 17.4, w2 = 5.55, h2 = w2 * 11.6 / 13.97;
  img(s, path.join(TFIG, 'fig4-1_three_policies.png'), ML + 0.6, BY - 0.05, w1, h1, '论文图4-1', '三种策略网络结构示意');
  img(s, path.join(TFIG, 'fig4-2_leg_views.png'), ML + 0.6 + w1 + 0.9, BY - 0.05, w2, h2, '论文图4-2', '观测对齐的视角重排');
  note(s, '策略网络参数量：整机网络与对称网络 198032，共享网络 208260；每步调用 1、2、4 次。左图中前后换位记作 S，论文正文记作 P（待统一）', ML, 6.28, CW, 0.55);
  bnote(s, 11, '三种网络的详细结构与参数量；观测对齐的槽位表', '方法细节。直接使用论文图 4-1、4-2（宋体小字图，答疑近看用）。图 4-1 中前后换位记作 S，正文记作 P，两处不一致，定稿前需统一后重出图。');
}

// ---- B12 备用视频与选取规则
{
  const s = B(12, '备用视频与片段选取规则：按偏离量最小选类，不因画面换回合', { placeholder: '占位画面' });
  const mw = 7.4, mh = mw * 1912 / 5092, mx = ML + 0.95;
  img(s, path.join(FIG, 'media', 'v4_healthy_keyframes.png'), mx, BY + 0.38, mw, mh, 'V4关键帧', '无失效行走关键帧（三种网络）');
  txt(s, 'V4　无失效行走（MuJoCo 渲染，种子 1，同一机器人、同一指令）', { x: ML, y: BY, w: 8.4, h: 0.3, fontSize: 14, color: GRAY, name: '表题' });
  ['整机', '对称', '共享'].forEach((n, i) => txt(s, n, { x: ML, y: BY + 0.38 + i * mh / 3, w: 0.9, h: mh / 3, fontSize: 14, valign: 'middle', name: '行名' + i }));
  txt(s, [{ text: 'V2（失效 3 个电机，三画面并排）、V3（共享网络失败的回合，失效 4 个电机）' }, { text: '【待录制】', options: { color: RED } }], { x: ML, y: BY + 0.38 + mh + 0.25, w: 8.4, h: 0.6, fontSize: 14, name: '待录制' });
  const rx = 9.4, rw = W - ML - rx;
  txt(s, '正式页片段（V1）的选取规则', { x: rx, y: BY, w: rw, h: 0.3, fontSize: 14, color: GRAY, name: '表题2' });
  txt(s, [
    { text: '1　候选：开发集中失效 2 个电机的全部 49 类', options: { breakLine: true } },
    { text: '2　对每一类，算三种网络在该类上的成功率与各自平均成功率之差的绝对值之和，取最小的一类', options: { breakLine: true } },
    { text: '3　每种网络取最接近本网络种子均值的那个种子', options: { breakLine: true } },
    { text: '4　在指令速度不低于 0.5 m/s 的配对回合里，取最常见的结局组合中编号最小的回合', options: { breakLine: true } },
    { text: '5　不因画面或结局更换回合', options: {} },
  ], { x: rx, y: BY + 0.42, w: rw, h: 3.6, fontSize: 14, paraSpaceAfter: 7, name: '选取规则' });
  txt(s, [{ text: '所选类的偏离量、结局组合占比' }, { text: '【待片段选定】', options: { color: RED } }], { x: rx, y: 5.55, w: rw, h: 0.6, fontSize: 14, name: '待填' });
  bnote(s, 12, '备用视频 V2、V3、V4；V1 的选取过程', '对应“是不是挑的”。现有素材只有无失效行走（V4）的关键帧；V2、V3 待录制后各占一个画面位嵌入。Isaac Lab 评测是否逐机器人配对需在取片段前核对（分镜第 10 节第 4 条）。');
}

// ---- B13 测试集
{
  const s = B(13, '测试集（244 类）在方法定型后只评测一次', { placeholder: true });
  const P = { text: PEND, color: GRAY };
  table3(s, [
    ['网络', '<k> = 2', '<k> = 3', '<k> = 4'],
    ['共享网络', P, P, P], ['对称网络', P, P, P], ['整机网络', P, P, P],
  ], { x: ML, y: BY + 0.1, colW: [2.2, 1.6, 1.6, 1.6], fontSize: 18, rowH: 0.52, name: '测试集表' });
  txt(s, '测试集中的失效组合在训练时出现过，只是没有用于方法选择；它检验的是方法选择有没有把开发集“用熟”，不是对未见组合的泛化。', { x: ML, y: 4.2, w: 8.2, h: 1.3, fontSize: 16, name: '读法' });
  note(s, '测试集按失效 2、3、4 个电机分别为 15、79、150 类', ML, 5.7, CW);
  bnote(s, 13, '测试集结果', '对应“评测集会不会被用熟”。全部 9 格待数据（论文表 5-4）。');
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
  const ids = ['N3_step2', 'N3_step3'].map((n) => { const m = x4.match(new RegExp('<p:cNvPr id="(\\d+)" name="' + n + '"')); if (!m) throw new Error('第 4 页找不到 ' + n); return m[1]; });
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

  // 讲稿
  const count = (t) => (t.replace(/（[^（）]*）/g, '').match(/[\u4e00-\u9fffA-Za-z0-9]/g) || []).length;
  const main = scripts.filter((r) => !String(r[0]).startsWith('B'));
  const total = main.reduce((a, r) => a + r[2], 0);
  let md = '# 答辩讲稿（第 0 版）\n\n';
  md += `与 \`答辩PPT_v0.pptx\` 各页的演讲者备注一致，由 \`build/build_deck.js\` 生成，改稿请改该脚本。正式页 ${main.length} 页，合计 ${total} 秒（${Math.floor(total / 60)} 分 ${total % 60} 秒）。\n\n`;
  md += '字数只计汉字、字母与数字，括号里的舞台提示不计。【数据位】是还没有数据的位置，数据到后按分镜第 8 节的长度限制填入：第 8 页每项检验只说一句（不超过 18 字）。必须以实际试讲计时为准；超过 4 分 50 秒时按分镜第 1 节的顺序压缩内容，不提高语速。\n\n';
  md += '| 页 | 内容 | 秒数 | 字数 |\n|---|---|---|---|\n';
  main.forEach((r) => { md += `| ${r[0]} | ${r[1]} | ${r[2]} | ${count(r[3])} |\n`; });
  md += `| 合计 | | ${total} | ${main.reduce((a, r) => a + count(r[3]), 0)} |\n\n`;
  main.forEach((r) => {
    md += `## 第 ${r[0]} 页　${r[1]}（${r[2]} 秒）\n\n${r[3]}\n\n`;
    if (r[4]) md += r[4].split('\n').map((l) => '> ' + l).join('\n') + '\n\n';
  });
  md += '## 备用页（不讲，答疑时按编号跳转）\n\n| 编号 | 内容 | 说明 |\n|---|---|---|\n';
  scripts.filter((r) => String(r[0]).startsWith('B')).forEach((r) => { md += `| ${r[0]} | ${r[1]} | ${r[4].replace(/\n/g, ' ')} |\n`; });
  fs.writeFileSync(path.join(OUT_DIR, '讲稿.md'), md, 'utf8');
  console.log('written', OUT, 'slides', scripts.length);
})().catch((e) => { console.error(e); process.exit(1); });
