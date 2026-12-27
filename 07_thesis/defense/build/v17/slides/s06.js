// 第 6 页：3.1 方法总体架构（论文 4.3–4.7 节，图 4-1、4-3）。序号对应第 5 页三项研究内容
const path = require('path');
module.exports = function (pres, L) {
  const { C, F, G, P } = L, n = (t, o) => ({ text: t, options: { ...o } });
  const s = L.slide({ nav: 2, title: '3.1 方法总体架构' });
  const no = (t, x, y, c) => L.oval(s, x - 0.19, y - 0.19, 0.38, 0.38, { fill: c || C.dark, color: C.white, bold: true, fontSize: F.body, text: t, name: '序号' });
  [['1', '失效建模', C.dark], ['2', '腿间参数共享', C.dark], ['3', '观测对齐', C.dark]].forEach(([k, t, c], i) => { const x = [7.45, 9.2, 11.4][i]; no(k, x, 1.14, c); L.text(s, t, x + 0.27, 0.98, 1.6, 0.32, { wrap: false }); });
  const box = (x, y, w, h, a, b, o = {}) => L.rect(s, x, y, w, h, { fill: o.f || C.white, line: o.c || C.main, lw: 1.5, name: '框', wrap: false, text: [n(a, { bold: true, color: o.t || C.dark, breakLine: !!b }), ...(b ? [n(b, { fontSize: F.small, color: o.t || C.ink })] : [])] });
  const go = (x1, y1, x2, y2, o = {}) => L.line(s, x1, y1, x2, y2, { color: C.dark, w: 2.25, head: true, ...o });
  const y0 = G.y0, bot = 4.5, H = bot - y0, h = 0.8, gg = (H - 3 * h) / 2, R = [0, 1, 2].map((i) => y0 + i * (h + gg));
  const xA = G.x, wA = 2.75, xB = 3.75, wB = 2.45, xC = 6.75, wC = 2.45, xD = 9.65, wD = 1.2, xE = 11.3, wE = G.x + G.w - xE;
  box(xA, R[0], wA, h, '失效标志', '指示哪个电机失效', { f: C.main, t: C.white }); box(xA, R[1], wA, h, '环境参数', '质量、摩擦、失效标志', { f: C.light }); box(xA, R[2], wA, h, '当前观测', '机身姿态、关节与轮速', { f: C.light });
  go(xA + wA / 2, R[0] + h, xA + wA / 2, R[1]); go(xA + wA, R[1] + h / 2, xB, R[1] + h / 2); go(xA + wA, R[2] + h / 2, xB, R[2] + h / 2);
  [[xB, wB, '观测对齐'], [xC, wC, '共享腿网络']].forEach(([x, w, t]) => { L.rect(s, x, y0, w, H, { fill: C.orangePale, line: C.orange, lw: 2.25, name: '模块' }); L.tag(s, t, x, y0, w, 0.42, { fill: C.orange, fontSize: 20 }); });
  const r0 = y0 + 0.54, u = (H - 0.64) / 4, rh = u - 0.1, LEG = ['左前腿', '右前腿', '左后腿', '右后腿'];
  LEG.forEach((t, i) => { const y = r0 + i * u, c = y + rh / 2; L.rect(s, xB + 0.2, y, wB - 0.4, rh, { fill: C.white, line: C.orange, text: t + '视角', fontSize: F.small, wrap: false, name: '视角' }); L.rect(s, xD, y, wD, rh, { fill: C.light, line: C.main, lw: 1.25, text: t + '动作', fontSize: F.small, wrap: false, name: '动作' }); go(xB + wB, c, xC, c); go(xC + wC, c, xD, c); });
  L.text(s, [n('同一组参数', { bold: true, color: C.orange, fontSize: 22, breakLine: true }), n('依次计算四条腿')], xC, y0 + 0.42, wC, H - 0.42, { align: 'center', wrap: false, lineSpacingMultiple: 1.2 });
  L.rect(s, xE, y0, wE, H, { fill: C.white, line: C.main, lw: 1.5, name: '机器人框' }); const iw = wE - 0.12; L.pic(s, path.join(P.FIG8, 'a_stand.png'), xE + 0.06, y0 + 0.3, iw, 'Go2-W 轮足机器人');
  L.text(s, [n('Go2-W', { bold: true, color: C.dark, breakLine: true }), n('16 个电机', { fontSize: F.small })], xE, y0 + 1.8, wE, 0.8, { align: 'center', wrap: false }); { const bx = xD + wD + 0.14, cy = (i) => r0 + i * u + rh / 2; [0, 1, 2, 3].forEach((i) => L.line(s, xD + wD, cy(i), bx, cy(i), { color: C.dark, w: 2.25 })); L.line(s, bx, cy(0), bx, cy(3), { color: C.dark, w: 2.25 }); go(bx, (cy(0) + cy(3)) / 2, xE, (cy(0) + cy(3)) / 2); }
  no('1', xA + 0.02, R[0] + 0.02, C.dark); no('3', xB + 0.02, y0 + 0.02, C.dark); no('2', xC + 0.02, y0 + 0.02, C.dark);
  const fy = bot + 0.15, fx = xE + wE / 2, ox = xA + wA / 2; L.line(s, fx, bot, fx, fy, { color: C.dark, w: 2.25 }); L.line(s, ox, fy, fx, fy, { color: C.dark, w: 2.25 }); go(ox, fy, ox, bot);
  // 训练流程
  const ty = 4.92, th = G.y1 - ty, by = ty + 0.5, bh = th - 0.62, m = by + bh / 2, W = 2.45;
  L.rect(s, G.x, ty, G.w, th, { line: C.gray, lw: 1.5, dash: true, name: '训练框' }); L.tag(s, '训练过程', G.x, ty, 1.4, 0.36, { fill: C.gray, fontSize: F.small, wrap: false });
  const T = [[0.65, '并行仿真', '随机注入电机失效'], [3.75, '奖励函数', '速度跟随、姿态稳定'], [6.75, '近端策略优化', 'PPO，更新网络参数'], [10.2, '价值网络', '评估当前状态']];
  T.forEach(([x, a, b], i) => box(x, by, W, bh, a, b, { f: C.rest, c: C.gray }));
  go(0.65 + W, m, 3.75, m); go(3.75 + W, m, 6.75, m); go(10.2, m, 6.75 + W, m); go(6.75 + W / 2, by, 6.75 + W / 2, bot, { dash: true });
  L.conclude(s, '失效信息经观测对齐后输入共享腿网络，由同一策略控制全部 16 个电机');
};
