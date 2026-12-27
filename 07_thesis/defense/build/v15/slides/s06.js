// 第 6 页：3.1 Go2-W 平台适配（论文 3.1、4.6、4.7 节）。左：平台差异；右：各部分的调整与原因；下：训练设置
const path = require('path');
module.exports = function (pres, L) {
  const { C, F, G, P } = L;
  const s = L.slide({ nav: 2, title: '3.1 Go2-W 平台适配', tag: '工作 1' });
  const B = (t, o) => ({ text: t, options: { bold: true, color: C.dark, ...o } }), n = (t, o) => ({ text: t, options: { ...o } });
  const hB = 0.72, h = G.y1 - G.y0 - hB - G.vgap, wA = 3.7;
  const p = L.panel(s, { x: G.x, y: G.y0, w: wA, h, title: '平台差异' }), iw = 2.0, ih = iw * 1126 / 1400;
  L.pic(s, path.join(P.FIG8, 'a_stand.png'), p.x + (p.w - iw) / 2, p.y, iw, 'Go2-W 轮足机器人');
  const ry = p.y + ih + 0.12, rh = (p.y + p.h - ry - 0.12) / 2;
  [['四足 Go2', '12', '个腿关节电机', C.gray], ['轮足 Go2-W', '16', '个，增加 4 个轮电机', C.main]].forEach(([a, k, b, c], i) => L.rect(s, p.x, ry + i * (rh + 0.12), p.w, rh, { fill: C.pale, line: c, lw: 1.25, wrap: false, name: '平台', text: [B(a, { color: i ? C.main : C.ink, breakLine: true }), B(k, { fontSize: 20, color: i ? C.main : C.ink }), n(' ' + b)] }));

  const q = L.panel(s, { x: G.x + wA + G.gap, y: G.y0, w: G.w - wA - G.gap, h, title: '框架各部分的调整' });
  const two = (a, b) => ({ text: b ? [{ text: a, options: { breakLine: true } }, { text: b, options: {} }] : a, options: { align: 'left' } });
  L.table(s, [['组成', '调整内容', '调整原因'], ...[
    ['动作（16 维）', two('保留 12 个腿关节目标角，', '增加 4 个轮目标转速'), two('轮电机只作速度控制')],
    ['观测（53 维）', two('增加轮速度，去除轮关节角'), two('轮关节角随滚动无界增长')],
    ['环境参数（30 维）', two('电机强度由 12 维增至 16 维'), two('覆盖 4 个轮电机')],
    ['奖励函数（11 项）', two('去除足端腾空项等四项调整'), two('轮足机器人无足端腾空需求')],
  ].map((r) => [{ text: r[0], options: { bold: true, color: C.dark } }, r[1], r[2]])], { x: q.x, y: q.y, w: q.w, colW: [1.95, 3.25, q.w - 5.2], rowH: [0.42, ...[1.2, 0.9, 0.9, 1.2].map((k) => (q.h - 0.42) * k / 4.2)], fontSize: F.small });

  const y = G.y1 - hB; L.tag(s, '训练设置', G.x, y, 1.5, hB, { fill: C.dark, fontSize: 20 }); L.rect(s, G.x + 1.5, y, G.w - 1.5, hB, { fill: C.pale, name: '训练底' });
  const u = (G.w - 1.5) / 3; [['算法：', '近端策略优化（PPO）'], ['仿真：', 'Isaac Lab，4096 个并行环境'], ['控制频率：', '50 Hz']].forEach(([a, b], i) => L.text(s, [B(a), n(b)], G.x + 1.5 + [0.2, 3.65, 8.35][i], y, [3.4, 4.6, 2.5][i], hB, { wrap: false }));
  L.conclude(s, '适配后的框架可用于 16 电机轮足机器人的行驶控制训练');
};
