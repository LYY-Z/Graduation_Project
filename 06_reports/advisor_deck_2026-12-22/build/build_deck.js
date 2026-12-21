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
pres.title = L('组会汇报', 'Group meeting');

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
    title: "老师们好。今天我分两部分向大家汇报。第一部分，是我们组里正在做的四腿共用策略。第二部分，是和它最相关的八篇论文。讲得不够好的地方，请老师多指正。",
    leg1: "先看第二页。我们用的是轮足机器人，一共有十六个电机。每条腿有四个电机，从里到外是髋、大腿、小腿和轮。红色打叉的这个电机，就是行驶中突然没有力的电机，再看右边，我们只训练一个腿网络。图里画了四个方框，其实是同一个网络，用的是同一套参数。每走一步，四条腿各用它一次，每次只输出这一条腿的四个电机指令。那四条腿怎么共用呢，请看下一页。",
    leg2: "要让四条腿共用，关键是让每条腿都把自己排在第一位。大家看第三页，左边是左前腿看到的情况：自己排第一，对面的右前腿排第二，同一侧的左后腿排第三，对角的右后腿排第四。这个坏电机在左前腿上，所以在它看来，坏电机就在自己身上。再看右边，这是右后腿，它也是自己排第一，对面的左后腿第二，同侧的右前腿第三，对角的左前腿第四。同一个坏电机，在右后腿看来，就在对角那条腿上。右边的腿做左右镜像，后面的腿再前后对调。前腿和后腿又不完全一样，所以还多给了一位标志，告诉网络它是前腿还是后腿。第一部分就讲到这里，下面看相关的论文。",
    relimb: "第一篇是 ReLimb，二〇二六年十二月的预印本，作者说这是初步版本。它研究轮足机器人丢了轮子、小腿或者整条腿以后，怎么继续行走。动机是，左边的损伤在右边总有镜像对应的情形，可以共用经验。方法请看右边的图，用一个整机网络，把输出和镜像输入的输出取平均。四百四十八个测试条件，平均成功率是百分之九十五点八，它是初步版本，完整评估要等后续版本，网络也没有按腿共用。",
    masa: "第二篇是 MASA，发表在二〇二四年的机器人会议 ICRA。它认为普通网络没有用上机器人本身的对称性。动机是多智能体里共用参数，可以缩小优化空间、学得更快。方法是把机器人分成几个部件，每个部件一个智能体，共用一套策略，先把整机观测变换到各部件自己的视角。五个任务上，同样的训练量下比单智能体好；只共用参数、不做变换，训练就失败。",
    rolt: "第三篇是 ROLT，二〇二五年的 IROS。它关心分布外的泛化，动机是，一条腿学到的容错经验，可能迁移到其他腿。方法是每条腿一个 token，再加一个动作 token，用两层 Transformer 一起处理。六足机器人练三个关节，测九个没练过的，九个都没有摔倒，对比方法有七个提前摔倒。它每次只坏一个关节，",
    hiorder: "第四篇是 Higher-Order，二〇二六年十月的预印本，页面注明被 IROS 二〇二六年的一个研讨会接收。它问的是，不加专门的故障机制，只靠表示方式，能不能做到鲁棒。机器人是 Go1，每回合固定一对执行器，可能健康、变弱或者失效，六十六对里练四十四对，留出二十二对来测试。方法是在关节、边和面组成的结构上做消息传递。退化测试的回报是二十二点四，整机网络是十九点九八，逐关节共用的是十八点一五。它只考虑恰好两个执行器。",
    masq: "第五篇是 MASQ，二〇二四年的预印本。它研究单个四足机器人的训练效率，动机是让几条腿共享经验。方法是每条腿一个智能体，四条腿共用一个 actor，每条腿的观测里带着腿的编号。结果是和 PPO 基线比训练曲线，正文没有给出具体数值。",
    mash: "第六篇是 MASH，二〇二五年八月的预印本。它把类似的想法用到人形机器人上，动机是加快训练收敛、改善全身协作。方法是两条腿共用一个 actor，两条手臂共用另一个。同样训练三千回合，达到收敛所需的迭代数，是一千三百零六对一千六百六十一。不过迭代数和回合数的统计口径不一致，论文也没有报告随机种子数，同样不涉及故障。",
    jat: "第七篇是 JAT，二〇二六年六月的 IJCNN，研究六足机器人的关节损伤。问题是损伤会改变有效的动作空间，而且损伤的位置不能直接观测。方法是每个关节一个 token，用一个网络处理，把损伤掩码放进注意力里，部署时由规则模块推断哪里坏了。关节锁死或没有力矩，同时一到三个，限定在同一条腿上，一共六十种。成功率是百分之八十点三三，普通网络只有百分之二点七三。局限是损伤限定在同一条腿上。",
    composer: "第八篇是 COMPOSER，二〇二四年的 ICRA，研究蛇形机器人。关节很多，集中式策略很难训练，所以用模块化的共享策略，希望学得更高效，对单个执行器故障也更稳。方法是每个体段一个智能体，共用一个策略，通过自注意力交换信息。训练时没有故障，测试时让一到两个体段的动作置零。零个、一个、两个动作故障时，成功率分别是零点九零、零点五五、零点三三，都高于对比方法。",
    relation: "最后一页，把这八篇和我们的工作放在一起看。据我读到的范围，已有工作已经涉及的有：按部件共用策略并变换观测，四条腿共用一个 actor，左右镜像，轮足机器人行驶中的多电机故障设置，留出故障组合的测试，以及腿之间迁移容错经验的想法。我们可能还能补充的有三点：多个电机失效时，和整机网络、加了左右对称的整机网络做受控对比；观测重排在这个设置下到底起多大作用；还有以单个电机而不是肢体为单位定义故障，这一点为什么重要，还需要论证。接下来我们在做公平的对照、去掉部分设计的消融实验、补充随机种子，也会看故障标志延迟或出错的情形。以上都只限于我读到的文献，可能有遗漏。我的汇报就到这里，请老师批评指正，谢谢大家。",
  },
  en: {
    title: "Good afternoon, professors. Today I will give my report in two parts. The first part is the leg-shared policy that our group is working on. The second part is the eight papers most closely related to it. Please point out anything I get wrong.",
    leg1: "Let me start with page two. We use a wheel-legged robot with sixteen motors. In the picture on the left, you can see the robot from above, with the front at the top. Each leg has four motors: from the inside out, the hip, the thigh, the calf and the wheel. The red crossed motor is one that suddenly loses its torque while the robot is moving. Now look at the right side. We train only one leg network. I drew four boxes, but they are the same network with the same parameters. At every step, each of the four legs uses it once, and each time it outputs the commands for the four motors of that leg only. So how can four legs share one network? Let me show you on the next page.",
    leg2: "To let four legs share one network, every leg puts itself first. On page three, the left picture is what the front-left leg sees: itself first, the opposite front-right leg second, the other leg on the same side, rear-left, third, and the diagonal rear-right leg fourth. The failed motor is on the front-left leg, so from its point of view, the failed motor is on itself. Now look at the right picture. This is the rear-right leg. It also puts itself first, then the opposite rear-left leg, then the same-side front-right leg, and the diagonal front-left leg last. The same failed motor is now on the diagonal leg. Right-side legs are mirrored left to right, and rear legs are swapped front to back, so that the order is consistent. Front and rear legs are not exactly the same, so we also add one extra bit to tell the network whether it is a front leg or a rear leg. That is the end of the first part. Now let me turn to the related papers.",
    relimb: "The first paper is ReLimb, a preprint from December 2026, which the authors call a preliminary version. It studies a wheel-legged robot that loses a wheel, a calf or a whole leg and still has to keep walking. The motivation is that every damage on the left side has a mirrored counterpart on the right, so experience can be reused. For the method, please look at the diagram: one whole-body network, whose output is averaged with its output on the mirrored input. Over four hundred and forty-eight test conditions, the average success rate is ninety-five point eight percent, and there were twenty-two real-robot trials without a fall. Since it is a preliminary version, the full evaluation is left to later versions, and the network is not shared across legs.",
    masa: "The second paper is MASA, published at ICRA in 2024. It points out that ordinary networks do not use the symmetry of the robot. The motivation is that parameter sharing in multi-agent learning can shrink the search space and speed up learning. The method is to split the robot into parts, with one agent per part and one shared policy, after transforming the whole observation into each part's own view. On five tasks it beats a single-agent baseline with the same training budget, and sharing without the transform fails to train. It needs domain knowledge about the structure, and it does not consider failures.",
    rolt: "The third paper is ROLT, from IROS 2025. It is about generalization to out-of-distribution conditions, because simulating every case is too expensive. The motivation is that fault-tolerant experience learned on one leg may transfer to the other legs. The method uses one token per leg plus an action token, processed together by a two-layer Transformer. A hexapod is trained on three joints and tested on nine unseen joints. All nine stay upright, while the baseline falls early in seven. It breaks only one joint at a time, and the number of seeds and the fault time are not reported.",
    hiorder: "The fourth paper is Higher-Order, a preprint from October 2026. Its page says it was accepted to an IROS 2026 workshop. The question is whether robustness can come from the representation alone, without a special fault mechanism. The robot is a Go1. In each episode one pair of actuators is fixed as healthy, weak or failed. Forty-four of sixty-six pairs are used for training and twenty-two are held out. The method is message passing over a structure of joints, edges and faces. In the degraded test, the return is twenty-two point four, against nineteen point nine eight for the whole-body network and eighteen point one five for per-joint sharing. It only considers exactly two actuators.",
    masq: "The fifth paper is MASQ, a preprint from 2024. It studies training efficiency for a single quadruped, and the motivation is that the legs can share experience. The method is one agent per leg, with one actor shared by all four legs, and each leg's observation includes a leg ID. The robot is a Go2 without failures, and robustness is tested with heavy hits and side kicks. The result is a training curve compared with a PPO baseline, and the text gives no numerical values. It does not consider failures, it tells the legs apart by ID, and it does not say whether the training budgets match.",
    mash: "The sixth paper is MASH, a preprint from August 2025. It applies a similar idea to a humanoid, to speed up convergence and improve whole-body coordination. Two legs share one actor, and two arms share another. With the same three thousand training episodes, the number of iterations to converge is thirteen hundred and six against sixteen hundred and sixty-one. However, iterations and episodes are counted on different bases, the number of seeds is not reported, and failures are not considered.",
    jat: "The seventh paper is JAT, from IJCNN in June 2026. It studies joint damage on a hexapod. The damage changes the effective action space, and its location cannot be observed directly. The method uses one token per joint with a single network, puts a damage mask into the attention, and uses a rule module to infer the failed joints at deployment. One to three joints are locked or have zero torque, all on the same leg, which gives sixty configurations. The success rate is eighty point three three percent, while a plain network reaches only two point seven three percent. The damage is limited to one leg.",
    composer: "The eighth paper is COMPOSER, from ICRA 2024, on snake robots. With so many joints, a centralized policy is hard to train, so it uses a modular shared policy, hoping for more efficient learning and more robustness to a single actuator fault. Each segment is one agent, all sharing one policy and exchanging information through self-attention. There are no faults in training; at test time, one or two segments get zero action. With zero, one and two action faults, the success rates are point nine zero, point five five and point three three, all higher than the baselines. It tests at most two faults.",
    relation: "On the last page, let me put the eight papers next to our work. As far as I have read, prior work already covers sharing a policy over parts with observation transforms, one actor shared by four legs, left-right mirroring, the wheel-legged multi-motor failure setting, testing on held-out failure combinations, and the idea of transferring fault-tolerant experience between legs. What we may add is three things: a controlled comparison under multi-motor failure against a whole-body network and a mirror-averaged one; how much the observation reordering matters in this setting; and defining failures per motor instead of per limb, whose importance still has to be argued. Next, we are running a fair comparison, ablations, and more seeds, and we will also test delayed or wrong failure flags. All of this is limited to the literature I have read, and I may have missed something. That is the end of my report. Thank you, and please give me your comments.",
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
  s.addText(L('组会汇报', 'Group meeting'), { x: 0.9, y: 3.9, w: 11.5, h: 0.5, fontFace: FONT, fontSize: 20, color: COL.text, margin: 0, isTextBox: true });
  s.addText('2026-12-22', { x: 0.9, y: 4.5, w: 11.5, h: 0.4, fontFace: FONT, fontSize: 18, color: COL.gray, margin: 0, isTextBox: true });
}

