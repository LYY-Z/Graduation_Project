// 第 4 页：2.1 基础框架 GRAM（论文 2.4 节；GRAM 原文 RA-L 2026）。只介绍它是什么、怎么工作、为什么选用；不足放在下一页
module.exports = function (pres, L) {
  const { C, F, G, M } = L, v = M.v, m = M.t;
  const s = L.slide({ nav: 1, title: '2.1 基础框架：GRAM' });
  const B = (t, o) => ({ text: t, options: { bold: true, color: C.dark, ...o } }), n = (t, o) => ({ text: t, options: { ...o } });
  const h0 = 0.62, y1 = G.y0 + h0 + G.vgap, h1 = G.y1 - y1, wA = 8.35;
  L.tag(s, '框架简介', G.x, G.y0, 1.5, h0, { fill: C.dark, fontSize: 20 });
  L.rect(s, G.x + 1.5, G.y0, G.w - 1.5, h0, { fill: C.pale, name: '简介底' });
  L.text(s, [B('GRAM'), n('：四足机器人自适应运动控制的强化学习框架（Queeney 等，RA-L 2026）')], G.x + 1.72, G.y0, G.w - 1.8, h0, { fontSize: 20, wrap: false });

  // ── 工作原理 ──
  const p = L.panel(s, { x: G.x, y: y1, w: wA, h: h1, title: '工作原理（本文采用部分）' }), bh = 0.86, r1 = p.y + 0.1, r2 = r1 + 1.42, w = [2.45, 1.0, 1.25, 1.15], gs = [0.45, 1.0, p.w - 7.3];
  const X = [p.x]; w.forEach((q, i) => X.push(X[i] + q + (gs[i] || 0)));
  const box = (x, y, bw, h, a, b, o = {}) => L.rect(s, x, y, bw, h, { fill: o.f || C.white, line: o.c || C.main, lw: o.lw || 1.5, name: '框', wrap: false, text: [{ text: a, options: { bold: true, color: o.t || C.dark, breakLine: !!b } }, ...(b ? [{ text: b, options: { fontSize: F.small, color: o.t || C.ink } }] : [])] });
  const go = (x1, y3, x2, y4) => L.line(s, x1, y3, x2, y4, { color: C.dark, w: 2.25, head: true });
  box(X[0], r1, w[0], bh, '环境参数 c', '质量、摩擦、电机强度', { f: C.light });
  box(X[1], r1, w[1], bh, '编码器', '', { f: C.light });
  box(X[0], r2, w[0], bh, '观测 o', '机身姿态、关节状态');
  const nh = r2 + bh - r1; box(X[2], r1, w[2], nh, '策略网络', '', { f: C.main, c: C.main, t: C.white }); box(X[3], r1, w[3], nh, '机器人', '');
  go(X[0] + w[0], r1 + bh / 2, X[1], r1 + bh / 2); go(X[1] + w[1], r1 + bh / 2, X[2], r1 + bh / 2); go(X[0] + w[0], r2 + bh / 2, X[2], r2 + bh / 2); go(X[2] + w[2], r1 + nh / 2, X[3], r1 + nh / 2);
  L.text(s, '隐变量 z', X[1] + w[1], r1 + bh / 2 - 0.36, gs[1], 0.3, { fontSize: F.small, bold: true, color: C.main, align: 'center', wrap: false });
  L.text(s, '动作', X[2] + w[2], r1 + nh / 2 - 0.36, gs[2], 0.3, { fontSize: F.small, bold: true, color: C.main, align: 'center', wrap: false });
  // 反馈
  const fy = r2 + bh + 0.24, fx = X[3] + w[3] / 2, ox = X[0] + w[0] / 2; L.line(s, fx, r2 + bh, fx, fy, { color: C.dark, w: 2.25 }); L.line(s, ox, fy, fx, fy, { color: C.dark, w: 2.25 }); L.line(s, ox, fy, ox, r2 + bh, { color: C.dark, w: 2.25, head: true });
  const ey = fy + 0.14, eh = p.y + p.h - ey; L.rect(s, p.x, ey, p.w, eh, { fill: C.pale, name: '公式底' });
  L.formula(s, [v('z'), m(' = enc('), v('c'), m(')')], p.x + 0.9, ey, 2.4, eh, { fontSize: 20 }); L.formula(s, [v('a'), m(' ~ '), v('π'), m('( · | '), v('o'), m(', '), v('z'), m(')')], p.x + 4.3, ey, 2.8, eh, { fontSize: 20 });

  // ── 选用理由 ──
  const q = L.panel(s, { x: G.x + wA + G.gap, y: y1, w: G.w - wA - G.gap, h: h1, title: '选用理由' }), k = 3, gg = 0.14, ch = (q.h - 2 * gg) / k;
  [['同一策略适应变化', '无需切换控制器'], ['电机强度作为输入', '可用于表示电机失效'], ['有实机验证基础', '在四足机器人 Go2 上验证']].forEach(([a, b], i) => { const y = q.y + i * (ch + gg); L.rect(s, q.x, y, q.w, ch, { fill: C.pale, name: '理由底' }); L.rect(s, q.x, y, 0.07, ch, { fill: C.main, name: '理由边' }); L.text(s, [B(a, { color: C.main, breakLine: true }), n(b)], q.x + 0.22, y, q.w - 0.26, ch, { wrap: false, lineSpacingMultiple: 1.1 }); });
  L.conclude(s, 'GRAM 使同一策略适应环境参数的变化，本文以其为基础框架');
};
