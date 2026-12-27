// 第 6 页：3.1 本文方法总体架构（论文 4.3–4.7 节，图 4-1、4-3）。与第 4 页 GRAM 架构图同一画法；颜色区分来源
const path = require('path');
module.exports = function (pres, L) {
  const { C, F, G, P } = L, n = (t, o) => ({ text: t, options: { ...o } });
  const s = L.slide({ nav: 2, title: '3.1 方法总体架构' });
  [['GRAM 原有', C.gray], ['适配与失效建模', C.main], ['本文创新点', C.orange]].forEach(([t, c], i) => { const x = [7.75, 9.3, 11.45][i]; L.rect(s, x, 1.04, 0.2, 0.2, { fill: c, name: '图例' }); L.text(s, t, x + 0.27, 0.98, 1.2, 0.32, { fontSize: F.small, wrap: false }); });
  const box = (x, y, w, h, a, b, o = {}) => L.rect(s, x, y, w, h, { fill: o.f || C.white, line: o.c || C.main, lw: 1.5, name: '框', wrap: false, text: [n(a, { bold: true, color: o.t || C.dark, breakLine: !!b }), ...(b ? [n(b, { fontSize: F.small, color: o.t || C.ink })] : [])] });
  const go = (x1, y1, x2, y2, o = {}) => L.line(s, x1, y1, x2, y2, { color: C.dark, w: 2.25, head: true, ...o });
  const y0 = G.y0, bot = 4.5, H = bot - y0, h = 0.8, gg = (H - 3 * h) / 2, R = [0, 1, 2].map((i) => y0 + i * (h + gg));
  const xA = G.x, wA = 2.75, xB = 3.75, wB = 2.45, xC = 6.75, wC = 2.45, xD = 9.65, wD = 1.2, xE = 11.3, wE = G.x + G.w - xE;
  box(xA, R[0], wA, h, '失效标志（16 位）', '指示失效的电机', { f: C.light }); box(xA, R[1], wA, h, '环境参数（30 维）', '失效电机的强度置零', { f: C.light }); box(xA, R[2], wA, h, '当前观测（53 维）', '姿态、关节、轮速', { f: C.light });
  go(xA + wA / 2, R[0] + h, xA + wA / 2, R[1]); go(xA + wA, R[1] + h / 2, xB, R[1] + h / 2); go(xA + wA, R[2] + h / 2, xB, R[2] + h / 2);
  [[xB, wB, '观测对齐'], [xC, wC, '共享腿网络']].forEach(([x, w, t]) => { L.rect(s, x, y0, w, H, { fill: C.orangePale, line: C.orange, lw: 2.25, name: '模块' }); L.tag(s, t, x, y0, w, 0.42, { fill: C.orange, fontSize: 20 }); });
  const r0 = y0 + 0.54, u = (H - 0.64) / 4, rh = u - 0.1;
  ['左前腿视角', '右前腿视角', '左后腿视角', '右后腿视角'].forEach((t, i) => { const y = r0 + i * u, c = y + rh / 2; L.rect(s, xB + 0.2, y, wB - 0.4, rh, { fill: C.white, line: C.orange, text: t, fontSize: F.small, wrap: false, name: '视角' }); L.rect(s, xD, y, wD, rh, { fill: C.light, line: C.main, lw: 1.25, text: '4 维动作', fontSize: F.small, wrap: false, name: '动作' }); go(xB + wB, c, xC, c); go(xC + wC, c, xD, c); });
  L.text(s, [n('同一组参数', { bold: true, color: C.orange, fontSize: 20, breakLine: true }), n('依次计算四条腿')], xC, y0 + 0.42, wC, H - 0.42, { align: 'center', wrap: false, lineSpacingMultiple: 1.2 });
  L.rect(s, xE, y0, wE, H, { fill: C.white, line: C.main, lw: 1.5, name: '机器人框' }); const iw = wE - 0.12; L.pic(s, path.join(P.FIG8, 'a_stand.png'), xE + 0.06, y0 + 0.3, iw, 'Go2-W 轮足机器人');
  L.text(s, [n('Go2-W', { bold: true, color: C.dark, breakLine: true }), n('16 个电机', { fontSize: F.small })], xE, y0 + 1.8, wE, 0.8, { align: 'center', wrap: false }); { const bx = xD + wD + 0.14, cy = (i) => r0 + i * u + rh / 2; [0, 1, 2, 3].forEach((i) => L.line(s, xD + wD, cy(i), bx, cy(i), { color: C.dark, w: 2.25 })); L.line(s, bx, cy(0), bx, cy(3), { color: C.dark, w: 2.25 }); go(bx, (cy(0) + cy(3)) / 2, xE, (cy(0) + cy(3)) / 2); }
  const fy = bot + 0.15, fx = xE + wE / 2, ox = xA + wA / 2; L.line(s, fx, bot, fx, fy, { color: C.dark, w: 2.25 }); L.line(s, ox, fy, fx, fy, { color: C.dark, w: 2.25 }); go(ox, fy, ox, bot);
  // 训练部分
  const ty = 4.92, th = G.y1 - ty, by = ty + 0.5, bh = th - 0.62, m = by + bh / 2, gr = { c: C.gray, f: C.rest };
  L.rect(s, G.x, ty, G.w, th, { line: C.gray, lw: 1.5, dash: true, name: '训练框' }); L.tag(s, '仅训练时使用', G.x, ty, 1.75, 0.36, { fill: C.gray, fontSize: F.small, wrap: false });
  const T = [[0.65, 2.35, '环境参数', '仿真中的真实值'], [3.55, 1.5, '环境编码器', ''], [5.35 + 0.15, 1.45, '价值网络', ''], [7.225, 1.5, 'PPO', '更新参数'], [9.75, 2.93, '奖励函数（11 项）', '速度跟随、姿态、能耗等']];
  T.forEach(([x, w, a, b], i) => box(x, by, w, bh, a, b, i === 4 || i === 0 ? { f: C.light } : gr));
  go(3.0, m, 3.55, m); go(5.05, m, 5.5, m); go(6.95, m, 7.225, m); go(9.75, m, 8.725, m); go(7.975, by, 7.975, bot, { dash: true });
  L.conclude(s, '失效标志进入环境参数，经观测对齐后由共享腿网络输出 16 个电机的动作');
};
