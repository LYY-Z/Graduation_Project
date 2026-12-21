// 用法：node build_deck.js zh|en   （需要 pptxgenjs；NODE_PATH 指向装有它的 node_modules）
// 产出：../组会汇报_精简版_2026-12-22.pptx 或 ../GroupMeeting_Compact_2026-12-22.pptx，
//       以及对应讲稿 md（两种语言各一份）。
const pptxgen = require('pptxgenjs');
const path = require('path');
const fs = require('fs');
const { papers } = require('./content.js');

const lang = process.argv[2] === 'en' ? 'en' : 'zh';
const L = (zh, en) => (lang === 'zh' ? zh : en);
const FONT = lang === 'zh' ? 'Microsoft YaHei' : 'Arial';

const COL = { main: '1F4E79', tint: 'DCE6F2', text: '262626', gray: '7F7F7F', line: 'A6A6A6', pale: 'F2F2F2' };
const OUT = path.join(__dirname, '..');

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE'; // 13.33 x 7.5
pres.author = 'author';
pres.company = '';
pres.title = L('组会汇报（精简版）', 'Group meeting (compact)');

const scripts = []; // 每页讲稿 [title, text]

// ---------- 基本元件 ----------
function title(s, text) {
  s.addText(text, { x: 0.6, y: 0.4, w: 12.1, h: 0.75, fontFace: FONT, fontSize: 26, bold: true, color: COL.main, margin: 0, valign: 'middle', isTextBox: true });
}
function subline(s, text) {
  s.addText(text, { x: 0.6, y: 1.15, w: 12.1, h: 0.4, fontFace: FONT, fontSize: 16, color: COL.gray, margin: 0, valign: 'middle', isTextBox: true });
}
function items(s, list, x, y, w, h, fs) {
  const runs = [];
  list.forEach(([lab, body], i) => {
    runs.push({ text: lab, options: { bold: true, color: COL.main, fontFace: FONT, fontSize: fs, paraSpaceAfter: 10 } });
    runs.push({ text: body, options: { color: COL.text, fontFace: FONT, fontSize: fs, breakLine: i < list.length - 1, paraSpaceAfter: 10 } });
  });
  s.addText(runs, { x, y, w, h, margin: 0, valign: 'top', isTextBox: true });
}
function bottomLine(s, text) {
  s.addText(text, { x: 0.6, y: 6.3, w: 12.1, h: 0.7, fontFace: FONT, fontSize: 16, color: COL.text, margin: 0, valign: 'top', isTextBox: true });
}
function pageNo(s) { s.slideNumber = { x: 12.3, y: 7.05, w: 0.5, h: 0.3, fontFace: FONT, fontSize: 12, color: COL.gray, align: 'right' }; }

// 示意图元件（坐标相对 ox, oy）
let OX = 0, OY = 0;
function bx(x, y, w, h, text, o = {}) {
  pres_slide.addText(text, {
    shape: pres.shapes.RECTANGLE, x: OX + x, y: OY + y, w, h,
    fill: { color: o.tint ? COL.tint : 'FFFFFF' },
    line: { color: o.tint ? COL.main : COL.line, width: 1, dashType: o.dash ? 'dash' : 'solid' },
    fontFace: FONT, fontSize: o.fs || 14, color: o.gray ? COL.gray : COL.text, bold: !!o.bold,
    align: 'center', valign: 'middle', margin: 3,
  });
}
function lbl(x, y, w, h, text, o = {}) {
  pres_slide.addText(text, { x: OX + x, y: OY + y, w, h, fontFace: FONT, fontSize: o.fs || 14, color: o.gray === false ? COL.text : COL.gray, align: o.align || 'center', valign: 'middle', margin: 0, isTextBox: true });
}
function arrow(x1, y1, x2, y2, o = {}) {
  const x = Math.min(x1, x2), y = Math.min(y1, y2);
  pres_slide.addShape(pres.shapes.LINE, {
    x: OX + x, y: OY + y, w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    flipH: x2 < x1, flipV: y2 < y1,
    line: { color: o.color || COL.gray, width: 1.25, endArrowType: o.noHead ? undefined : 'triangle', dashType: o.dash ? 'dash' : 'solid' },
  });
}
let pres_slide = null;

function caption(s, ox, oy, text) {
  s.addText(text, { x: ox, y: oy, w: 4.85, h: 0.3, fontFace: FONT, fontSize: 12, color: COL.gray, align: 'center', margin: 0, isTextBox: true });
}

