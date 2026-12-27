// 第 9 页（重点页）：3.4 观测对齐与腿间参数共享（论文 4.2、4.4 节，图 4-2，表 4-1；与 MASA 的差别见 1.2 节）
module.exports = function (pres, L) {
  const { C, F, G, R } = L;
  const s = L.slide({ nav: 2, title: '3.4 观测对齐', tag: '创新点 2' });
  const LEG = ['左前', '右前', '左后', '右后'], h1 = 2.56, y0 = G.y0;
  const p = L.panel(s, { x: G.x, y: y0, w: G.w, h: h1, title: '观测对齐：以小腿电机的失效标志为例' });
  const cw = 0.64, ch = 0.47, sep = 0.14, wR = 3.05, xR = p.x, xA = p.x + wR + 0.2, xB = p.x + p.w - 4 * cw - sep - 0.06, xM = xA + 4 * cw, wM = xB - xM;
  const cell = (x, j) => x + j * cw + (x === xB && j ? sep : 0), hy = y0 + 0.39, r0 = hy + 0.62, pitch = 0.58;

  L.text(s, '失效电机', xR, hy, wR, 0.3, { bold: true, color: C.dark, align: 'center' });
  L.text(s, '重排前：失效标志位置不同', xA - 0.1, hy, 4 * cw + 0.2, 0.3, { bold: true, color: C.dark, align: 'center', wrap: false });
  L.text(s, '重排后：本腿视角下失效标志位置相同', xB - 1.8, hy, 4 * cw + sep + 1.83, 0.3, { bold: true, color: C.orange, align: 'right', wrap: false });
  [xA, xB].forEach((x) => [0, 1, 2, 3].forEach((j) => L.text(s, '位置' + (j + 1), cell(x, j), hy + 0.31, cw, 0.26, { fontSize: F.small, align: 'center' })));

  // 俯视示意：车头朝上（橙色三角），每条腿由内到外为髋、大腿、小腿、轮
  const robot = (cx, cy, bad) => {
    const d = 0.16, sp = 0.22;
    [0, 1, 2, 3].forEach((g) => {
      const sx = g % 2 ? 1 : -1, y = cy + (g > 1 ? 0.15 : -0.05), f = g === bad;
      L.line(s, cx + sx * 0.18, y, cx + sx * (0.32 + 3 * sp), y, { color: C.gray, w: 2.5, name: '腿' });
      [0, 1, 2, 3].forEach((t) => { const q = f && t === 2, e = q ? 0.23 : d; L.oval(s, cx + sx * (0.32 + t * sp) - e / 2, y - e / 2, e, e, { fill: q ? C.red : t === 3 ? C.dark : C.white, line: q ? C.red : C.dark, lw: 1.25, name: '电机' }); });
    });
    L.rect(s, cx - 0.18, cy - 0.12, 0.36, 0.36, { fill: C.light, line: C.dark, lw: 1.25, name: '机身' });
    s.addShape(R.isosTriangle || 'triangle', { x: cx - 0.18, y: cy - 0.26, w: 0.36, h: 0.15, fill: { color: C.main }, objectName: '车头 ' + bad });
  };
  L.rect(s, xB - 0.04, r0 - 0.04, cw + 0.08, pitch + ch + 0.08, { fill: C.orangePale, line: C.orange, lw: 2.5, name: '同一位置' });
  [[0, [0, 1, 2, 3], '左前腿视角：恒等变换'], [3, [3, 2, 1, 0], '右后腿视角：左右镜像 + 前后换位']].forEach(([bad, ord, act], i) => {
    const y = r0 + i * pitch, cy = y + ch / 2;
    L.text(s, LEG[bad] + '小腿', xR, cy - 0.16, 1.05, 0.32, { bold: true, color: C.red });
    robot(xR + 2.15, cy, bad);
    [[xA, [0, 1, 2, 3]], [xB, ord]].forEach(([x, o]) => o.forEach((g, j) => { const f = g === bad; L.rect(s, cell(x, j) + 0.03, y, cw - 0.06, ch, { fill: f ? C.red : C.white, line: f ? C.red : C.gray, lw: 1.25, text: LEG[g], fontSize: 18, bold: f, color: f ? C.white : C.ink, name: '标志格' }); }));
    L.block(s, xM + wM / 2, cy + 0.13, { len: wM - 0.3, th: 0.22 });
    L.text(s, act, xM - 0.03, cy - 0.27, wM, 0.28, { fontSize: F.small, bold: true, color: C.dark, align: 'center', wrap: false });
  });
  const cy2 = y0 + h1 - 0.36;
  s.addShape(R.isosTriangle || 'triangle', { x: xR, y: cy2 + 0.08, w: 0.26, h: 0.13, fill: { color: C.main }, objectName: '图例车头' }); L.text(s, '：车头方向', xR + 0.28, cy2, 1.2, 0.3, { fontSize: F.small });
  L.text(s, '由内到外：髋、大腿、小腿、轮', xR + 1.55, cy2, 3, 0.3, { fontSize: F.small, wrap: false });
  L.text(s, '关节角、关节速度、上一步动作同步重排；镜像时髋关节量取反', xR + 4.9, cy2, p.w - 4.93, 0.3, { fontSize: F.small, align: 'right', wrap: false });

  // ── 各腿的视角变换与腿网络 ──
  const yb = y0 + h1 + G.vgap, hb = G.y1 - yb, ty = yb + G.labelH + 0.1, th = G.y1 - 0.1 - ty, x0 = G.x + G.pad;
  L.panel(s, { x: G.x, y: yb, w: G.w, h: hb, title: '各腿的视角变换与腿网络' });
  const mi = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), n = (t) => ({ text: t, options: {} });
  L.table(s, [[{ text: [n('腿 '), mi('i')] }, { text: [n('视角变换 '), mi('T'), mi('i', { subscript: true })] }, { text: [n('前后腿标志位 '), mi('b'), mi('i', { subscript: true })] }],
    ...[['恒等 ', 'I', '0'], ['左右镜像 ', 'M', '0'], ['前后换位 ', 'P', '1'], ['复合 ', 'PM', '1']].map(([a, m, b], i) => [{ text: LEG[i], options: { bold: true } }, { text: [n(a), mi(m)] }, b])],
  { x: x0, y: ty, w: 3.8, colW: [0.65, 1.4, 1.75], rowH: Array(5).fill(th / 5), fontSize: F.small });
  // 腿网络输入的组成（论文表 4-1）：橙色标题 + 三行
  const gp = 0.42, bx = x0 + 3.8 + gp, bw = 4.65, ox = bx + bw + 0.16, ow = G.x + G.w - G.pad - ox, my = ty + th / 2, hh = 0.38, lh = (th - hh - 0.06) / 4;
  L.block(s, bx - gp / 2, my, { len: 0.32, th: 0.34 });
  L.rect(s, bx, ty, bw, th, { line: C.orange, lw: 1.5, name: '输入框' }); L.tag(s, '腿网络输入 84 维', bx, ty, bw, hh, { fill: C.orange });
  [['全局量 11 维', ['角速度、重力投影、速度指令、', '质量、摩擦'], 0, 2], ['分腿量 72 维', ['按视角重排'], 2, 1], ['前后腿标志位 1 维', [], 3, 1]].forEach(([a, b, k, n]) => {
    const y = ty + hh + 0.03 + k * lh; L.text(s, a, bx + 0.12, y, b.length ? 1.3 : 2.2, n > 1 ? lh * n : lh, { fontSize: F.small, bold: true, color: C.dark, wrap: false });
    if (b.length) L.text(s, b.map((t, i) => ({ text: t, options: { breakLine: i < b.length - 1 } })), bx + 1.48, y, bw - 1.52, lh * n, { fontSize: F.small, wrap: false });
  });
  L.rect(s, ox, ty, ow, th, { fill: C.pale, name: '要点底' });
  [['前后腿差异', ['大腿限位不同、质心偏前，', '以前后腿标志位区分'], 0, 3], ['与 MASA 的差别', ['失效标志与观测同步重排'], 3, 2]].forEach(([a, b, k, n]) => { const u = (th - 0.06) / 5; L.text(s, [{ text: a, options: { bold: true, color: C.dark, breakLine: true } }, ...b.map((t, i) => ({ text: t, options: { breakLine: i < b.length - 1 } }))], ox + 0.16, ty + 0.03 + k * u, ow - 0.2, n * u, { fontSize: F.small, wrap: false }); });
  L.conclude(s, '本腿视角下同类失效的输入位置相同，四条腿的样本更新同一组参数');
};
