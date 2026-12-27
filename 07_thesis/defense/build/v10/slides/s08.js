// 第 8 页（重点页）：3.4 观测对齐与腿间参数共享（论文 4.2、4.4 节，图 4-2，式 4-3）
module.exports = function (pres, L) {
  const { C, F, G, M } = L;
  const s = L.slide({ nav: 2, title: '3.4 观测对齐与腿间参数共享', tag: '创新点 2', purpose: '将观测与失效标志变换到各腿视角，使四条腿共用同一腿网络' });
  const LEG = ['左前', '右前', '左后', '右后'], h1 = 2.32, y0 = G.y0;
  const p = L.panel(s, { x: G.x, y: y0, w: G.w, h: h1, title: '观测对齐：以小腿电机失效为例' });
  const cw = 0.75, ch = 0.5, sep = 0.14, wR = 3.25, xR = p.x, xA = p.x + wR + 0.15, xB = p.x + p.w - 4 * cw - sep - 0.06, xM = xA + 4 * cw, wM = xB - xM;
  const cell = (x, j) => x + j * cw + (x === xB && j ? sep : 0), hy = y0 + 0.4, r0 = hy + 0.65, pitch = 0.64;

  L.text(s, '失效电机', xR, hy, wR, 0.32, { bold: true, color: C.dark, align: 'center' });
  L.text(s, '重排前：标志位置不同', xA, hy, 4 * cw, 0.32, { bold: true, color: C.dark, align: 'center' });
  L.text(s, '重排后：标志位于同一位置', xB, hy, 4 * cw + sep, 0.32, { bold: true, color: C.orange, align: 'center' });
  [xA, xB].forEach((x) => [0, 1, 2, 3].forEach((j) => L.text(s, '位置 ' + (j + 1), cell(x, j), hy + 0.33, cw, 0.26, { fontSize: F.small, align: 'center' })));

  // 俯视示意：每条腿由内到外为髋、大腿、小腿、轮
  const robot = (cx, cy, bad) => {
    const d = 0.15, sp = 0.215;
    [0, 1, 2, 3].forEach((g) => {
      const sx = g % 2 ? 1 : -1, y = cy + (g > 1 ? 0.14 : -0.14), f = g === bad;
      L.line(s, cx + sx * 0.2, y, cx + sx * (0.32 + 3 * sp), y, { color: C.gray, w: 2.5, name: '腿' });
      [0, 1, 2, 3].forEach((t) => { const q = f && t === 2, e = q ? 0.22 : d; L.oval(s, cx + sx * (0.32 + t * sp) - e / 2, y - e / 2, e, e, { fill: q ? C.red : t === 3 ? C.dark : C.white, line: q ? C.red : C.dark, lw: 1.25, name: '电机' }); });
    });
    L.rect(s, cx - 0.2, cy - 0.25, 0.4, 0.5, { fill: C.light, line: C.dark, lw: 1.25, text: '前', fontSize: F.small, name: '机身' });
  };
  L.rect(s, xB - 0.05, r0 - 0.05, cw + 0.1, pitch + ch + 0.1, { fill: C.orangePale, line: C.orange, lw: 2.5, name: '同一位置' });
  [[0, [0, 1, 2, 3], '恒等变换'], [3, [3, 2, 1, 0], '左右镜像 + 前后换位']].forEach(([bad, ord, act], i) => {
    const y = r0 + i * pitch, cy = y + ch / 2;
    L.text(s, LEG[bad] + '小腿', xR, cy - 0.16, 1.05, 0.32, { bold: true, color: C.red });
    robot(xR + 2.19, cy, bad);
    [[xA, [0, 1, 2, 3]], [xB, ord]].forEach(([x, o]) => o.forEach((g, j) => { const f = g === bad; L.rect(s, cell(x, j) + 0.03, y, cw - 0.06, ch, { fill: f ? C.red : C.white, line: f ? C.red : C.gray, lw: 1.25, text: LEG[g], fontSize: 18, bold: f, color: f ? C.white : C.ink, name: '标志格' }); }));
    L.block(s, xM + wM / 2, cy + 0.13, { len: wM - 0.3, th: 0.28 });
    L.text(s, act, xM, cy - 0.32, wM, 0.3, { bold: true, color: C.dark, align: 'center', wrap: false });
  });

  // ── 各腿的视角变换与腿网络 ──
  const yb = y0 + h1 + 0.14, hb = G.y1 - yb, ty = yb + G.labelH + 0.07, th = G.y1 - 0.08 - ty, my = ty + th / 2, x0 = G.x + G.pad;
  L.panel(s, { x: G.x, y: yb, w: G.w, h: hb, title: '各腿的视角变换与腿网络' });
  const mi = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), n = (t) => ({ text: t, options: {} });
  L.table(s, [[{ text: [n('腿 '), mi('i')] }, { text: [n('视角变换 '), mi('T'), mi('i', { subscript: true })] }, { text: [n('前后腿标志位 '), mi('b'), mi('i', { subscript: true })] }],
    ...[['恒等 ', 'I', '0'], ['左右镜像 ', 'M', '0'], ['前后换位 ', 'P', '1'], ['复合 ', 'PM', '1']].map(([a, m, b], i) => [{ text: LEG[i], options: { bold: true } }, { text: [n(a), mi(m)] }, b])],
  { x: x0, y: ty, w: 4.5, colW: [0.85, 1.85, 1.8], rowH: [0.39, ...Array(4).fill((th - 0.39) / 4)], fontSize: F.small });
  const bx = x0 + 4.5 + 0.5, bw = 3.95, ox = bx + bw + 0.5, ow = G.x + G.w - G.pad - ox, bh = 1.24, by = my - bh / 2;
  L.block(s, bx - 0.25, my, { len: 0.36, th: 0.38 }); L.block(s, ox - 0.25, my, { len: 0.36, th: 0.38 });
  L.rect(s, bx, by, bw, bh, { fill: C.orange, name: '腿网络' }); L.text(s, '同一腿网络 × 4', bx, by + 0.1, bw, 0.42, { fontSize: 22, color: C.white, bold: true, align: 'center' });
  const T = M.sub('T', 'i'), Ri = M.ss('R', 'i', M.t('−1'));
  L.formula(s, [M.sup('μ', [M.t('('), M.v('i'), M.t(')')]), M.t(' = '), Ri, M.t(' '), M.sub('ℓ', 'θ'), M.t('('), T, M.v('o'), M.t(', '), T, M.hat('c'), M.t(', '), M.sub('b', 'i'), M.t(')')], bx, by + 0.56, bw, 0.56, { fontSize: 22, color: C.white });
  L.rect(s, ox, by, ow, bh, { fill: C.pale, line: C.main, name: '动作' });
  L.formula(s, [Ri], ox + 0.32, by + 0.14, 0.6, 0.46, { fontSize: 20 }); L.text(s, '还原符号后', ox + 0.94, by + 0.16, ow - 0.96, 0.4); L.text(s, '合为 16 维动作', ox, by + 0.66, ow, 0.4, { align: 'center', bold: true, color: C.dark });
  L.conclude(s, '经观测对齐，同类失效在各失效腿视角中位置一致，应对经验可跨腿复用');
};