// ---------- 8 篇论文的示意图 ----------
const DIAG = {
  relimb() {
    bx(1.0, 0, 2.85, 0.65, L('观测（含 16 个失效标志）', 'Observation (with 16 failure flags)'));
    bx(2.85, 0.95, 2.0, 0.55, L('左右镜像', 'Mirror'));
    bx(0, 1.8, 2.0, 0.65, L('整机 MLP', 'Whole-body MLP'), { tint: true });
    bx(2.85, 1.8, 2.0, 0.65, L('同一个 MLP', 'Same MLP'), { tint: true });
    bx(2.85, 2.7, 2.0, 0.5, L('镜像回来', 'Mirror back'));
    bx(1.0, 3.5, 2.85, 0.55, L('取平均 → 动作', 'Average → action'), { bold: true });
    arrow(1.4, 0.65, 1.0, 1.8);
    arrow(3.45, 0.65, 3.85, 0.95);
    arrow(3.85, 1.5, 3.85, 1.8);
    arrow(3.85, 2.45, 3.85, 2.7);
    arrow(1.0, 2.45, 1.7, 3.5);
    arrow(3.85, 3.2, 3.2, 3.5);
    arrow(2.0, 2.12, 2.85, 2.12, { dash: true, noHead: true });
  },
  masa() {
    bx(0, 0.2, 1.05, 2.2, L('整机观测', 'Whole obs.'));
    bx(1.35, 0.2, 1.55, 0.95, L('变换为部件 1 的视角', 'Part 1 frame'));
    bx(1.35, 1.45, 1.55, 0.95, L('变换为部件 2 的视角', 'Part 2 frame'));
    bx(3.2, 0.2, 0.95, 0.95, L('共用策略', 'Shared policy'), { tint: true, fs: 14 });
    bx(3.2, 1.45, 0.95, 0.95, L('共用策略', 'Shared policy'), { tint: true, fs: 14 });
    bx(4.3, 0.2, 0.55, 0.95, L('动作', 'Act.'), { fs: 14 });
    bx(4.3, 1.45, 0.55, 0.95, L('动作', 'Act.'), { fs: 14 });
    arrow(1.05, 0.67, 1.35, 0.67); arrow(1.05, 1.93, 1.35, 1.93);
    arrow(2.9, 0.67, 3.2, 0.67); arrow(2.9, 1.93, 3.2, 1.93);
    arrow(4.15, 0.67, 4.3, 0.67); arrow(4.15, 1.93, 4.3, 1.93);
    arrow(3.67, 1.15, 3.67, 1.45, { dash: true, noHead: true });
    lbl(0, 2.5, 4.85, 0.35, L('两个方框是同一套参数（还可有更多部件）', 'Boxes joined by dashes share parameters (more parts possible)'), { fs: 14 });
    bx(0.5, 3.3, 3.85, 0.65, L('集中式 critic（训练用）', 'Centralized critic (training only)'), { dash: true, gray: true });
  },
  rolt() {
    lbl(0, 0, 4.85, 0.35, L('输入 token', 'Input tokens'));
    pres_slide.addShape(pres.shapes.RECTANGLE, { x: OX, y: OY + 0.4, w: 4.85, h: 1.5, fill: { color: 'FFFFFF' }, line: { color: COL.line, width: 1, dashType: 'dash' } });
    for (let i = 0; i < 4; i++) bx(0.14 + i * 1.17, 0.52, 1.0, 0.55, L('腿 ' + (i + 1), 'Leg ' + (i + 1)));
    bx(0.14, 1.22, 2.2, 0.5, L('动作 token', 'Action token'));
    bx(2.5, 1.22, 2.2, 0.5, L('地形 patch token', 'Terrain patch token'), { fs: 14 });
    arrow(2.42, 1.9, 2.42, 2.4);
    bx(0.4, 2.4, 4.05, 0.9, L('2 层 Transformer\n所有 token 一起处理', '2-layer Transformer\nprocesses all tokens'), { tint: true });
    arrow(2.42, 3.3, 2.42, 3.65);
    bx(1.2, 3.65, 2.45, 0.45, L('关节动作', 'Joint actions'), { bold: true });
  },
  hiorder() {
    bx(1.0, 0, 2.85, 0.6, L('观测', 'Observation'));
    arrow(2.42, 0.6, 2.42, 1.0);
    pres_slide.addShape(pres.shapes.RECTANGLE, { x: OX, y: OY + 1.0, w: 4.85, h: 1.95, fill: { color: 'FFFFFF' }, line: { color: COL.main, width: 1, dashType: 'dash' } });
    lbl(0, 1.05, 4.85, 0.35, L('单元复形（关节为点，加边和面）', 'Cell complex (joints are nodes, plus edges, faces)'));
    bx(0.12, 1.5, 1.4, 0.75, L('12 个关节', '12 joints'), { tint: true, fs: 14 });
    bx(1.72, 1.5, 1.4, 0.75, L('16 条边', '16 edges'), { tint: true, fs: 14 });
    bx(3.32, 1.5, 1.4, 0.75, L('5 个面', '5 faces'), { tint: true, fs: 14 });
    arrow(1.52, 1.87, 1.72, 1.87); arrow(1.72, 1.87, 1.52, 1.87);
    arrow(3.12, 1.87, 3.32, 1.87); arrow(3.32, 1.87, 3.12, 1.87);
    lbl(0, 2.4, 4.85, 0.4, L('Hodge 消息传递', 'Hodge message passing'));
    arrow(2.42, 2.95, 2.42, 3.4);
    bx(1.0, 3.4, 2.85, 0.6, L('各关节的动作', 'Per-joint actions'), { bold: true });
  },
  masq() {
    const ys = [0, 0.75, 1.5, 2.25];
    ys.forEach((y, i) => {
      bx(0, y, 1.75, 0.55, L('腿 ' + (i + 1) + '：35 维观测', 'Leg ' + (i + 1) + ': 35-D obs.'), { fs: 14 });
      bx(3.8, y, 1.05, 0.55, L('腿 ' + (i + 1) + ' 动作', 'Leg ' + (i + 1) + ' act.'), { fs: 14 });
      arrow(1.75, y + 0.27, 2.15, 1.4); arrow(3.35, 1.4, 3.8, y + 0.27);
    });
    bx(2.15, 0.9, 1.2, 1.0, L('共用 actor', 'Shared actor'), { tint: true });
    lbl(0, 2.95, 4.85, 0.35, L('每腿观测里含腿编号', 'Each leg\'s input includes a leg ID'), { fs: 14 });
    bx(0, 3.4, 4.85, 0.6, L('全局 critic（训练用）', 'Global critic (training only)'), { dash: true, gray: true });
  },
  mash() {
    const grp = (y0, nm, ob, ac) => {
      bx(0, y0, 1.75, 0.55, L(nm[0] + '观测 ' + ob + ' 维', nm[2] + ' ' + ob + '-D'), { fs: 14 });
      bx(0, y0 + 0.7, 1.75, 0.55, L(nm[1] + '观测 ' + ob + ' 维', nm[3] + ' ' + ob + '-D'), { fs: 14 });
      bx(2.15, y0 + 0.2, 1.2, 0.85, ac, { tint: true });
      bx(3.8, y0, 1.05, 0.55, L(nm[4] + '动作', nm[5] + ' act.'), { fs: 14 });
      bx(3.8, y0 + 0.7, 1.05, 0.55, L(nm[4] + '动作', nm[5] + ' act.'), { fs: 14 });
      arrow(1.75, y0 + 0.27, 2.15, y0 + 0.5); arrow(1.75, y0 + 0.97, 2.15, y0 + 0.75);
      arrow(3.35, y0 + 0.5, 3.8, y0 + 0.27); arrow(3.35, y0 + 0.75, 3.8, y0 + 0.97);
    };
    grp(0, ['左腿', '右腿', 'Left leg', 'Right leg', '腿', 'Leg'], 32, L('腿 actor\n（共用）', 'Leg actor\n(shared)'));
    grp(1.55, ['左臂', '右臂', 'Left arm', 'Right arm', '臂', 'Arm'], 26, L('臂 actor\n（共用）', 'Arm actor\n(shared)'));
    bx(0, 3.4, 4.85, 0.6, L('集中式 critic（训练用）', 'Centralized critic (training only)'), { dash: true, gray: true });
  },
  jat() {
    bx(0, 0, 1.55, 1.15, L('查询：关节状态、基座状态', 'Query: joint and base state'), { fs: 14 });
    bx(1.65, 0, 1.55, 1.15, L('键：形态邻接 + 损伤掩码', 'Key: morphology + damage mask'), { fs: 14 });
    bx(3.3, 0, 1.55, 1.15, L('值：过去 5 步的状态与动作', 'Value: past 5 steps of state, action'), { fs: 14 });
    arrow(0.78, 1.15, 1.8, 1.7); arrow(2.42, 1.15, 2.42, 1.7); arrow(4.07, 1.15, 3.05, 1.7);
    bx(0.3, 1.7, 4.25, 0.7, L('交叉注意力编码器（3 层）', 'Cross-attention encoder (3 layers)'), { tint: true });
    arrow(2.42, 2.4, 2.42, 2.75);
    bx(0.9, 2.75, 3.05, 0.55, L('MLP 解码 → 关节动作', 'MLP decoder → joint actions'), { bold: true, fs: 14 });
    bx(0, 3.5, 4.85, 0.6, L('部署时：规则模块推断失效位置，写入损伤掩码', 'At deployment: a rule module infers failed joints for the mask'), { dash: true, gray: true, fs: 14 });
  },
  composer() {
    for (let i = 0; i < 3; i++) {
      const x = i * 1.7;
      bx(x, 0, 1.45, 0.8, L('体段 ' + (i + 1) + '\n局部观测', 'Segment ' + (i + 1) + '\nlocal obs.'), { fs: 14 });
      arrow(x + 0.72, 0.8, x + 0.72, 1.2);
      arrow(x + 0.72, 1.75, x + 0.72, 2.15);
      bx(x, 2.15, 1.45, 0.8, L('共用策略 θ', 'Shared policy θ'), { tint: true });
      arrow(x + 0.72, 2.95, x + 0.72, 3.4);
      bx(x, 3.4, 1.45, 0.6, L('体段 ' + (i + 1) + ' 动作', 'Segment ' + (i + 1) + ' act.'), { fs: 14 });
    }
    bx(0, 1.2, 4.85, 0.55, L('自注意力：体段之间交换信息', 'Self-attention: segments exchange information'), { fs: 14 });
  },
};

