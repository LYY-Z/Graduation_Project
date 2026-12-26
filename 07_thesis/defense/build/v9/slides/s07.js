// 第 7 页（重点页）：3.3 观测对齐与腿间参数共享（论文 4.2、4.4 节，图 4-2，式 4-3）
module.exports = function (pres, L) {
  const { C, F, G, M } = L;
  const s = L.slide({ nav: 2, title: '3.3 观测对齐与腿间参数共享', tag: '创新点 2', purpose: '将整机观测与失效标志变换到各腿视角，使四条腿可由同一腿网络计算动作' });
  const LEG = ['左前', '右前', '左后', '右后'], h1 = 3.08, y0 = G.y0;
  const p = L.panel(s, { x: G.x, y: y0, w: G.w, h: h1, title: '观测对齐：以小腿电机失效为例' });
  const cw = 0.84, ch = 0.52, sep = 0.14, wR = 2.1, xR = p.x, xA = p.x + wR + 0.2, xB = p.x + p.w - 4 * cw - sep - 0.04, xM = xA + 4 * cw, wM = xB - xM;
  const cell = (x, j) => x + j * cw + (x === xB && j ? sep : 0), hy = p.y - 0.04, r0 = hy + 0.68, pitch = 0.92;

  L.text(s, '失效电机', xR, hy, wR, 0.32, { bold: true, color: C.dark, align: 'center' });
  L.text(s, '重排前：标志位置不同', xA, hy, 4 * cw, 0.32, { bold: true, color: C.dark, align: 'center' });
  L.text(s, '重排后：标志位于同一位置', xB, hy, 4 * cw + sep, 0.32, { bold: true, color: C.orange, align: 'center' });
  [xA, xB].forEach((x) => [0, 1, 2, 3].forEach((j) => L.text(s, '位置 ' + (j + 1), cell(x, j), hy + 0.32, cw, 0.27, { fontSize: F.small, align: 'center', color: C.sub })));

  // 俯视示意：每条腿由内到外为髋、大腿、小腿、轮
  const robot = (cx, cy, bad) => {
    const d = 0.15, sp = 0.215;
    [0, 1, 2, 3].forEach((g) => {
      const sx = g % 2 ? 1 : -1, y = cy + (g > 1 ? 0.19 : -0.19), f = g === bad;
      L.line(s, cx + sx * 0.2, y, cx + sx * (0.32 + 3 * sp), y, { color: C.gray, w: 2.5, name: '腿' });
      [0, 1, 2, 3].forEach((t) => { const q = f && t === 2, e = q ? 0.22 : d; L.oval(s, cx + sx * (0.32 + t * sp) - e / 2, y - e / 2, e, e, { fill: q ? C.red : t === 3 ? C.dark : C.white, line: q ? C.red : C.dark, lw: 1.25, name: '电机' }); });
    });
    L.rect(s, cx - 0.2, cy - 0.3, 0.4, 0.6, { fill: C.light, line: C.dark, lw: 1.25, text: '前', fontSize: F.small, name: '机身' });
  };
  L.rect(s, xB - 0.05, r0 - 0.08, cw + 0.1, pitch + ch + 0.16, { fill: C.orangePale, line: C.orange, lw: 2.5, name: '同一位置' });
  [[0, [0, 1, 2, 3], '恒等变换'], [3, [3, 2, 1, 0], '左右镜像 + 前后换位']].forEach(([bad, ord, act], i) => {
    const y = r0 + i * pitch, cy = y + ch / 2;
    robot(xR + wR / 2, cy - 0.06, bad);
    L.text(s, LEG[bad] + '小腿', xR, cy + 0.25, wR, 0.28, { fontSize: F.small, bold: true, color: C.red, align: 'center' });
    [[xA, [0, 1, 2, 3]], [xB, ord]].forEach(([x, o]) => o.forEach((g, j) => { const f = g === bad; L.rect(s, cell(x, j) + 0.03, y, cw - 0.06, ch, { fill: f ? C.red : C.white, line: f ? C.red : C.gray, lw: 1.25, text: LEG[g], fontSize: 18, bold: f, color: f ? C.white : C.sub, name: '标志格' }); }));
    L.block(s, xM + wM / 2, cy + 0.08, { len: wM - 0.3, th: 0.38 });
    L.text(s, act, xM, cy - 0.42, wM, 0.3, { bold: true, color: C.dark, align: 'center', wrap: false });
  });
  L.note(s, '方格为整机输入（重排前）与失效腿视角输入（重排后）中各腿小腿电机的失效标志；每个电机一位，失效为 1', xA, y0 + h1 - 0.32, p.x + p.w - xA);

  // ── 腿间参数共享 ──
  const yb = y0 + h1 + 0.14, hb = G.y1 - yb, z = { x: G.x + G.pad, y: yb + G.labelH + 0.1, w: G.w - 2 * G.pad, h: hb - G.labelH - 0.2 };
  L.panel(s, { x: G.x, y: yb, w: G.w, h: hb, title: '腿间参数共享' });
  const ih = (z.h - 0.08) / 2, iw = 1.28;
  LEG.forEach((t, i) => L.rect(s, z.x + (i % 2) * (iw + 0.08), z.y + Math.floor(i / 2) * (ih + 0.08), iw, ih, { fill: C.white, line: C.main, text: t + '腿视角', fontSize: F.small, wrap: false, name: '视角' }));
  const x1 = z.x + 2 * iw + 0.08, bx = x1 + 0.5, bw = 3.45, ox = bx + bw + 0.5, ow = 1.42, my = z.y + z.h / 2;
  L.block(s, x1 + 0.25, my, { len: 0.38, th: 0.36 }); L.block(s, bx + bw + 0.25, my, { len: 0.38, th: 0.36 });
  L.rect(s, bx, z.y, bw, z.h, { fill: C.orange, name: '腿网络' }); L.text(s, '同一腿网络 × 4', bx, z.y + 0.02, bw, 0.34, { fontSize: 20, color: C.white, bold: true, align: 'center' });
  L.rect(s, ox, z.y, ow, z.h, { fill: C.pale, line: C.main, name: '动作' }); L.text(s, [{ text: '每条腿 4 维', options: { breakLine: true } }, { text: '合为 16 维', options: {} }], ox, z.y, ow, z.h, { align: 'center' });
  const fx = ox + ow + 0.12, fw = z.x + z.w - fx, T = M.sub('T', 'i');
  L.formula(s, [M.sup('μ', [M.t('('), M.v('i'), M.t(')')]), M.t(' = '), M.ss('R', 'i', M.t('−1')), M.t(' '), M.sub('ℓ', 'θ'), M.t('('), T, M.v('o'), M.t(', '), T, M.hat('c'), M.t(', '), M.sub('b', 'i'), M.t(')')], bx, z.y + 0.33, bw, z.h - 0.35, { fontSize: 20, color: C.white });
  const v = (a) => [{ text: a, options: { italic: true, fontFace: 'Cambria Math' } }, { text: 'i', options: { italic: true, fontFace: 'Cambria Math', subscript: true } }], t = (a, e) => ({ text: a, options: { breakLine: !!e } });
  const sy = (a) => ({ text: a, options: { italic: true, fontFace: 'Cambria Math' } });
  L.text(s, [sy('o'), t('：观测；'), sy('c\u0302'), t('：部署条件向量', 1), ...v('T'), t('：视角变换；'), ...v('R'), t('：动作符号变换', 1), ...v('b'), t('：前后腿标志位；'), sy('θ'), t('：共用参数')], fx, z.y - 0.08, fw, z.h + 0.14, { fontSize: F.note });
  L.conclude(s, '经观测对齐，同类失效在失效腿自身视角的输入中位置一致，应对经验可在四条腿之间复用');
};