// 2 一个腿网络，四条腿轮流用
{
  const s = newSlide('leg1');
  title(s, L('一个腿网络，四条腿轮流用', 'One leg network, used by the four legs in turn'));
  const RED = 'C00000';
  const legs = [
    { n: L('左前', 'FL'), left: true, y: 3.0 },
    { n: L('右前', 'FR'), left: false, y: 3.0 },
    { n: L('左后', 'RL'), left: true, y: 4.25 },
    { n: L('右后', 'RR'), left: false, y: 4.25 },
  ];
  // 机身
  s.addText('', { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.15, x: 2.9, y: 2.6, w: 1.2, h: 2.2, fill: { color: COL.tint }, line: { color: COL.main, width: 1.25 } });
  s.addText(L('前', 'Front'), { x: 2.9, y: 2.12, w: 1.2, h: 0.4, fontFace: FONT, fontSize: 16, bold: true, color: COL.main, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
  legs.forEach((g, gi) => {
    const x0 = g.left ? 2.9 : 4.1, x1 = g.left ? 1.35 : 5.65;
    s.addShape(pres.shapes.LINE, { x: Math.min(x0, x1), y: g.y, w: Math.abs(x1 - x0), h: 0, line: { color: COL.gray, width: 4 } });
    for (let i = 0; i < 4; i++) {
      const cx = g.left ? 2.65 - i * 0.36 : 4.35 + i * 0.36;
      const bad = gi === 0 && i === 2;
      s.addText(bad ? '×' : '', { shape: pres.shapes.OVAL, x: cx - 0.15, y: g.y - 0.15, w: 0.3, h: 0.3, fill: { color: bad ? RED : 'FFFFFF' }, line: { color: bad ? RED : COL.main, width: 1.5 }, fontFace: 'Arial', fontSize: 14, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle', margin: 0 });
    }
    s.addText(g.n, { x: g.left ? 0.5 : 5.75, y: g.y - 0.2, w: 0.8, h: 0.4, fontFace: FONT, fontSize: 16, bold: true, color: COL.text, align: g.left ? 'right' : 'left', valign: 'middle', margin: 0, isTextBox: true });
  });
  s.addText(L('这个电机失去力矩', 'This motor has lost torque'), { x: 0.5, y: 2.3, w: 2.7, h: 0.35, fontFace: FONT, fontSize: 14, color: RED, align: 'left', valign: 'middle', margin: 0, isTextBox: true });
  s.addShape(pres.shapes.LINE, { x: 1.93, y: 2.68, w: 0, h: 0.17, line: { color: RED, width: 1.25, endArrowType: 'triangle' } });
  s.addText(L('每条腿 4 个圆点，由内向外：髋、大腿、小腿、轮', 'Four dots per leg, inside to outside: hip, thigh, calf, wheel'), { x: 0.5, y: 5.05, w: 6.1, h: 0.6, fontFace: FONT, fontSize: 14, color: COL.gray, align: 'center', valign: 'top', margin: 0, isTextBox: true });
  // 右边：4 个腿网络
  const names = [L('左前腿 4 个电机指令', 'FL leg: 4 motor commands'), L('右前腿 4 个电机指令', 'FR leg: 4 motor commands'), L('左后腿 4 个电机指令', 'RL leg: 4 motor commands'), L('右后腿 4 个电机指令', 'RR leg: 4 motor commands')];
  const bw = 1.6, bh = 0.68, bg = 0.2, bx0 = 8.1, by0 = 2.0;
  s.addShape(pres.shapes.RECTANGLE, { x: bx0 - 0.15, y: by0 - 0.12, w: bw + 0.3, h: 4 * bh + 3 * bg + 0.24, fill: { type: 'none' }, line: { color: COL.main, width: 1, dashType: 'dash' } });
  s.addText(L('同一套参数', 'Same parameters'), { x: bx0 - 0.4, y: by0 + 4 * bh + 3 * bg + 0.17, w: bw + 0.8, h: 0.35, fontFace: FONT, fontSize: 14, color: COL.main, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
  s.addText(L('全身观测 + 哪些电机坏了，按本腿视角排好', 'Whole-body observation + which motors failed, arranged from this leg\u2019s view'), { x: 6.3, y: 1.1, w: 3.9, h: 0.6, fontFace: FONT, fontSize: 14, color: COL.gray, align: 'center', valign: 'bottom', margin: 0, isTextBox: true });
  names.forEach((nm, i) => {
    const y = by0 + i * (bh + bg), cy = y + bh / 2;
    s.addText(L('腿网络', 'Leg network'), { shape: pres.shapes.RECTANGLE, x: bx0, y, w: bw, h: bh, fill: { color: COL.main }, line: { color: COL.main, width: 1 }, fontFace: FONT, fontSize: 16, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle', margin: 2 });
    s.addShape(pres.shapes.LINE, { x: 7.0, y: cy, w: bx0 - 7.0, h: 0, line: { color: COL.gray, width: 1.5, endArrowType: 'triangle' } });
    s.addShape(pres.shapes.LINE, { x: bx0 + bw, y: cy, w: 0.65, h: 0, line: { color: COL.gray, width: 1.5, endArrowType: 'triangle' } });
    s.addText(nm, { x: bx0 + bw + 0.75, y: cy - 0.25, w: 2.8, h: 0.5, fontFace: FONT, fontSize: 14, color: COL.text, align: 'left', valign: 'middle', margin: 0, isTextBox: true });
  });
  // 机器人 → 网络 的总箭头
  items(s, [
    [L('问题：', 'Problem: '), L('轮足机器人 16 个电机，行驶中任意 1–4 个突然失去力矩，仍需保持站立并继续行驶', 'wheel-legged robot with 16 motors; while moving, any 1–4 suddenly lose torque, and it must stay up and keep moving')],
    [L('做法：', 'Approach: '), L('只训练一个“腿网络”，每一步四条腿各调用一次，每次仅负责本腿的 4 个电机', 'one leg network is trained; at every step each leg calls it once, for its own 4 motors')],
  ], 0.6, 6.1, 12.1, 1.0, 18);
}

// 3 每条腿都把自己排在第一位
{
  const s = newSlide('leg2');
  title(s, L('每条腿都把自己排在第一位', 'Every leg puts itself first'));
  const RED = 'C00000';
  const views = [
    { cx: 3.5, head: L('左前腿看到的', 'Seen by the front-left leg'), nums: { FL: 1, FR: 2, RL: 3, RR: 4 }, note: L('失效电机位于本腿', 'The failed motor is on the own leg') },
    { cx: 9.8, head: L('右后腿看到的', 'Seen by the rear-right leg'), nums: { RR: 1, RL: 2, FR: 3, FL: 4 }, note: L('失效电机位于对角腿', 'The failed motor is on the diagonal leg') },
  ];
  const circ = ['①', '②', '③', '④'];
  views.forEach((v) => {
    s.addText(v.head, { x: v.cx - 2.7, y: 1.3, w: 5.4, h: 0.4, fontFace: FONT, fontSize: 18, bold: true, color: COL.main, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
    s.addText('', { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.12, x: v.cx - 0.7, y: 2.0, w: 1.4, h: 2.2, fill: { color: COL.tint }, line: { color: COL.main, width: 1.25 } });
    s.addText(L('前', 'Front'), { x: v.cx - 0.7, y: 2.0, w: 1.4, h: 0.4, fontFace: FONT, fontSize: 14, color: COL.main, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
    [['FL', L('左前', 'FL'), true, 2.1], ['FR', L('右前', 'FR'), false, 2.1], ['RL', L('左后', 'RL'), true, 3.4], ['RR', L('右后', 'RR'), false, 3.4]].forEach(([k, nm, left, y]) => {
      const n = v.nums[k], x = left ? v.cx - 1.7 : v.cx + 0.7;
      s.addText(circ[n - 1] + '\n' + nm, { shape: pres.shapes.RECTANGLE, x, y, w: 1.0, h: 0.75, fill: { color: n === 1 ? COL.main : 'FFFFFF' }, line: { color: COL.main, width: 1.25 }, fontFace: FONT, fontSize: 16, bold: n === 1, color: n === 1 ? 'FFFFFF' : COL.text, align: 'center', valign: 'middle', margin: 0 });
      if (k === 'FL') s.addText('×', { shape: pres.shapes.OVAL, x: x + 0.04, y: y + 0.04, w: 0.28, h: 0.28, fill: { color: RED }, line: { color: RED, width: 1 }, fontFace: 'Arial', fontSize: 14, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle', margin: 0 });
    });
    s.addText(v.note, { x: v.cx - 2.7, y: 4.45, w: 5.4, h: 0.4, fontFace: FONT, fontSize: 14, color: RED, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
  });
  s.addText(L('① 本腿　② 对侧腿　③ 同侧另一条腿　④ 对角腿　　红色 × = 失效电机（两图中为同一条物理腿）', '① own leg   ② opposite leg   ③ other leg on the same side   ④ diagonal leg    red × = failed motor (the same physical leg in both)'), { x: 0.6, y: 4.95, w: 12.1, h: 0.4, fontFace: FONT, fontSize: 14, color: COL.gray, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
  s.addText([
    { text: L('输入顺序固定为：本腿、对侧腿、同侧另一条腿、对角腿', 'The input order is fixed: own leg, opposite leg, other leg on the same side, diagonal leg'), options: { bullet: true, breakLine: true, paraSpaceAfter: 8 } },
    { text: L('右侧的腿做左右镜像（横向的量取反）；后侧的腿再做前后对调', 'Right-side legs are mirrored left to right (lateral quantities negated); rear legs are additionally swapped front to back'), options: { bullet: true, breakLine: true, paraSpaceAfter: 8 } },
    { text: L('前后腿并不完全相同，因此附加 1 位前后腿标志', 'Front and rear legs are not identical, so one extra front/rear flag bit is added'), options: { bullet: true } },
  ], { x: 0.6, y: 5.45, w: 12.1, h: 1.5, fontFace: FONT, fontSize: 18, color: COL.text, margin: 0, valign: 'top', isTextBox: true });
}

// 7–14 论文
papers.forEach((p) => {
  const s = newSlide(p.key, true);
  const t = p[lang];
  title(s, t.title);
  subline(s, t.sub);
  items(s, t.items, 0.6, 1.85, 6.95, 5.0, lang === 'en' ? 16 : 18);
  OX = 7.9; OY = 2.1;
  DIAG[p.key]();
  caption(s, 7.9, 6.3, t.cap);
  s.addNotes(SC[lang][p.key]);
});

// 16 总结 2
{
  const s = newSlide('relation');
  title(s, L('相关工作与本工作的关系', 'Related work and its relation to this work'));
  s.addText(L('已有工作已涉及的内容', 'Already covered by prior work'), { x: 0.6, y: 1.45, w: 6.2, h: 0.4, fontFace: FONT, fontSize: 18, bold: true, color: COL.main, margin: 0, isTextBox: true });
  s.addText([
    L('按部件共用策略并变换观测（MASA）', 'Policy shared over parts, with observation transforms (MASA)'),
    L('四条腿共用一个 actor（MASQ）', 'One actor shared by four legs (MASQ)'),
    L('左右镜像对称（ReLimb）', 'Left–right mirror symmetry (ReLimb)'),
    L('轮足机器人行驶中的多电机故障设置（ReLimb）', 'Multi-motor failure of a wheel-legged robot while moving (ReLimb)'),
    L('留出故障组合的测试（Higher-Order）', 'Testing on held-out failure combinations (Higher-Order)'),
    L('腿间容错经验迁移的动机（ROLT）', 'Transfer of fault-tolerant experience between legs (ROLT)'),
  ].map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1, paraSpaceAfter: 6 } })), { x: 0.6, y: 1.95, w: 6.0, h: 3.6, fontFace: FONT, fontSize: 16, color: COL.text, margin: 0, valign: 'top', isTextBox: true });
  s.addText(L('本工作可能的补充', 'Possible additions of this work'), { x: 7.1, y: 1.45, w: 5.6, h: 0.4, fontFace: FONT, fontSize: 18, bold: true, color: COL.main, margin: 0, isTextBox: true });
  s.addText([
    L('多电机失效下，与整机网络及加左右对称的整机网络的受控对比（尚待完成）', 'Controlled comparison under multi-motor failure against a whole-body network and a mirror-averaged one (pending)'),
    L('观测重排在该设置下的作用（尚待消融验证）', 'Effect of observation reordering in this setting (ablation pending)'),
    L('以单个电机而非肢体为单位定义故障（意义尚待论证）', 'Defining failures per motor rather than per limb (significance yet to be argued)'),
  ].map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1, paraSpaceAfter: 6 } })), { x: 7.1, y: 1.95, w: 5.6, h: 3.0, fontFace: FONT, fontSize: 16, color: COL.text, margin: 0, valign: 'top', isTextBox: true });
  bottomLine(s, L('以上结论限于已阅读的文献范围。', 'These conclusions are limited to the literature reviewed.'));
}


// ---------- 输出 ----------
const pptxName = L('组会汇报_精简版_2026-12-22.pptx', 'GroupMeeting_Compact_2026-12-22.pptx');
const mdName = L('演讲稿_2026-12-22.md', 'Script_2026-12-22_EN.md');
const slideTitles = {
  zh: ['标题', '一个腿网络，四条腿轮流用', '每条腿都把自己排在第一位', 'ReLimb', 'MASA', 'ROLT', 'Higher-Order', 'MASQ', 'MASH', 'JAT', 'COMPOSER', '8 篇与我们的关系'],
  en: ['Title', 'One leg network, used in turn', 'Every leg puts itself first', 'ReLimb', 'MASA', 'ROLT', 'Higher-Order', 'MASQ', 'MASH', 'JAT', 'COMPOSER', 'The 8 papers vs ours'],
}[lang];
let md = L('# 演讲稿（2026-12-22，精简版）\n\n逐页对着图念，每页一段。\n\n', '# Script (2026-12-22, compact version)\n\n3–6 sentences per slide, spoken style. Total about 10 minutes.\n\n');
let chars = 0;
scripts.forEach(([k, txt], i) => {
  md += (lang === 'zh' ? `【第 ${i + 1} 页】${txt}\n\n` : `[Slide ${i + 1}] ${txt}\n\n`);
  chars += txt.length;
});
const words = scripts.reduce((a, [, t]) => a + t.split(/\s+/).length, 0);
md += L(`（全稿共 ${chars} 字，按每分钟 200 字（讲演语速）估算约 ${(chars / 200).toFixed(1)} 分钟。）\n`, `(About ${words} words; at 120 words per minute roughly ${(words / 120).toFixed(1)} minutes.)\n`);
if (lang === 'en') md += "\n## Questions you may be asked\n\n1. **How is this different from MASA?** As far as I have read, the core design of MASA is very close: it shares a policy over parts and transforms the observation into each part's own frame. It does not consider failures and uses multi-agent PPO. We use a single PPO with an extra front/rear flag, and we look at multi-motor failure.\n\n2. **Why define failures per motor rather than per leg?** In practice a single motor often fails, and failures of different motors on the same leg have different effects. Why this matters still needs further argument.\n\n3. **What results do you have so far?** In simulation, with two failed motors, the success rate is about 0.82, against about 0.74 and 0.62 for the two baseline networks. This is simulation only, with two random seeds, and the networks differ in input path and parameter count, so a fair comparison is still being run.\n\n4. **Is there a real robot?** Not yet. Real-robot validation will depend on the available conditions.\n\n5. **What is next?** A fair comparison where the baselines also read the failure information directly; ablations removing the rear-leg observation reordering and the front/rear flag; four seeds per network; tests with delayed, missed or wrongly located failure flags; and a search of the remaining literature databases.\n";
if (lang === 'zh') md += "\n## 可能被问到的问题与回答\n\n1. **和 MASA 的区别是什么？** 据我读到的范围，MASA 的核心设计和我们很接近：分部件共用策略，把观测变换到各部件自己的视角。它没有涉及故障，用的是多智能体的 PPO；我们用单个 PPO，加一位前后腿标志，针对的是多个电机失效的情形。\n\n2. **为什么按电机而不是按腿定义故障？** 实际中常常是某一个电机出问题，同一条腿上不同电机失效，影响并不一样。不过这一点为什么重要，我们还需要进一步论证。\n\n3. **现在有什么结果？** 仿真里坏两个电机时，成功率大约零点八二，对照的两个网络大约是零点七四和零点六二。只有仿真，只有两个随机种子，对照网络和我们的网络在输入方式、参数量上不完全一致，公平的对照正在补做。\n\n4. **有没有实机？** 目前没有，实机验证要看条件再决定。\n\n5. **下一步做什么？** 先做公平对照，让对照网络也直接读故障信息；再做消融，去掉后腿的观测重排和前后腿标志；每种网络补到四个随机种子；还会测试故障标志延迟、漏报或位置出错的情形，并补查还没查的文献库。\n";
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