// ---------- 讲稿 ----------
const SC = {
  zh: {
    title: '各位老师同学好。今天只讲两件事。第一件，我们的“四腿共用”策略是怎么做的。第二件，我们读到的最相关的八篇论文，以及它们和我们的关系。内容比上次精简，每页只讲一个意思。',
    problem: '先说问题。我们用的是轮足机器人，一共十六个电机，每条腿有髋、大腿、小腿和轮。机器人在行驶中，任意一到四个电机会突然没有力矩，一共有两千五百一十六种组合。我们希望一个策略在这种情况下还能站住，并且继续按指令走。仿真里是第五秒出故障，我们假设策略知道是哪几个电机坏了，这一点先说明。每条腿的四个电机，我们后面都按髋、大腿、小腿、轮的顺序说。',
    flow: '这一页讲策略读什么、输出什么。它每一步读五十三维观测，加三十维条件信息，其中十六个是电机故障标志。我们只有一个腿网络，每一步对四条腿各调用一次，四次用的是同一套参数。每次只输出本腿四个电机的指令，四次拼起来就是十六个电机指令。也就是说，腿网络的输入是八十四维：五十三加三十，再加一位前后标志，下一页会讲这一位。',
    views: '为了让同一个网络服务四条腿，每条腿先把输入换成以自己为中心的视角。右边的腿做左右镜像，后面的腿做前后对调。结果是每条腿读到的顺序都一样：先是自己，再是对侧腿、同侧另一条腿、对角腿。前后并不真的对称，所以再加一个前后标志，前腿是零，后腿是一。输出时，右侧腿的髋关节再取反一次。右边的图举了两个例子：左前腿看到的顺序是左前、右前、左后、右后，右后腿看到的是右后、左后、右前、左前，本腿永远排第一。',
    compare: '我们拿它和两个对照网络比。第一个是普通网络，一次输出十六个动作。第二个是普通网络加左右镜像平均，保证左右对称。我们的网络每次只输出四个动作，调用四次。要说明的是，三个网络不只是结构不同：输入路径、参数量和噪声参数也不一样，所以差别不能只归因于结构。公平对照我们正在补做。参数量上，我们的动作网络是二十万八千多，普通网络是十九万八千多，多了大约百分之五。',
    result: '结果一句话。仿真里，开发集，练一万轮，两个种子平均。坏两个电机，成功率四腿共用零点八一八，普通加对称零点七三五，普通零点六一九。坏三个电机分别是零点五三一、零点四一九、零点二九九。局限有这几条：只有仿真；三个网络的输入路径和参数量也不同；看起来差别主要在能继续按指令走，而不是更不容易摔；练得更久以后，差距在一次训练里缩小，所以只能说相同轮数下学得更快。我们不说它最终更好。',
    relimb: '先说一下读法：每一页都按同样的顺序，先看发表在哪里，再看问题、动机、任务、方法、效果和局限，右边是我们根据原文重画的示意图，不是原文的图，详细内容在备注里。第一篇是 ReLimb，预印本，二〇二六年十二月的第一版，作者自己写明是初步版本。它研究轮足机器人丢了轮子、小腿或者整条腿以后，怎么用一个策略继续走。方法是一个整机网络，把输出和镜像输入的输出取平均，这样策略天然左右对称，只练左边，右边也能用。效果是四百四十八个条件、五个种子平均百分之九十五点八，还做了实机。局限是它还是初步版本，故障单位是肢体截断，没有逐腿共享。和我们相近的是平台、行驶中、多电机，它的镜像平均也是我们的对照之一。',
    masa: '第二篇是 MASA，发表在二〇二四年的 ICRA。它说普通网络没有利用机器人的对称结构，所以把机器人拆成对称的部件，每个部件一个智能体，共用一套策略。关键一步是把整机观测先变换到该部件自己的坐标系。它在五个任务上同预算优于单智能体基线，只共享不变换会失败。局限是没有故障，需要领域知识。核心设计看起来和我们基本相同，不同的是它用多智能体 PPO，我们是单个 PPO。',
    rolt: '第三篇是 ROLT，二〇二五年 IROS。它关心分布外泛化，动机是一条腿学会的容错经验，可能迁移到其他腿。做法是每条腿一个 token，再加一个动作 token，用两层 Transformer 一起处理。A1 只练右前腿小腿锁死，测其他腿；六足练三个关节，测九个没练过的，九例都不摔。局限是每次只坏一个关节，种子数原文没写。我们相近的是这个迁移动机，不同的是规模、轮足和观测重排。',
    hiorder: '第四篇是 Higher-Order，预印本，页面注明被 IROS 二〇二六年的一个研讨会接收，所以是研讨会稿，不是主会论文。它问的是，不加专门的故障机制，鲁棒性能不能只来自表示方式。Go1 每回合固定一对执行器，六十六对里练四十四、留出二十二，在单元复形上做 Hodge 消息传递。退化训练、退化测试时回报二十二点四，整机 MLP 是十九点九八，逐关节共享是十八点一五。局限是恰好两个执行器，健康条件下不如整机 MLP。它的逐关节共享只是基线，结果略差，这一点值得我们注意。',
    masq: '第五篇是 MASQ，预印本，二〇二四年。要更正一个旧说法：它曾在 ICML 二〇二五的 New In ML 活动上展示海报，但不是 ICML 主会论文。它讲 Go2 每条腿一个智能体，四条腿共用一个 actor，用 MAPPO，动机是共享经验、提高训练效率。每腿观测里用腿编号区分，不做坐标变换。它只画了对 PPO 的训练曲线，没有具体数字，也没有故障。和我们相近的是四腿共用一个 actor，不同的是没有故障和观测重排。',
    mash: '第六篇是 MASH，预印本，二〇二五年八月，我们没有查到正式发表。它把 MASQ 的思路用到人形上：两条腿共用一个 actor，两条手臂共用另一个，用 MAPPO。动机是加快训练收敛。对单智能体 PPO，达到收敛的迭代数是一千三百零六对一千六百六十一，但迭代数和回合数口径不一致，种子数也没写。和我们相近的是同类肢体共用，动机是加速训练；不同的是人形、没有故障、也没有观测变换。',
    jat: '第七篇是 JAT，二〇二六年六月的 IJCNN。它研究六足机器人的关节损伤，每个关节一个 token，用交叉注意力，把损伤掩码放进注意力的键里。损伤是锁死或者零力矩，同时一到三个，但限定在同一条腿，一共六十种配置，还做了实机。成功率 JAT 是百分之八十点三，因果 Transformer 六十五点六，普通 MLP 只有二点七。局限是损伤限在一条腿，原文没有留出组合，部署时失效位置要靠规则模块推断，准确率七十五点六。',
    composer: '第八篇是 COMPOSER，二〇二四年 ICRA，是蛇形机器人。每个关节一个智能体，共用一个策略，局部观测加自注意力通信。训练时没有故障，测试时把一到两个体段的动作置零。成功率随故障个数增加，COMPOSER 比 PPO 和 MAPPO 下降得慢。局限是最多两个故障，并且在一个观测故障的情形下，MAPPO 反而更好。它是蛇形，没有观测变换，和我们相近的是共用策略，并且比较故障个数增加时的变化。',
    summary: '把八篇放在一起看。据我们读到的范围，共用策略这一类，MASA、MASQ、MASH 做了，但没有故障。故障这一类，ReLimb 和 JAT 做了多电机，但一个是整机网络，一个是单腿内的六足。ROLT 讲腿级迁移，Higher-Order 留出故障配对，COMPOSER 比较故障个数。看起来，故障设定接近的篇目没有逐腿共享，共用策略的篇目又大多没有故障。我们看起来是把几件事放在一起，但这只限于我们读到的范围，可能有遗漏。',
    position: '再说得清楚一点。已经有人做了的：按部件共用策略并变换观测，四腿共用 actor，左右镜像，轮足行驶中多电机的设置，留出故障配对，腿经验迁移的动机。我们可能还能补的是，在多电机失驱下，对普通网络和加左右对称的网络做受控对比。我们不说首次，也不说更好。还要说明，IEEE Xplore、知网、万方这几个库还没有查，所以结论只限我们读到的范围。',
    next: '最后是我们正在做的几件事。第一，公平对照：让对照网络也直接读三十维条件信息，噪声参数也按关节类型，这已经在训练队列里。第二，消融：去掉后腿的观测重排，去掉前后标志位。第三，每种网络补到四个种子。第四，故障标志有延迟、漏报、位置出错时的表现。第五，补查还没查的文献库，实机验证视条件再定。之前我们做过一次试探，把三腿组合留出，没有读出见过和没见过的组合之间的差别，所以不把它当作主要方向。谢谢大家，请老师同学指正。',
  },
  en: {
    title: 'Good afternoon. Today I will cover two things. First, how our leg-shared policy works. Second, the eight most relevant papers we have read, and how they relate to our work. This version is shorter than last time, with one idea per slide.',
    problem: 'First, the problem. We use a wheel-legged robot with 16 motors: each leg has a hip, thigh, calf and wheel. While the robot is moving, any one to four motors can suddenly lose torque, which gives 2,516 combinations. We want one policy that still keeps the robot standing and keeps following the command. In simulation the failure happens at second 5, and we assume the policy knows which motors failed. I want to state that assumption up front. For the four motors of each leg, I will always use the order hip, thigh, calf, wheel.',
    flow: 'This slide shows what the policy reads and what it outputs. Each step it reads a 53-dimensional observation plus 30 dimensions of condition information, 16 of which are the motor-failure flags. We have a single leg network, called once per leg at every step, four times in total, always with the same parameters. Each call outputs the commands for the four motors of that leg, and the four calls together give the 16 motor commands. So the leg network takes an 84-dimensional input: 53 plus 30, plus one front/rear bit, which the next slide explains.',
    views: 'So that one network can serve all four legs, each leg first reorders its input to be centered on itself. The right legs are mirrored left to right, and the rear legs are swapped front to back. As a result every leg reads the same order: itself, the opposite-side leg, the other leg on the same side, then the diagonal leg. Front and rear are not truly symmetric, so we add a front/rear flag: zero for front legs, one for rear legs. On the output side, the hip outputs of the right legs are negated back. The two rows on the right are examples: the front-left leg sees front-left, front-right, rear-left, rear-right, and the rear-right leg sees rear-right, rear-left, front-right, front-left, with its own leg always first.',
    compare: 'We compare it with two baselines. The first is a plain network that outputs all 16 actions at once. The second is the plain network with mirror averaging, which is left-right symmetric by construction. Ours outputs four actions per call and is called four times. To be clear, the three networks differ in more than structure: the input path, parameter count and noise parameters also differ, so the gap cannot be attributed to structure alone. We are running a fairer comparison now. In parameters, our policy network has about 208 thousand and the plain network about 198 thousand, roughly five percent more.',
    result: 'One sentence on results. In simulation, on the development set, after 10,000 iterations, averaged over two seeds: with two failed motors, success is 0.818 for the leg-shared policy, 0.735 for the plain network with symmetry, and 0.619 for the plain network. With three failed motors it is 0.531, 0.419 and 0.299. The limits: simulation only; the three networks also differ in input path and parameter count; the gain seems to show mainly in continuing to follow the command rather than in falling less often; and with longer training the gap shrinks in one run, so we can only say it learns faster at equal iterations. We do not say it is better in the end.',
    relimb: 'A word on how to read these pages: each one follows the same order, venue first, then problem, motivation, setup, method, result and limits. The sketch on the right is our own redrawing based on the paper, not the paper\'s figure, and the details are in the notes. The first paper is ReLimb, a preprint, version 1 from December 2026, which the authors call preliminary. It asks how one policy can keep a wheel-legged robot moving after losing a wheel, a calf or a whole leg. The method is a whole-body network whose output is averaged with the output on the mirrored input, so it is left-right symmetric by construction: train on the left, and the right works too. It reports 448 conditions, 5 seeds, 95.8 percent, plus real-robot trials. The limits are that it is preliminary, the failure unit is limb loss, and there is no per-leg sharing. It is close to us in platform, failure while moving and multiple motors, and its mirror averaging is one of our baselines.',
    masa: 'The second paper is MASA, from ICRA 2024. It says ordinary networks do not use a robot\'s symmetry, so it splits the robot into symmetric parts, one agent per part, all sharing one policy. The key step is transforming the whole observation into each part\'s own frame. It beats the single-agent baseline on five tasks at equal budget, and sharing without the transform fails. The limits are that there are no failures and it needs domain knowledge. Its core design looks basically the same as ours; the difference is that it uses multi-agent PPO and we use a single PPO.',
    rolt: 'The third paper is ROLT, from IROS 2025. It targets out-of-distribution generalization, with the motivation that fault-tolerant experience learned on one leg may transfer to other legs. It uses one token per leg plus an action token, processed together by a two-layer Transformer. The A1 is trained with only one calf locked and tested on other legs; the hexapod is trained on three joints and tested on nine unseen ones, and all nine survive. The limits are one joint at a time, and the seed count is not stated. We share the transfer motivation, and differ in scale, wheels and observation reordering.',
    hiorder: 'The fourth paper is Higher-Order, a preprint whose page says it was accepted to an IROS 2026 workshop, so it is a workshop paper, not a main-conference paper. It asks whether robustness can come from the representation alone, without dedicated fault mechanisms. On Go1, one actuator pair is fixed per episode, 44 of 66 pairs are trained and 22 held out, with Hodge message passing on a cell complex. Degraded-to-degraded return is 22.40, against 19.98 for the whole-body MLP and 18.15 for the per-joint shared one. The limits are exactly two actuators, and it is worse than the whole-body MLP under healthy conditions. Its per-joint sharing is only a baseline and scores slightly lower, which is worth noting for us.',
    masq: 'The fifth paper is MASQ, a preprint from 2024. One correction to an older note: it was shown as a poster at the ICML 2025 New In ML event, but it is not an ICML main-conference paper. It uses one agent per Go2 leg, one actor shared by the four legs, trained with MAPPO, and the motivation is sharing experience for training efficiency. Legs are told apart by a leg ID in the observation, with no coordinate transform. It shows only training curves against PPO, with no numbers and no failures. It is close to us in sharing one actor over four legs, and differs in having no failures and no observation reordering.',
    mash: 'The sixth paper is MASH, a preprint from August 2025; we did not find a published version. It applies the MASQ idea to a humanoid: two legs share one actor, two arms share another, trained with MAPPO. The motivation is faster convergence. Against single-agent PPO the iterations to converge are 1,306 versus 1,661, but iterations and episodes are not on the same basis and the seed count is not stated. It is close to us in sharing among same-type limbs for faster training, and differs in being a humanoid with no failures and no observation transform.',
    jat: 'The seventh paper is JAT, from IJCNN in June 2026. It studies joint damage on a hexapod, with one token per joint and cross-attention, and puts the damage mask into the attention keys. Damage is locked or zero torque, one to three joints at once, but confined to one leg, 60 configurations in total, with a real-robot demo. Success is 80.3 percent for JAT, 65.6 for the causal Transformer and only 2.7 for a plain MLP. The limits are that damage stays on one leg, held-out combinations are not stated, and at deployment a rule module infers the failed joints with 75.6 percent accuracy.',
    composer: 'The eighth paper is COMPOSER, from ICRA 2024, on snake robots. Each joint is an agent, all share one policy, with local observations and self-attention communication. There are no faults in training, and at test time one or two segments get zero action. Success drops as faults increase, but COMPOSER drops more slowly than PPO and MAPPO. The limits are at most two faults, and with one observation fault MAPPO is actually better. It is a snake with no observation transform; it is close to us in a shared policy compared as the number of faults grows.',
    summary: 'Putting the eight together. As far as we read, MASA, MASQ and MASH cover sharing a policy among parts, but without failures. ReLimb and JAT cover multiple failed motors, but one is a whole-body network and the other a hexapod with damage on one leg. ROLT covers leg-level transfer, Higher-Order holds out failure pairs, and COMPOSER compares fault counts. It seems that papers with a similar failure setting have no per-leg sharing, while papers that share a policy mostly have no failures. It seems we combine several of these, but only within what we read, and we may have missed papers.',
    position: 'Let me be clearer. Already done by others: sharing a policy over parts with observation transforms, a shared actor over four legs, left-right mirroring, the wheel-legged multi-motor failure setting while moving, held-out failure pairs, and the motivation of transferring leg experience. What we may still add is a controlled comparison under multi-motor failure against a plain network and a symmetric one. We do not claim to be first or better. IEEE Xplore, CNKI and Wanfang are not yet searched, so everything holds only within what we read.',
    next: 'Finally, what we are working on now. One, a fairer comparison: the baselines also read the 30-dimensional condition info directly, and noise parameters are set per joint type; this is already in the training queue. Two, ablations that remove the rear-leg observation reordering and the front/rear flag. Three, bring each network to four seeds. Four, behavior when failure flags are delayed, missed or wrong. Five, search the databases not yet searched; real-robot validation depends on conditions. We did one earlier probe holding out three-leg combinations, and it did not show a difference between seen and unseen combinations, so we do not treat it as the main direction. Thank you, and we welcome your corrections.',
  },
};

