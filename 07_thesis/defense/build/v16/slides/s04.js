// 第 4 页：2.1 基础框架 GRAM 的完整架构（论文 2.4 节；GRAM 原文 RA-L 2026 图 2、图 3，式 4、5、9）
module.exports = function (pres, L) {
  const { C, F, G, M } = L, v = M.v, m = M.t;
  const s = L.slide({ nav: 1, title: '2.1 基础框架：GRAM' });
  const n = (t, o) => ({ text: t, options: { ...o } }), B = (t, o) => n(t, { bold: true, color: C.dark, ...o });
  L.tag(s, '全称', G.x, G.y0, 1.0, 0.44, { fill: C.dark }); L.rect(s, G.x + 1, G.y0, G.w - 1, 0.44, { fill: C.pale, name: '全称底' });
  L.text(s, 'Generalization in Deep RL with a Robust Adaptation Module（Queeney 等，IEEE RA-L 2026）', G.x + 1.2, G.y0, G.w - 1.3, 0.44, { wrap: false });
  const h = 0.74, R = [2.2, 3.12, 4.04], mid = R.map((y) => y + h / 2), xA = G.x, wA = 3.0, xB = 4.05, wB = 1.65, xC = 6.15, wC = 1.5, xP = 9.2, wP = 1.5, xR = 11.35, wR = G.x + G.w - xR, bot = R[2] + h;
  const box = (x, y, w, hh, a, b, o = {}) => L.rect(s, x, y, w, hh, { fill: o.f || C.white, line: o.c || C.main, lw: 1.5, name: '框', wrap: false, text: [n(a, { bold: true, color: o.t || C.dark, breakLine: !!b }), ...(b ? [n(b, { fontSize: F.small, color: o.t || C.ink })] : [])] });
  const go = (x1, y, x2, o = {}) => L.line(s, x1, y, x2, y, { color: C.dark, w: 2.25, head: true, ...o });
  const no = (t, x, y, c) => L.oval(s, x - 0.17, y - 0.17, 0.34, 0.34, { fill: c, color: C.white, bold: true, fontSize: F.small, text: t, name: '序号' });
  box(xA, R[0], wA, h, '环境参数 c（26 维）', '摩擦、质量、电机强度、零偏', { f: C.light }); box(xA, R[1], wA, h, '历史观测 h', '过去一段时间的观测'); box(xA, R[2], wA, h, '当前观测 o', '机身姿态、关节状态');
  box(xB, R[0], wB, h, '环境编码器', '', { f: C.light }); box(xB, R[1], wB, h, '历史编码器', '', { c: C.gray, f: C.rest }); box(xC, R[1], wC, h, '鲁棒融合', '', { c: C.gray, f: C.rest });
  box(xP, R[0], wP, bot - R[0], '策略网络', 'PPO 训练', { f: C.main, t: C.white }); box(xR, R[0], wR, bot - R[0], '四足 Go2', '12 个电机');
  go(xA + wA, mid[0], xB); go(xB + wB, mid[0], xP); go(xA + wA, mid[1], xB); go(xB + wB, mid[1], xC); go(xC + wC, mid[1], xP); go(xA + wA, mid[2], xP); go(xP + wP, (R[0] + bot) / 2, xR);
  const lab = (t, x, w, y, c) => L.text(s, t, x, y - 0.33, w, 0.3, { fontSize: F.small, bold: true, color: c || C.main, align: 'center', wrap: false });
  lab('训练时：隐变量 z', xB + wB, xP - xB - wB, mid[0]); lab('部署时：估计', xC + wC, xP - xC - wC, mid[1], C.sub); lab('动作', xP + wP, xR - xP - wP, (R[0] + bot) / 2);
  no('1', xB, R[0], C.main); no('2', xB, R[1], C.gray); no('3', xC, R[1], C.gray);
  const fy = bot + 0.16, fx = xR + wR / 2, ox = xA + wA / 2; L.line(s, fx, bot, fx, fy, { color: C.dark, w: 2.25 }); L.line(s, ox, fy, fx, fy, { color: C.dark, w: 2.25 }); L.line(s, ox, fy, ox, bot, { color: C.dark, w: 2.25, head: true });
  const y = fy + 0.16, g = 0.2, u = (G.w - 2 * g) / 3, ch = G.y1 - y;
  [['1  环境编码', '本文基础', '将环境参数压缩为隐变量', C.main], ['2  历史编码', '本文未采用', '部署时由历史观测估计隐变量', C.gray], ['3  鲁棒融合', '本文未采用', '估计不可靠时转为保守行为', C.gray]].forEach(([a, t, d, c], i) => {
    const x = G.x + i * (u + g); L.rect(s, x, y, u, ch, { fill: C.pale, line: c, lw: 1.25, name: '说明底' }); L.text(s, a, x + 0.15, y + 0.08, 2, 0.34, { bold: true, color: i ? C.sub : C.main, wrap: false }); L.tag(s, t, x + u - 1.3, y, 1.3, 0.34, { fill: c, fontSize: F.small, wrap: false });
    L.text(s, d, x + 0.15, y + 0.42, u - 0.3, 0.34, { wrap: false }); L.formula(s, [[v('z'), m(' = enc('), v('c'), m(')')], [M.hat('z'), m(' = '), v('φ'), m('('), v('h'), m(')')], [v('z'), m(' = (1 − '), v('α'), m(') '), M.sub('z', m('rob')), m(' + '), v('α'), M.hat('z')]][i], x + 0.15, y + 0.76, u - 0.3, ch - 0.8, { align: 'left' });
  });
  L.conclude(s, 'GRAM 将环境参数作为策略的条件输入，使同一策略适应不同环境');
};
