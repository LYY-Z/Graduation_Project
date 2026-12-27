// 第 9 页（重点页）：3.4 观测对齐与腿间参数共享（论文 4.2、4.4 节，图 4-2，式 4-3；与 MASA 的差别见 1.2 节）
module.exports = function (pres, L) {
  const { C, F, G, M, R } = L;
  const s = L.slide({ nav: 2, title: '3.4 观测对齐与腿间参数共享', tag: '创新点 2' });
  const LEG = ['左前', '右前', '左后', '右后'], h1 = 2.56, y0 = G.y0;
  const p = L.panel(s, { x: G.x, y: y0, w: G.w, h: h1, title: '观测对齐：以小腿电机的失效标志为例' });
  const cw = 0.72, ch = 0.47, sep = 0.14, wR = 3.25, xR = p.x, xA = p.x + wR + 0.2, xB = p.x + p.w - 4 * cw - sep - 0.06, xM = xA + 4 * cw, wM = xB - xM;
  const cell = (x, j) => x + j * cw + (x === xB && j ? sep : 0), hy = y0 + 0.39, r0 = hy + 0.62, pitch = 0.58;

  L.text(s, '失效电机', xR, hy, wR, 0.3, { bold: true, color: C.dark, align: 'center' });
  L.text(s, '重排前：失效标志位置不同', xA - 0.1, hy, 4 * cw + 0.2, 0.3, { bold: true, color: C.dark, align: 'center', wrap: false });
  L.text(s, '重排后：失效标志位置相同', xB - 0.1, hy, 4 * cw + sep + 0.16, 0.3, { bold: true, color: C.orange, align: 'center', wrap: false });
  [xA, xB].forEach((x) => [0, 1, 2, 3].forEach((j) => L.text(s, '位置 ' + (j + 1), cell(x, j), hy + 0.31, cw, 0.26, { fontSize: F.small, align: 'center' })));

  // 俯视示意：车头朝上（橙色三角），每条腿由内到外为髋、大腿、小腿、轮
  const robot = (cx, cy, bad) => {
    const d = 0.16, sp = 0.235;
    [0, 1, 2, 3].forEach((g) => {
      const sx = g % 2 ? 1 : -1, y = cy + (g > 1 ? 0.15 : -0.05), f = g === bad;
      L.line(s, cx + sx * 0.18, y, cx + sx * (0.32 + 3 * sp), y, { color: C.gray, w: 2.5, name: '腿' });
      [0, 1, 2, 3].forEach((t) => { const q = f && t === 2, e = q ? 0.23 : d; L.oval(s, cx + sx * (0.32 + t * sp) - e / 2, y - e / 2, e, e, { fill: q ? C.red : t === 3 ? C.dark : C.white, line: q ? C.red : C.dark, lw: 1.25, name: '电机' }); });
    });
    L.rect(s, cx - 0.18, cy - 0.12, 0.36, 0.36, { fill: C.light, line: C.dark, lw: 1.25, name: '机身' });
    s.addShape(R.isosTriangle || 'triangle', { x: cx - 0.18, y: cy - 0.26, w: 0.36, h: 0.15, fill: { color: C.main }, objectName: '车头 ' + bad });
  };
  L.rect(s, xB - 0.04, r0 - 0.04, cw + 0.08, pitch + ch + 0.08, { fill: C.orangePale, line: C.orange, lw: 2.5, name: '同一位置' });
  [[0, [0, 1, 2, 3], '恒等变换'], [3, [3, 2, 1, 0], '左右镜像 + 前后换位']].forEach(([bad, ord, act], i) => {
    const y = r0 + i * pitch, cy = y + ch / 2;
    L.text(s, LEG[bad] + '小腿', xR, cy - 0.16, 1.05, 0.32, { bold: true, color: C.red });
    robot(xR + 2.19, cy, bad);
    [[xA, [0, 1, 2, 3]], [xB, ord]].forEach(([x, o]) => o.forEach((g, j) => { const f = g === bad; L.rect(s, cell(x, j) + 0.03, y, cw - 0.06, ch, { fill: f ? C.red : C.white, line: f ? C.red : C.gray, lw: 1.25, text: LEG[g], fontSize: 18, bold: f, color: f ? C.white : C.ink, name: '标志格' }); }));
    L.block(s, xM + wM / 2, cy + 0.13, { len: wM - 0.3, th: 0.22 });
    L.text(s, act, xM, cy - 0.27, wM, 0.28, { bold: true, color: C.dark, align: 'center', wrap: false });
  });
  const cy2 = y0 + h1 - 0.36;
  s.addShape(R.isosTriangle || 'triangle', { x: xR + 1.72, y: cy2 + 0.08, w: 0.26, h: 0.13, fill: { color: C.main }, objectName: '图例车头' }); L.text(s, '：车头方向', xR + 2.0, cy2, 1.2, 0.3, { fontSize: F.small });
  L.text(s, '关节角、关节速度、上一步动作同步重排', xA, cy2, p.x + p.w - xA, 0.3, { fontSize: F.small, align: 'center' });

  // ── 各腿的视角变换与腿网络 ──
  const yb = y0 + h1 + G.vgap, hb = G.y1 - yb, ty = yb + G.labelH + 0.1, th = G.y1 - 0.1 - ty, x0 = G.x + G.pad;
  L.panel(s, { x: G.x, y: yb, w: G.w, h: hb, title: '各腿的视角变换与腿网络' });
  const mi = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), n = (t) => ({ text: t, options: {} });
  L.table(s, [[{ text: [n('腿 '), mi('i')] }, { text: [n('视角变换 '), mi('T'), mi('i', { subscript: true })] }, { text: [n('前后腿标志位 '), mi('b'), mi('i', { subscript: true })] }],
    ...[['恒等 ', 'I', '0'], ['左右镜像 ', 'M', '0'], ['前后换位 ', 'P', '1'], ['复合 ', 'PM', '1']].map(([a, m, b], i) => [{ text: LEG[i], options: { bold: true } }, { text: [n(a), mi(m)] }, b])],
  { x: x0, y: ty, w: 4.0, colW: [0.7, 1.5, 1.8], rowH: Array(5).fill(th / 5), fontSize: F.small });
  const gp = 0.44, bx = x0 + 4.0 + gp, bw = 3.5, ox = bx + bw + gp, ow = G.x + G.w - G.pad - ox, my = ty + th / 2;
  L.block(s, bx - gp / 2, my, { len: 0.32, th: 0.34 });
  L.rect(s, bx, ty, bw, th, { fill: C.orange, name: '腿网络' }); L.text(s, '同一腿网络 × 4', bx, my - 0.5, bw, 0.4, { fontSize: 22, color: C.white, bold: true, align: 'center' });
  const T = M.sub('T', 'i'), Ri = M.ss('R', 'i', M.t('−1'));
  L.formula(s, [M.sup('μ', [M.t('('), M.v('i'), M.t(')')]), M.t(' = '), Ri, M.t(' '), M.sub('ℓ', 'θ'), M.t('('), T, M.v('o'), M.t(', '), T, M.hat('c'), M.t(', '), M.sub('b', 'i'), M.t(')')], bx, my, bw, 0.46, { fontSize: 20, color: C.white });
  L.rect(s, ox - gp + 0.2, ty, ow + gp - 0.2, th, { fill: C.pale, name: '要点底' });
  [['前后腿差异', '前后换位 + 前后腿标志位'], ['与 MASA 的差别', '失效标志与观测同步重排']].forEach(([a, b], i) => L.text(s, [{ text: a, options: { bold: true, color: C.dark, breakLine: true } }, { text: b, options: {} }], ox, ty + 0.03 + i * (th - 0.06) / 2, ow, (th - 0.06) / 2, { wrap: false }));
  L.conclude(s, '对齐后同类失效的输入位置相同，四条腿的样本更新同一组参数');
};