// ---------- 页面 ----------
function newSlide(key, noNotes) {
  const s = pres.addSlide();
  s.background = { color: 'FFFFFF' };
  pageNo(s);
  scripts.push([key, SC[lang][key]]);
  if (!noNotes) s.addNotes(SC[lang][key]);
  pres_slide = s;
  return s;
}

// 1 标题
{
  const s = newSlide('title');
  s.addText(L('四腿共用策略，以及最相关的 8 篇论文', 'The leg-shared policy and the 8 most relevant papers'), { x: 0.9, y: 2.4, w: 11.5, h: 1.3, fontFace: FONT, fontSize: 38, bold: true, color: COL.main, margin: 0, valign: 'top', isTextBox: true });
  s.addText(L('组会汇报（精简版）', 'Group meeting (compact version)'), { x: 0.9, y: 3.9, w: 11.5, h: 0.5, fontFace: FONT, fontSize: 20, color: COL.text, margin: 0, isTextBox: true });
  s.addText('2026-12-22', { x: 0.9, y: 4.5, w: 11.5, h: 0.4, fontFace: FONT, fontSize: 18, color: COL.gray, margin: 0, isTextBox: true });
}

// 2 问题
{
  const s = newSlide('problem');
  title(s, L('问题：行驶中任意 1–4 个电机失去力矩', 'Problem: 1–4 motors lose torque while the robot is moving'));
  items(s, [
    [L('机器人：', 'Robot: '), L('轮足，16 个电机（每条腿：髋、大腿、小腿、轮）', 'wheel-legged, 16 motors (4 legs, each with hip, thigh, calf, wheel)')],
    [L('故障：', 'Failure: '), L('行驶中任意 1–4 个电机突然没力矩，共 2516 种', 'any 1–4 motors suddenly lose torque while moving: 2,516 combinations')],
    [L('目标：', 'Goal: '), L('一个策略，还能站住，并继续按指令行驶', 'one policy that keeps standing and keeps following the command')],
    [L('仿真：', 'Simulation: '), L('第 5 秒出故障；电机无力矩，但关节仍可被带动（不是锁死）', 'failure at second 5; the motor gives no torque but the joint can still move (not locked)')],
    [L('假设：', 'Assumption: '), L('策略知道是哪几个电机坏了（16 个故障标志）', 'the policy is told which motors failed (16 failure flags)')],
  ], 0.6, 1.6, 7.1, 4.8, 20);
  OX = 8.35; OY = 2.05;
  const types = L(['髋', '大腿', '小腿', '轮'], ['Hip', 'Thigh', 'Calf', 'Wheel']);
  const legs = L(['左前', '右前', '左后', '右后'], ['FL', 'FR', 'RL', 'RR']);
  const dead = [[0, 0], [2, 2], [3, 1]]; // (类型, 腿): 与示例 {0,10,13} 对应
  legs.forEach((g, j) => lbl(1.1 + j * 0.8, 0, 0.7, 0.4, g, { fs: 14 }));
  types.forEach((t, i) => {
    lbl(0, 0.5 + i * 0.8, 1.05, 0.65, t, { fs: 14, align: 'right' });
    legs.forEach((g, j) => {
      const isDead = dead.some(([a, b]) => a === i && b === j);
      pres_slide.addShape(pres.shapes.RECTANGLE, { x: OX + 1.15 + j * 0.8, y: OY + 0.5 + i * 0.8, w: 0.6, h: 0.6, fill: { color: isDead ? COL.main : 'FFFFFF' }, line: { color: isDead ? COL.main : COL.line, width: 1 } });
    });
  });
  lbl(-0.2, 3.65, 4.6, 0.5, L('深色 = 没有力矩（示例：3 个电机）', 'Dark = no torque (example: 3 motors)'), { fs: 14 });
  caption(s, 8.1, 6.3, L('示意：16 个电机', 'Sketch: the 16 motors'));
}

