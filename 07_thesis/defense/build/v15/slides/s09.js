// 第 9 页：3.4 腿间参数共享策略网络（论文 4.3.1、4.4 节，式 4-1、4-3）。只比较改进前后；对称网络放到实验设置页
module.exports = function (pres, L) {
  const { C, F, G, M } = L, v = M.v, m = M.t, ch = M.hat('c'), Ti = M.sub('T', 'i');
  const s = L.slide({ nav: 2, title: '3.4 腿间参数共享策略网络', tag: '工作 3 · 创新点 1' });
  const mi = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), sb = (t) => mi(t, { subscript: true }), n = (t, o) => ({ text: t, options: { ...o } });
  const H = G.y1 - G.y0, wA = 4.25, gp = 0.62, xb = G.x + wA + gp, wB = G.x + G.w - xb, y0 = G.y0, hh = 0.44;
  const go = (x, y1, y2, c) => L.line(s, x, y1 + 0.03, x, y2 - 0.03, { color: c || C.dark, w: 2, head: true });
  const R = [y0 + 0.58, y0 + 1.36, y0 + 2.62], rh = [0.5, 0.98, 0.5], ey = y0 + 3.3;
  [[G.x, wA, '改进前：GRAM 整机网络', C.gray, 1], [xb, wB, '改进后：共享网络', C.orange, 2.25]].forEach(([x, w, t, c, lw]) => { L.rect(s, x, y0, w, H, { line: c, lw, name: '版块框' }); L.tag(s, t, x, y0, w, hh, { fill: c, fontSize: 20 }); });
  L.block(s, G.x + wA + gp / 2, y0 + H / 2, { len: 0.44, th: 0.5, color: C.orange });

  // 改进前
  const ax = G.x + 0.2, aw = wA - 0.4, am = G.x + wA / 2, bx = (x, y, w, h, t, c, f, o = {}) => L.rect(s, x, y, w, h, { fill: f, line: c, lw: 1.5, wrap: false, name: '框', text: t, ...o });
  bx(ax, R[0], aw, rh[0], '整机观测与环境参数', C.gray, C.white); bx(ax, R[1], aw, rh[1], [n('一个整机网络', { bold: true, fontSize: 22, breakLine: true }), n('同时控制 16 个电机')], C.gray, C.pale); bx(ax, R[2], aw, rh[2], '16 维动作', C.gray, C.white);
  go(am, R[0] + rh[0], R[1]); go(am, R[1] + rh[1], R[2]);
  L.formula(s, [v('μ'), m(' = '), M.sub('f', 'θ'), m('('), v('o'), m(', enc('), ch, m('))')], ax, ey + 0.06, aw, 0.5, { fontSize: 22 });
  L.text(s, [n('同类失效发生在不同腿上时，', { breakLine: true }), n('需要分别学习')], ax, ey + 0.66, aw, y0 + H - ey - 0.74, { bold: true, color: C.dark, align: 'center', wrap: false });

  // 改进后
  const px = xb + 0.2, pw = wB - 0.4, g = 0.14, u = (pw - 3 * g) / 4;
  ['左前腿视角', '右前腿视角', '左后腿视角', '右后腿视角'].forEach((t, i) => { const x = px + i * (u + g), c = x + u / 2; bx(x, R[0], u, rh[0], t, C.orange, C.white); go(c, R[0] + rh[0], R[1]); go(c, R[1] + rh[1], R[2]); bx(x, R[2], u, rh[2], '4 维动作', C.orange, C.white); });
  bx(px, R[1], pw, rh[1], [n('同一个腿网络，依次计算四条腿', { bold: true, fontSize: 22, color: C.orange, breakLine: true }), n('失效标志需按腿重排，故直接读取环境参数，不经编码器')], C.orange, C.orangePale);
  const fw = 3.45; L.formula(s, [M.sup('μ', [m('('), v('i'), m(')')]), m(' = '), M.ss('R', 'i', m('−1')), M.sub('ℓ', 'θ'), m('('), Ti, v('o'), m(', '), Ti, ch, m(', '), M.sub('b', 'i'), m(')')], px, ey + 0.08, fw, y0 + H - ey - 0.16, { fontSize: 22 });
  L.text(s, [mi('ℓ'), sb('θ'), n('：四条腿共用的腿网络', { breakLine: true }), mi('T'), sb('i'), n('：第 '), mi('i'), n(' 条腿的视角变换', { breakLine: true }), mi('b'), sb('i'), n('：前后腿标志位', { breakLine: true }), mi('c\u0302'), n('：部署时的环境参数', { breakLine: true }), mi('R'), sb('i'), n('：动作符号变换')], px + fw + 0.2, ey + 0.06, pw - fw - 0.2, y0 + H - ey - 0.12, { fontSize: F.small, wrap: false });
  L.conclude(s, '四条腿共用一组参数，参数量与原网络相近（20.8 万与 20.5 万）');
};
