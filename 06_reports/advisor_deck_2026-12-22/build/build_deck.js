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
    ps: '先说问题和策略。机器人是轮足的，一共十六个电机。行驶中任意一到四个电机会突然没有力矩，我们希望一个策略还能站住并继续按指令走，并且假设策略知道是哪几个电机坏了。策略每步读五十三维观测加三十维条件信息，其中十六个是故障标志。我们只有一个腿网络，每步对四条腿各调用一次，四次共用同一套参数，每次输出本腿四个电机的指令，拼成十六个。',
    views: '为了让同一个网络服务四条腿，每条腿先把输入换成以自己为中心的视角。右边的腿做左右镜像，后面的腿做前后对调，所以每条腿读到的顺序都是：自己、对侧腿、同侧另一腿、对角腿。前后并不真的对称，所以再加一个前后标志，前腿零，后腿一。输出时，右侧腿的髋关节再取反一次。',
    result: '看结果。仿真里，开发集，练一万轮，两个种子平均。三个网络是：普通网络，一个整机网络；普通加对称，同一个网络算两遍取平均；四腿共用，一个腿网络调用四次。坏两个电机，成功率零点八一八、零点七三五、零点六一九；坏三个电机，零点五三一、零点四一九、零点二九九。局限是只有仿真，三个网络的输入路径、参数量、噪声参数也不同，看起来差别主要在能继续按指令走。我们正在做的有：公平对照，让对照网络也读三十维条件信息；去掉后腿重排和前后标志的消融；每种网络补到四个种子。',
    relimb: '先说读法：每页都是发表处、问题、动机、任务、方法、效果、局限，右边是我们重画的示意图，细节在备注里。第一篇是 ReLimb，预印本，二〇二六年十二月，作者称是初步版本。轮足机器人丢了轮子、小腿或整条腿以后，用一个整机网络，把输出和镜像输入的输出取平均，只练左边右边也能用。四百四十八个条件平均百分之九十五点八，有实机。它没有逐腿共享，故障单位是肢体截断，平台和我们最接近。',
    masa: '第二篇是 MASA，ICRA 二〇二四。它把对称机器人拆成部件，每个部件一个智能体，共用一套策略，观测先变换到各部件自己的坐标系。五个任务上优于单智能体基线，只共享不变换会失败。它没有故障，用多智能体 PPO。核心设计看起来和我们基本相同。',
    rolt: '第三篇是 ROLT，IROS 二〇二五。动机是一条腿学会的容错经验，可能迁移到其他腿。每条腿一个 token，两层 Transformer 一起处理。六足练三个关节，测九个没练过的，九例都不摔。它每次只坏一个关节，种子数原文没写，也没有观测重排。',
    hiorder: '第四篇是 Higher-Order，预印本，页面注明被 IROS 二〇二六的研讨会接收，所以是研讨会稿。它问的是不加故障机制，鲁棒性能否只来自表示方式。Go1，六十六对执行器练四十四、留出二十二，在单元复形上做消息传递。退化测试回报二十二点四，整机 MLP 十九点九八，逐关节共享十八点一五。它恰好两个执行器，逐关节共享在这里只是基线。',
    masq: '第五篇是 MASQ，预印本，二〇二四年。它不是 ICML 主会论文，只在附属活动展示过海报。Go2 每条腿一个智能体，四腿共用一个 actor，用 MAPPO，用腿编号区分。动机是共享经验、提高训练效率，只有对 PPO 的曲线，没有故障。',
    mash: '第六篇是 MASH，预印本，二〇二五年八月，没有查到正式发表。思路同 MASQ，用到人形：两腿共用一个 actor，两臂共用另一个，MAPPO。达到收敛的迭代数一千三百零六对一千六百六十一，但迭代数和回合数口径不一致。没有故障，也没有观测变换。',
    jat: '第七篇是 JAT，IJCNN 二〇二六年六月。六足机器人，每个关节一个 token，用交叉注意力，损伤掩码放进键里。锁死或零力矩，同时一到三个，限同一条腿，共六十种，有实机。成功率百分之八十点三，普通 MLP 只有二点七。原文没有留出组合，部署时失效位置靠规则模块推断，准确率七十五点六。',
    composer: '第八篇是 COMPOSER，ICRA 二〇二四，蛇形机器人。每个关节一个智能体，共用一个策略，局部观测加自注意力通信。训练无故障，测试时一到两个体段动作置零，故障增加时下降得比 PPO 和 MAPPO 慢。最多两个故障，一个观测故障时 MAPPO 反而更好。',
    relation: '把八篇放在一起看，据我们读到的范围，别人看起来已经做了的有：按部件共用并变换观测，四腿共用 actor，左右镜像，轮足行驶中多电机的设置，留出故障配对，腿经验迁移的动机。我们可能还能补的，是多电机失驱下与普通网络、加对称网络的受控对比，观测重排的作用，以及按电机定义故障。我们不说首次，也不说更好，IEEE Xplore、知网、万方还没查，可能有遗漏。接下来除了前面说的公平对照、消融和多种子，还会看故障标志延迟、漏报、位置出错的情形。之前做过一次三腿组合留出的试探，没读出见过和没见过的组合的差别，所以不作主要方向。谢谢大家，请老师同学指正。',
  },
  en: {
    title: 'Good afternoon. Today I will cover two things. First, how our leg-shared policy works. Second, the eight most relevant papers we have read, and how they relate to our work. This version is shorter, with one idea per slide.',
    ps: 'First, the problem and the policy. The robot is wheel-legged with 16 motors. While it moves, any one to four motors can suddenly lose torque; we want one policy that keeps standing and keeps following the command, and we assume the policy knows which motors failed. Each step it reads a 53-dimensional observation plus 30 dimensions of condition information, 16 of which are failure flags. We have one leg network, called once per leg at every step, four calls with the same parameters, each outputting the four motor commands of that leg, which together make 16.',
    views: 'So that one network can serve all four legs, each leg first reorders its input to be centered on itself. The right legs are mirrored and the rear legs are swapped front to back, so every leg reads the same order: itself, the opposite-side leg, the other leg on the same side, the diagonal leg. Front and rear are not truly symmetric, so we add a front/rear flag, zero for front and one for rear. On the output side, the hip outputs of the right legs are negated back.',
    result: 'Now the results. In simulation, on the development set, after 10,000 iterations, averaged over two seeds. The three networks: plain, one whole-body network; plain plus symmetry, the same network run twice and averaged; leg-shared, one leg network called four times. With two failed motors success is 0.818, 0.735 and 0.619; with three, 0.531, 0.419 and 0.299. The limits: simulation only, the networks also differ in input path, parameter count and noise parameters, and the gain seems to show mainly in continuing to follow the command. What we are doing now: a fairer comparison where the baselines also read the 30-dimensional condition info; ablations removing the rear-leg reordering and the front/rear flag; and four seeds per network.',
    relimb: 'A word on reading these pages: each follows the same order, venue, problem, motivation, setup, method, result, limits, with our own redrawn sketch on the right and details in the notes. The first paper is ReLimb, a preprint from December 2026 that the authors call preliminary. After losing a wheel, calf or leg, one whole-body network averages its output with the output on mirrored input, so training on the left also works on the right. 448 conditions, 95.8 percent, plus real robot. It has no per-leg sharing, its failure unit is limb loss, and its platform is the closest to ours.',
    masa: 'The second paper is MASA, ICRA 2024. It splits a symmetric robot into parts, one agent per part, one shared policy, with the observation first transformed into each part\'s own frame. It beats a single-agent baseline on five tasks, and sharing without the transform fails. It has no failures and uses multi-agent PPO. Its core design looks basically the same as ours.',
    rolt: 'The third paper is ROLT, IROS 2025. The motivation is that fault-tolerant experience on one leg may transfer to other legs. One token per leg, processed together by a two-layer Transformer. The hexapod is trained on three joints and tested on nine unseen ones, and all nine survive. It breaks one joint at a time, the seed count is not stated, and there is no observation reordering.',
    hiorder: 'The fourth paper is Higher-Order, a preprint whose page says it was accepted to an IROS 2026 workshop, so a workshop paper. It asks whether robustness can come from the representation alone. On Go1, 44 of 66 actuator pairs are trained and 22 held out, with message passing on a cell complex. Degraded-test return is 22.40, against 19.98 for the whole-body MLP and 18.15 for per-joint sharing. It uses exactly two actuators, and per-joint sharing is only a baseline there.',
    masq: 'The fifth paper is MASQ, a preprint from 2024. It is not an ICML main-conference paper; it was only shown as a poster at an affiliated event. One agent per Go2 leg, one actor shared by four legs, MAPPO, with a leg ID to tell legs apart. The motivation is sharing experience for training efficiency; it shows curves against PPO and has no failures.',
    mash: 'The sixth paper is MASH, a preprint from August 2025; we found no published version. Same idea as MASQ on a humanoid: two legs share one actor, two arms share another, MAPPO. Iterations to converge are 1,306 versus 1,661, but iterations and episodes are not on the same basis. No failures and no observation transform.',
    jat: 'The seventh paper is JAT, IJCNN, June 2026. A hexapod with one token per joint and cross-attention, with the damage mask in the keys. Locked or zero torque, one to three joints, all on one leg, 60 configurations, with a real robot. Success is 80.3 percent against 2.7 for a plain MLP. Held-out combinations are not stated, and at deployment a rule module infers failed joints with 75.6 percent accuracy.',
    composer: 'The eighth paper is COMPOSER, ICRA 2024, on snake robots. One agent per joint, one shared policy, local observations plus self-attention communication. No faults in training; at test one or two segments get zero action, and success drops more slowly than for PPO and MAPPO. At most two faults, and with one observation fault MAPPO is actually better.',
    relation: 'Putting the eight together, within what we read, others seem to have already done: sharing a policy over parts with observation transforms, a shared actor over four legs, left-right mirroring, the wheel-legged multi-motor failure setting while moving, held-out failure pairs, and leg-to-leg transfer as motivation. What we may still add is a controlled comparison under multi-motor failure against a plain and a symmetric network, the effect of observation reordering, and defining failures per motor. We do not claim first or better, IEEE Xplore, CNKI and Wanfang are not yet searched, and we may have missed papers. Beyond the fairer comparison, ablations and seeds, we will look at delayed, missed or wrong failure flags. An earlier probe holding out three-leg combinations showed no difference between seen and unseen combinations, so it is not our main direction. Thank you, and we welcome your corrections.',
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

// 2 问题与策略
{
  const s = newSlide('ps');
  title(s, L('问题与策略', 'Problem and policy'));
  items(s, [
    [L('机器人：', 'Robot: '), L('轮足机器人，16 个电机（每条腿：髋、大腿、小腿、轮）', 'wheel-legged, 16 motors (per leg: hip, thigh, calf, wheel)')],
    [L('问题：', 'Problem: '), L('行驶中任意 1–4 个电机突然没力矩，要求还能站住并继续按指令行驶', 'while moving, any 1–4 motors suddenly lose torque; keep standing and keep following the command')],
    [L('假设：', 'Assumption: '), L('策略知道是哪几个电机坏了', 'the policy is told which motors failed')],
  ], 0.6, 1.3, 12.1, 1.5, 18);
  const boxes = [
    L('53 维观测\n+ 30 维条件信息\n（含 16 个故障标志）', '53-D observation\n+ 30-D condition info\n(incl. 16 failure flags)'),
    L('重排成 4 个视角\n（每条腿一个）', 'Reordered into 4 views\n(one per leg)'),
    L('腿网络，调用 4 次\n同一套参数\n84 维输入 → 4 维输出', 'Leg network, called 4×\nsame parameters\n84-D in → 4-D out'),
    L('16 个电机指令\n（4 条腿 × 4 个）', '16 motor commands\n(4 legs × 4 each)'),
  ];
  const w = 2.65, gap = 0.5, y = 3.0, h = 1.7;
  boxes.forEach((t, i) => {
    const x = 0.6 + i * (w + gap);
    s.addText(t, { shape: pres.shapes.RECTANGLE, x, y, w, h, fill: { color: i === 2 ? COL.tint : 'FFFFFF' }, line: { color: i === 2 ? COL.main : COL.line, width: 1 }, fontFace: FONT, fontSize: 17, color: COL.text, align: 'center', valign: 'middle', margin: 4 });
    if (i < 3) s.addShape(pres.shapes.LINE, { x: x + w + 0.05, y: y + h / 2, w: gap - 0.1, h: 0, line: { color: COL.gray, width: 1.25, endArrowType: 'triangle' } });
  });
  caption(s, 4.2, 4.75, L('示意：我们的策略', 'Sketch of our policy'));
  items(s, [
    [L('读：', 'Reads: '), L('53 维观测 + 30 维条件信息，其中 16 个是电机故障标志', '53-D observation + 30-D condition info, of which 16 are motor-failure flags')],
    [L('调用：', 'Calls: '), L('每步对四条腿各调用一次，四次共用同一套参数', 'once per leg at every step, four calls with the same parameters')],
    [L('输出：', 'Outputs: '), L('每次只给本腿 4 个电机（髋、大腿、小腿、轮）的指令', 'each call gives the commands for the 4 motors of its own leg')],
  ], 0.6, 5.2, 12.1, 1.7, 18);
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

// 4 结果与局限
{
  const s = newSlide('result');
  title(s, L('目前结果（只有仿真）与局限', 'Results so far (simulation only) and limits'));
  s.addText(L('开发集，10000 轮，两个种子的平均成功率。成功 = 故障后保持直立，且沿指令方向的平均速度不低于指令的一半。', 'Development set, 10,000 iterations, mean over two seeds. Success = stays upright after the failure and moves along the command at no less than half the commanded speed.'), { x: 0.6, y: 1.3, w: 12.1, h: 0.75, fontFace: FONT, fontSize: 16, color: COL.text, margin: 0, valign: 'top', isTextBox: true });
  s.addText(L('三种网络：普通网络 = 一个整机网络；普通加对称 = 同一网络算两遍取平均；四腿共用 = 一个腿网络调用 4 次。', 'The three networks: plain = one whole-body network; plain + symmetry = the same network run twice and averaged; leg-shared = one leg network called 4 times.'), { x: 0.6, y: 2.1, w: 12.1, h: 0.75, fontFace: FONT, fontSize: 16, color: COL.text, margin: 0, valign: 'top', isTextBox: true });
  const H = (t) => ({ text: t, options: { bold: true, color: COL.main, fontFace: FONT, fontSize: 16, align: 'center' } });
  const C = (t, o = {}) => ({ text: t, options: Object.assign({ fontFace: FONT, fontSize: 16, color: COL.text, align: 'center' }, o) });
  const bd = [{ type: 'none' }, { type: 'none' }, { pt: 0.75, color: 'BFBFBF' }, { type: 'none' }];
  const rows = [
    [H(''), H(L('四腿共用', 'Leg-shared')), H(L('普通 + 对称', 'Plain + symmetry')), H(L('普通', 'Plain'))],
    [C(L('坏 2 个电机', '2 failed motors'), { align: 'left', bold: true }), C('0.818', { bold: true }), C('0.735'), C('0.619')],
    [C(L('坏 3 个电机', '3 failed motors'), { align: 'left', bold: true }), C('0.531', { bold: true }), C('0.419'), C('0.299')],
  ];
  const tr = rows.map(r => r.map(c => ({ text: c.text, options: Object.assign({}, c.options, { border: bd, valign: 'middle', margin: [3, 6, 3, 6] }) })));
  s.addTable(tr, { x: 0.6, y: 3.0, w: 7.6, colW: [2.5, 1.7, 1.9, 1.5], rowH: 0.5 });
  s.addText(L('局限：', 'Limits:'), { x: 0.6, y: 4.85, w: 3, h: 0.4, fontFace: FONT, fontSize: 18, bold: true, color: COL.main, margin: 0, isTextBox: true });
  s.addText([
    { text: L('只有仿真，没有实机', 'Simulation only, no real robot'), options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: L('输入路径、参数量、噪声参数也不同，公平对照正在补做', 'Input path, parameter count and noise parameters also differ; a fairer comparison is being run'), options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: L('看起来差别主要体现在“能继续按指令行驶”，而不是“更不容易摔”', 'The gain seems to show mainly in continuing to follow the command, not in falling less'), options: { bullet: true } },
  ], { x: 0.6, y: 5.3, w: 12.1, h: 1.5, fontFace: FONT, fontSize: 16, color: COL.text, margin: 0, valign: 'top', isTextBox: true });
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

// 16 总结 2
{
  const s = newSlide('relation');
  title(s, L('8 篇与我们的关系（据我们读到的范围）', 'How the 8 papers relate to ours (within what we read)'));
  s.addText(L('别人看起来已经做了的', 'Others seem to have done'), { x: 0.6, y: 1.45, w: 6.2, h: 0.4, fontFace: FONT, fontSize: 18, bold: true, color: COL.main, margin: 0, isTextBox: true });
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


// ---------- 输出 ----------
const pptxName = L('组会汇报_精简版_2026-12-22.pptx', 'GroupMeeting_Compact_2026-12-22.pptx');
const mdName = L('演讲稿_2026-12-22.md', 'Script_2026-12-22_EN.md');
const slideTitles = {
  zh: ['标题', '问题与策略', '每条腿的视角', '目前结果与局限', 'ReLimb', 'MASA', 'ROLT', 'Higher-Order', 'MASQ', 'MASH', 'JAT', 'COMPOSER', '8 篇与我们的关系'],
  en: ['Title', 'Problem and policy', 'Each leg\'s view', 'Results and limits', 'ReLimb', 'MASA', 'ROLT', 'Higher-Order', 'MASQ', 'MASH', 'JAT', 'COMPOSER', 'The 8 papers vs ours'],
}[lang];
let md = L('# 演讲稿（2026-12-22，精简版）\n\n每页 3–6 句，口语化。总长约 10 分钟。\n\n', '# Script (2026-12-22, compact version)\n\n3–6 sentences per slide, spoken style. Total about 10 minutes.\n\n');
let chars = 0;
scripts.forEach(([k, txt], i) => {
  md += `## ${L('第 ' + (i + 1) + ' 页：', 'Slide ' + (i + 1) + ': ')}${slideTitles[i]}\n\n${txt}\n\n`;
  chars += txt.length;
});
const words = scripts.reduce((a, [, t]) => a + t.split(/\s+/).length, 0);
md += L(`（全稿共 ${chars} 字，按每分钟 200 字（讲演语速）估算约 ${(chars / 200).toFixed(1)} 分钟。）\n`, `(About ${words} words; at 110 words per minute (presentation pace) roughly ${(words / 110).toFixed(1)} minutes.)\n`);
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