// 3 策略读什么、输出什么
{
  const s = newSlide('flow');
  title(s, L('策略读什么、输出什么：一个腿网络，每步调用 4 次', 'What it reads and outputs: one leg network, called 4 times per step'));
  const boxes = [
    L('53 维观测\n+ 30 维条件信息\n（含 16 个故障标志）', '53-D observation\n+ 30-D condition info\n(incl. 16 failure flags)'),
    L('重排成 4 个视角\n（每条腿一个）', 'Reordered into 4 views\n(one per leg)'),
    L('腿网络，调用 4 次\n同一套参数\n84 维输入 → 4 维输出', 'Leg network, called 4×\nsame parameters\n84-D in → 4-D out'),
    L('16 个电机指令\n（4 条腿 × 4 个）', '16 motor commands\n(4 legs × 4 each)'),
  ];
  const w = 2.65, gap = 0.5, y = 1.55, h = 1.9;
  boxes.forEach((t, i) => {
    const x = 0.6 + i * (w + gap);
    s.addText(t, { shape: pres.shapes.RECTANGLE, x, y, w, h, fill: { color: i === 2 ? COL.tint : 'FFFFFF' }, line: { color: i === 2 ? COL.main : COL.line, width: 1 }, fontFace: FONT, fontSize: 17, color: COL.text, align: 'center', valign: 'middle', margin: 4 });
    if (i < 3) s.addShape(pres.shapes.LINE, { x: x + w + 0.05, y: y + h / 2, w: gap - 0.1, h: 0, line: { color: COL.gray, width: 1.25, endArrowType: 'triangle' } });
  });
  items(s, [
    [L('读：', 'Reads: '), L('53 维观测 + 30 维条件信息，其中 16 个是电机故障标志', '53-D observation + 30-D condition info, of which 16 are motor-failure flags')],
    [L('调用：', 'Calls: '), L('每步对四条腿各调用一次，四次共用同一套参数', 'once per leg at every step, four calls with the same parameters')],
    [L('输出：', 'Outputs: '), L('每次只给本腿 4 个电机（髋、大腿、小腿、轮）的指令', 'each call gives the commands for the 4 motors of its own leg (hip, thigh, calf, wheel)')],
  ], 0.6, 4.0, 12.1, 2.4, 20);
  caption(s, 4.2, 3.5, L('示意：我们的策略', 'Sketch of our policy'));
}

