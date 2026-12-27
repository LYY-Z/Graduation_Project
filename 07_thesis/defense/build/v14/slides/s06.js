// 第 6 页：3.1 技术基础与系统框架（左：论文图 4-3；右：论文式 2-5、2.4 节与式 4-1、2.3 节与表 3-1，均为已有方法）
module.exports = function (pres, L) {
  const { C, F, G, M } = L;
  const s = L.slide({ nav: 2, title: '3.1 技术基础与系统框架' });
  const h = G.y1 - G.y0, wB = 5.1, a = { x: G.x, y: G.y0, w: G.w - wB - G.gap, h }, b = { x: G.x + G.w - wB, y: G.y0, w: wB, h };
  const p = L.panel(s, { ...a, title: '系统框图' });

  // 三列三行等大的框：左列为失效标志，中列为控制回路，右列为仿真、评测与训练
  const ch = 0.3, gx = 0.58, bw = (a.w - 2 * ch - 2 * gx) / 3, bh = 0.82, top = p.y + 0.02, gy = (p.h - 0.46 - 3 * bh) / 2;
  const X = [0, 1, 2].map((i) => a.x + ch + i * (bw + gx)), Y = [0, 1, 2].map((i) => top + i * (bh + gy)), mid = (i) => Y[i] + bh / 2;
  const box = (t, c, r, o = {}) => { L.rect(s, X[c], Y[r], bw, bh, { fill: C.white, line: C.dark, lw: 1.5, name: '框', ...o }); L.text(s, t.map((q, i) => ({ text: q, options: { breakLine: i < t.length - 1, bold: !/^（/.test(q) } })), X[c], Y[r], bw, bh, { align: 'center', color: o.tc || C.ink, wrap: false }); };
  const go = (v, o = {}) => v.slice(1).forEach((q, i) => L.line(s, v[i][0], v[i][1], q[0], q[1], { color: C.dark, w: 2, head: i === v.length - 2, ...o }));
  const lab = (t, x, y, w, o = {}) => L.text(s, t, x, y, w, 0.28, { fontSize: F.small, align: 'center', wrap: false, ...o });
  const RD = { color: C.red, w: 2.25 }, TR = { color: C.gray, w: 2, dash: true };
  box(['失效注入'], 0, 0, { line: C.red, tc: C.red }); box(['检测器'], 0, 1, { line: C.red, tc: C.red }); box(['部署条件向量', '（ĉ，30 维）'], 0, 2);
  box(['机器人', '与执行器'], 1, 0); box(['策略网络', '（50 Hz）'], 1, 2, { fill: C.orange, line: C.orange, tc: C.white });
  box(['Isaac Lab', '（200 Hz）'], 2, 0); box(['评测'], 2, 1); box(['PPO 训练'], 2, 2, { line: C.gray, dash: true });

  const m1 = X[1] + 0.26, m2 = X[1] + 0.72, m3 = X[1] + bw - 0.34, g1 = Y[0] + bh + gy / 2;
  go([[X[0] + bw, mid(0)], [X[1], mid(0)]], RD);                                                             // 失效注入 → 机器人
  go([[X[0], mid(0)], [X[0] - 0.18, mid(0)], [X[0] - 0.18, mid(2)], [X[0], mid(2)]], RD);                      // 失效标志：直接给定
  go([[m1, Y[0] + bh], [m1, mid(1)], [X[0] + bw, mid(1)]]);                                                   // 机器人 → 检测器
  const xd = X[0] + 0.22, src = (a, b, x, r) => L.text(s, [{ text: a, options: { bold: true, breakLine: true } }, { text: b, options: {} }], x, Y[r] + bh, 1.5, gy, { fontSize: F.small, color: C.red, wrap: false });
  go([[xd, Y[1] + bh], [xd, Y[2]]], RD); src('直接给定', '（主要实验）', X[0] - 0.04, 0); src('在线检测', '（验证实验）', xd + 0.1, 1);
  go([[X[0] + bw, mid(2)], [X[1], mid(2)]]);
  go([[m2, Y[2]], [m2, Y[0] + bh]]); go([[X[2] + 0.3, Y[0] + bh], [X[2] + 0.3, g1], [m3, g1], [m3, Y[2]]]);
  const two = (t, d, x) => L.text(s, [{ text: t, options: { breakLine: true } }, { text: d, options: {} }], x, mid(1) + 0.02, 0.62, 0.56, { fontSize: F.small, align: 'left', wrap: false });
  two('动作', '16 维', m2 + 0.08); two('观测', '53 维', m3 + 0.08);
  go([[X[1] + bw, mid(0) - 0.09], [X[2], mid(0) - 0.09]]); go([[X[2], mid(0) + 0.09], [X[1] + bw, mid(0) + 0.09]]); lab('力矩', X[1] + bw, mid(0) - 0.39, gx); lab('状态', X[1] + bw, mid(0) + 0.12, gx);
  go([[X[2] + bw / 2, Y[0] + bh], [X[2] + bw / 2, Y[1]]]);
  go([[X[2] + bw, mid(0)], [X[2] + bw + 0.18, mid(0)], [X[2] + bw + 0.18, mid(2)], [X[2] + bw, mid(2)]], TR); go([[X[2], mid(2)], [X[1] + bw, mid(2)]], TR);
  const ly = p.y + p.h - 0.1;
  [['在线控制', 0.75, {}], ['失效相关', 2.85, RD], ['仅训练', 4.95, TR]].forEach(([t, x, o]) => { go([[a.x + x, ly], [a.x + x + 0.55, ly]], o); lab(t, a.x + x + 0.65, ly - 0.14, 1.2, { align: 'left' }); });

  // ── 技术基础（已有方法）──
  const q = L.panel(s, { ...b, title: '技术基础' }), g = 0.12, lh = 0.345, pad = 0.08, v = M.v, m = M.t, At = M.sub(M.hat('A'), 't'), rho = M.sub('ρ', 't');
  const mt = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), n = (t) => ({ text: t, options: {} }), sb = (t) => mt(t, { subscript: true });
  // 前两块为标题加三行，第三块为标题加一行；数组元素为公式，{ r } 为文字
  const B = [['训练算法：近端策略优化（PPO）', [M.sup('L', m('CLIP')), m('('), v('θ'), m(')')], [m('= '), M.sub(m('𝔼'), 't'), m('[min('), rho, At, m(', clip('), rho, m(', 1−'), v('ε'), m(', 1+'), v('ε'), m(')'), At, m(')]')], { r: [mt('ρ'), sb('t'), n('：新旧策略概率比；'), mt('A\u0302'), sb('t'), n('：优势估计')] }],
    ['训练框架：GRAM（采用其适应分支）', [v('z'), m(' = enc('), v('c'), m('),\u2003'), M.sub('a', 't'), m(' ~ '), M.sub('π', 'θ'), m('(·\u2009|\u2009'), M.sub('o', 't'), m(', '), v('z'), m(')')], { r: [n('本文：失效标志写入部署条件向量 '), mt('c\u0302'), n('，')] }, { r: [n('其余分量取标称值；共享网络直接读取 '), mt('c\u0302')] }],
    ['仿真平台：Isaac Lab', { r: [n('4096 个并行环境')] }]];
  const free = q.h - 2 * g - 10 * lh - 6 * pad; let y = q.y;
  B.forEach(([t, ...d]) => {
    const hb = (d.length + 1) * lh + 2 * pad + free / 3, y0 = y + pad + free / 6, tx = q.x + 0.2, tw = q.w - 0.22;
    L.rect(s, q.x, y, q.w, hb, { fill: C.pale, name: '说明底' }); L.rect(s, q.x, y, 0.07, hb, { fill: C.main, name: '说明边' });
    L.text(s, t, tx, y0, tw, lh, { bold: true, color: C.dark, wrap: false });
    d.forEach((e, j) => (e.r ? L.text(s, e.r, tx, y0 + (j + 1) * lh, tw, lh, { fontSize: F.small, wrap: false }) : L.formula(s, e, tx, y0 + (j + 1) * lh, tw, lh, { fontSize: 18, align: 'left' })));
    y += hb + g;
  });
  L.conclude(s, '以 PPO 在 Isaac Lab 并行仿真中训练，策略依据观测与部署条件向量在线输出动作');
};