// 4 每条腿的视角
{
  const s = newSlide('views');
  title(s, L('每条腿先把输入换成“以自己为中心”的视角', 'Each leg first reorders its input to be centered on itself'));
  items(s, [
    [L('右侧腿：', 'Right legs: '), L('左右镜像（髋关节的量取反）', 'left-right mirror (hip quantities negated)')],
    [L('后腿：', 'Rear legs: '), L('前后对调', 'front-rear swap')],
    [L('结果：', 'Result: '), L('顺序固定：本腿、对侧腿、同侧另一腿、对角腿', 'every leg reads the same order: itself, opposite-side leg, other leg on the same side, diagonal leg')],
    [L('前后标志：', 'Front/rear flag: '), L('前后不真对称，多加 1 位（前 0，后 1）', 'front and rear are not truly symmetric, so one extra bit (front 0, rear 1)')],
    [L('输出：', 'Output: '), L('右侧腿的髋关节输出再取反', 'hip outputs of the right legs are negated back')],
  ], 0.6, 1.6, 7.0, 4.8, 20);
  OX = 7.9; OY = 2.2;
  const rowv = (y, name, seq) => {
    lbl(0, y, 4.85, 0.4, name, { fs: 14 });
    seq.forEach((t, i) => bx(i * 1.25, y + 0.5, 1.1, 0.6, t, { tint: i === 0, bold: i === 0 }));
    for (let i = 0; i < 3; i++) arrow(i * 1.25 + 1.1, y + 0.8, (i + 1) * 1.25, y + 0.8);
  };
  rowv(0, L('左前腿看到的顺序', 'Order seen by the front-left leg'), L(['左前', '右前', '左后', '右后'], ['FL', 'FR', 'RL', 'RR']));
  rowv(1.9, L('右后腿看到的顺序', 'Order seen by the rear-right leg'), L(['右后', '左后', '右前', '左前'], ['RR', 'RL', 'FR', 'FL']));
  lbl(0, 3.5, 4.85, 0.4, L('深色 = 本腿，永远排第一', 'Shaded = own leg, always first'), { fs: 14 });
  caption(s, 7.9, 6.05, L('示意：同一个腿网络，输入顺序不同', 'Sketch: same leg network, different input order'));
}

// 5 与两个对照网络的区别
{
  const s = newSlide('compare');
  title(s, L('和两个对照网络的区别', 'How it differs from the two baseline networks'));
  const H = (t) => ({ text: t, options: { bold: true, color: COL.main, fontFace: FONT, fontSize: 16 } });
  const C = (t, o = {}) => ({ text: t, options: Object.assign({ fontFace: FONT, fontSize: 16, color: COL.text }, o) });
  const rows = [
    [H(''), H(L('① 普通网络', '1. Plain network')), H(L('② 普通 + 左右镜像平均', '2. Plain + mirror averaging')), H(L('③ 四腿共用（我们）', '3. Leg-shared (ours)'))],
    [C(L('读什么', 'Reads'), { bold: true }), C(L('53 维观测 + 8 维编码', '53 obs. + 8-D encoded context')), C(L('同①', 'same as 1')), C(L('53 维观测 + 30 维条件信息 + 1 位前后标志', '53 obs. + 30-D context + 1 front/rear bit'))],
    [C(L('每步调用', 'Calls per step'), { bold: true }), C(L('1 次', '1')), C(L('2 次', '2')), C(L('4 次（每条腿一次）', '4 (one per leg)'))],
    [C(L('每次输出', 'Output per call'), { bold: true }), C(L('16 个动作', '16 actions')), C(L('16 个动作', '16 actions')), C(L('本腿 4 个动作', '4 actions (own leg)'))],
    [C(L('动作网络参数', 'Policy parameters'), { bold: true }), C('198,032'), C('198,032'), C('208,260')],
    [C(L('探索噪声参数', 'Noise parameters'), { bold: true }), C(L('16 个', '16')), C(L('8 个（镜像对共用）', '8 (shared within mirror pairs)')), C(L('4 个', '4'))],
    [C(L('左右对称', 'Left-right symmetry'), { bold: true }), C(L('没有保证', 'not guaranteed')), C(L('构造保证', 'by construction')), C(L('构造保证', 'by construction'))],
  ];
  const bd = [{ type: 'none' }, { type: 'none' }, { pt: 0.75, color: 'BFBFBF' }, { type: 'none' }];
  const tr = rows.map(r => r.map(c => ({ text: c.text, options: Object.assign({}, c.options, { border: bd, valign: 'middle', margin: [3, 6, 3, 6] }) })));
  s.addTable(tr, { x: 0.6, y: 1.5, w: 12.1, colW: [2.3, 3.0, 3.1, 3.7], rowH: 0.52 });
  bottomLine(s, L('三个网络的输入路径、参数量、噪声参数也不一样，所以差别不能只归因于结构；公平对照正在补做。', 'The three networks also differ in input path, parameter count and noise parameters, so the gap cannot be attributed to structure alone; a fairer comparison is being run.'));
}

// 6 结果与局限
{
  const s = newSlide('result');
  title(s, L('目前结果（只有仿真）与局限', 'Results so far (simulation only) and limits'));
  s.addText(L('开发集，10000 轮，两个种子的平均成功率。成功 = 故障后保持直立，且沿指令方向的平均速度不低于指令的一半。', 'Development set, 10,000 iterations, mean over two seeds. Success = stays upright after the failure and moves along the command at no less than half the commanded speed.'), { x: 0.6, y: 1.4, w: 12.1, h: 0.8, fontFace: FONT, fontSize: 16, color: COL.text, margin: 0, valign: 'top', isTextBox: true });
  const H = (t) => ({ text: t, options: { bold: true, color: COL.main, fontFace: FONT, fontSize: 16, align: 'center' } });
  const C = (t, o = {}) => ({ text: t, options: Object.assign({ fontFace: FONT, fontSize: 16, color: COL.text, align: 'center' }, o) });
  const bd = [{ type: 'none' }, { type: 'none' }, { pt: 0.75, color: 'BFBFBF' }, { type: 'none' }];
  const rows = [
    [H(''), H(L('四腿共用', 'Leg-shared')), H(L('普通 + 对称', 'Plain + symmetry')), H(L('普通', 'Plain'))],
    [C(L('坏 2 个电机', '2 failed motors'), { align: 'left', bold: true }), C('0.818', { bold: true }), C('0.735'), C('0.619')],
    [C(L('坏 3 个电机', '3 failed motors'), { align: 'left', bold: true }), C('0.531', { bold: true }), C('0.419'), C('0.299')],
  ];
  const tr = rows.map(r => r.map(c => ({ text: c.text, options: Object.assign({}, c.options, { border: bd, valign: 'middle', margin: [3, 6, 3, 6] }) })));
  s.addTable(tr, { x: 0.6, y: 2.3, w: 7.6, colW: [2.5, 1.7, 1.9, 1.5], rowH: 0.5 });
  items(s, [
    [L('局限：', 'Limits: '), ''],
  ], 0.6, 4.05, 3, 0.4, 18);
  s.addText([
    { text: L('只有仿真，没有实机', 'Simulation only, no real robot'), options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: L('输入路径、参数量、噪声参数也不同，公平对照正在补做', 'Input path, parameter count and noise parameters also differ; a fairer comparison is being run'), options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: L('看起来差别主要体现在“能继续按指令行驶”，而不是“更不容易摔”', 'The gain seems to show mainly in continuing to follow the command, not in falling less'), options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: L('练得更久后，差距在一次训练里缩小（+0.002 / +0.034），所以只说相同轮数下学得更快', 'With longer training the gap shrinks in one run (+0.002 / +0.034), so we only say it learns faster at equal iterations'), options: { bullet: true } },
  ], { x: 0.6, y: 4.5, w: 12.1, h: 2.4, fontFace: FONT, fontSize: 16, color: COL.text, margin: 0, valign: 'top', isTextBox: true });
}

// 7–14 论文
papers.forEach((p) => {
  const s = newSlide(p.key, true);
  const t = p[lang];
  title(s, t.title);
  subline(s, t.sub);
  items(s, t.items, 0.6, 1.75, 6.95, 4.4, 16);
  OX = 7.9; OY = 1.7;
  DIAG[p.key]();
  caption(s, 7.9, 5.85, t.cap);
  bottomLine(s, t.rel);
  s.addNotes(t.notes + '\n\n' + L('【讲稿】', '[Script] ') + SC[lang][p.key]);
});

// 15 总结 1
{
  const s = newSlide('summary');
  title(s, L('8 篇与我们的关系（据我们读到的范围）', 'How the 8 papers relate to ours (within what we read)'));
  const H = (t) => ({ text: t, options: { bold: true, color: COL.main, fontFace: FONT, fontSize: 16 } });
  const C = (t, o = {}) => ({ text: t, options: Object.assign({ fontFace: FONT, fontSize: 16, color: COL.text }, o) });
  const data = L([
    ['ReLimb', '轮足、行驶中、多电机；镜像平均', '故障单位是肢体；整机网络'],
    ['MASA', '共用策略，观测变到部件视角', '无故障；多智能体 PPO'],
    ['ROLT', '一条腿的经验迁移到其他腿', '每次 1 个关节；无重排'],
    ['Higher-Order', '留出多执行器故障配对', '恰好 2 个；图消息传递'],
    ['MASQ', '四条腿共用一个 actor', '无故障；用腿编号'],
    ['MASH', '同类肢体共用；加速训练', '人形；无故障'],
    ['JAT', '零力矩、同时多个、实机', '六足；限同一条腿'],
    ['COMPOSER', '共用策略，比较故障个数', '蛇形；故障只在测试时'],
  ], [
    ['ReLimb', 'wheel-legged, while moving, multi-motor; mirror averaging', 'failure unit is a limb; whole-body net'],
    ['MASA', 'shared policy, observation in part frame', 'no failures; multi-agent PPO'],
    ['ROLT', 'one leg\'s experience transfers to others', 'one joint at a time; no reordering'],
    ['Higher-Order', 'held-out multi-actuator failure pairs', 'exactly 2; graph message passing'],
    ['MASQ', 'one actor shared by four legs', 'no failures; leg ID'],
    ['MASH', 'same-type limbs share; faster training', 'humanoid; no failures'],
    ['JAT', 'zero torque, several at once, real robot', 'hexapod; one leg only'],
    ['COMPOSER', 'shared policy, compared by fault count', 'snake; faults only at test'],
  ]);
  const bd = [{ type: 'none' }, { type: 'none' }, { pt: 0.75, color: 'BFBFBF' }, { type: 'none' }];
  const rows = [[H(L('论文', 'Paper')), H(L('看起来与我们相近', 'Seems close to ours')), H(L('看起来不同', 'Seems different'))]]
    .concat(data.map(r => [C(r[0], { bold: true }), C(r[1]), C(r[2])]));
  const tr = rows.map(r => r.map(c => ({ text: c.text, options: Object.assign({}, c.options, { border: bd, valign: 'middle', margin: [2, 6, 2, 6] }) })));
  s.addTable(tr, { x: 0.6, y: 1.35, w: 12.1, colW: [2.0, 5.3, 4.8], rowH: 0.5 });
}

// 16 总结 2
{
  const s = newSlide('position');
  title(s, L('哪些别人已经做了，我们可能还能补什么', 'What others have already done, and what we might add'));
  s.addText(L('别人已经做了', 'Already done by others'), { x: 0.6, y: 1.45, w: 6.2, h: 0.4, fontFace: FONT, fontSize: 18, bold: true, color: COL.main, margin: 0, isTextBox: true });
  s.addText([
    L('按部件共用策略并变换观测（MASA）', 'Shared policy over parts with observation transform (MASA)'),
    L('四条腿共用一个 actor（MASQ）', 'One actor shared by four legs (MASQ)'),
    L('左右镜像（ReLimb）', 'Left-right mirroring (ReLimb)'),
    L('轮足行驶中多电机故障的设置（ReLimb）', 'Wheel-legged multi-motor failure while moving (ReLimb)'),
    L('留出故障配对（Higher-Order）', 'Held-out failure pairs (Higher-Order)'),
    L('腿经验迁移的动机（ROLT）', 'Leg-to-leg transfer as motivation (ROLT)'),
  ].map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1, paraSpaceAfter: 6 } })), { x: 0.6, y: 1.95, w: 6.0, h: 3.6, fontFace: FONT, fontSize: 16, color: COL.text, margin: 0, valign: 'top', isTextBox: true });
  s.addText(L('我们可能还能补的', 'What we might add'), { x: 7.1, y: 1.45, w: 5.6, h: 0.4, fontFace: FONT, fontSize: 18, bold: true, color: COL.main, margin: 0, isTextBox: true });
  s.addText([
    L('多电机失驱下，与普通网络、加左右对称的网络的受控对比', 'A controlled comparison under multi-motor failure against a plain and a symmetric network'),
    L('观测重排在这个设置下起多大作用（还没有消融）', 'How much observation reordering matters here (no ablation yet)'),
    L('按电机而不是按肢体定义故障（为什么重要，还需要论证）', 'Defining failures per motor rather than per limb (why it matters still has to be argued)'),
  ].map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1, paraSpaceAfter: 6 } })), { x: 7.1, y: 1.95, w: 5.6, h: 3.0, fontFace: FONT, fontSize: 16, color: COL.text, margin: 0, valign: 'top', isTextBox: true });
  bottomLine(s, L('以上只限于我们读到的范围，可能有遗漏；IEEE Xplore、知网、万方还没有查。我们不说“首次”，也不说“更好”。', 'All of this holds only within what we read, and we may have missed papers; IEEE Xplore, CNKI and Wanfang are not yet searched. We do not claim "first" or "better".'));
}

// 17 下一步
{
  const s = newSlide('next');
  title(s, L('正在做的', 'In progress'));
  s.addText([
    L('公平对照：让对照网络也直接读 30 维条件信息，噪声参数也按关节类型（已在训练队列中）', 'A fairer comparison: baselines also read the 30-D condition info directly, with noise parameters per joint type (already in the training queue)'),
    L('消融：去掉后腿的观测重排；去掉前后标志位', 'Ablations: remove the rear-leg observation reordering; remove the front/rear flag'),
    L('每种网络补到 4 个种子', 'Bring each network to 4 seeds'),
    L('故障标志有延迟、漏报、位置出错时的表现', 'Behavior when failure flags are delayed, missed or wrong'),
    L('补查还没查的文献库；实机验证视条件再定', 'Search the databases not yet searched; real-robot validation depends on conditions'),
  ].map((t, i, a) => ({ text: t, options: { bullet: { type: 'number' }, breakLine: i < a.length - 1, paraSpaceAfter: 10 } })), { x: 0.9, y: 1.6, w: 11.5, h: 4.2, fontFace: FONT, fontSize: 20, color: COL.text, margin: 0, valign: 'top', isTextBox: true });
}

// ---------- 输出 ----------
const pptxName = L('组会汇报_精简版_2026-12-22.pptx', 'GroupMeeting_Compact_2026-12-22.pptx');
const mdName = L('演讲稿_2026-12-22.md', 'Script_2026-12-22_EN.md');
const slideTitles = {
  zh: ['标题', '问题', '策略读什么、输出什么', '每条腿的视角', '与两个对照网络的区别', '目前结果与局限', 'ReLimb', 'MASA', 'ROLT', 'Higher-Order', 'MASQ', 'MASH', 'JAT', 'COMPOSER', '8 篇与我们的关系', '别人已做与我们可能补的', '正在做的'],
  en: ['Title', 'Problem', 'What it reads and outputs', 'Each leg\'s view', 'Differences from the two baselines', 'Results and limits', 'ReLimb', 'MASA', 'ROLT', 'Higher-Order', 'MASQ', 'MASH', 'JAT', 'COMPOSER', 'The 8 papers vs ours', 'Done by others / what we might add', 'In progress'],
}[lang];
let md = L('# 演讲稿（2026-12-22，精简版）\n\n每页 3–6 句，口语化。总长约 12–15 分钟。\n\n', '# Script (2026-12-22, compact version)\n\n3–6 sentences per slide, spoken style. Total about 12–15 minutes.\n\n');
let chars = 0;
scripts.forEach(([k, txt], i) => {
  md += `## ${L('第 ' + (i + 1) + ' 页：', 'Slide ' + (i + 1) + ': ')}${slideTitles[i]}\n\n${txt}\n\n`;
  chars += txt.length;
});
const words = scripts.reduce((a, [, t]) => a + t.split(/\s+/).length, 0);
md += L(`（全稿共 ${chars} 字，按每分钟 260 字估算约 ${(chars / 260).toFixed(1)} 分钟。）\n`, `(About ${words} words; at 140 words per minute roughly ${(words / 140).toFixed(1)} minutes.)\n`);
fs.writeFileSync(path.join(OUT, mdName), md, 'utf8');
pres.writeFile({ fileName: path.join(OUT, pptxName) }).then(async () => {
  const JSZip = require('jszip');
  const f = path.join(OUT, pptxName);
  const zip = await JSZip.loadAsync(fs.readFileSync(f));
  const out = new JSZip();
  for (const n of Object.keys(zip.files)) {
    if (zip.files[n].dir) continue; // 去掉 zip 里的空目录条目
    let data = await zip.file(n).async('nodebuffer');
    // 中文版：把文字语言标成 zh-CN，使 PowerPoint 使用中文标点禁则（避免标点出现在行首）
    if (lang === 'zh' && /^ppt\/(slides|notesSlides)\/.*\.xml$/.test(n)) {
      data = Buffer.from(data.toString('utf8').replace(/lang="en-US"/g, 'lang="zh-CN"'), 'utf8');
    }
    out.file(n, data, { createFolders: false });
  }
  fs.writeFileSync(f, await out.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));
}).then(() => console.log('written', pptxName, 'slides', scripts.length, L(chars + ' chars', words + ' words')));
