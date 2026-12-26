// 第 6 页（重点页）：3.2 观测对齐（论文 4.2、4.4 节，图 4-2）
module.exports = function (pres, L) {
  const { C, G, M } = L;
  const s = L.slide({ nav: 2, title: '3.2 观测对齐与腿间参数共享', claim: '将输入重排到各腿视角后，同类电机失效对应输入中的同一位置' });
  const LEG = ['左前', '右前', '左后', '右后'], cw = 0.92, ch = 0.86, sep = 0.2;
  const wR = 2.35, xA = 3.15, xB = G.x + G.w - 4 * cw - sep - 0.02, xM = xA + 4 * cw, wM = xB - xM;
  const y0 = 2.0, r0 = 2.98, pitch = 1.66, cell = (x, j) => x + j * cw + (x === xB && j ? sep : 0);

  L.text(s, '失效的小腿电机', G.x, y0, wR, 0.42, { fontSize: 20, bold: true, color: C.dark, align: 'center' });
  L.text(s, '重排前：整机输入', xA, y0, 4 * cw, 0.42, { fontSize: 20, bold: true, color: C.dark, align: 'center' });
  L.text(s, '重排后：失效腿视角的输入', xB - 0.1, y0, 4 * cw + sep + 0.12, 0.42, { fontSize: 20, bold: true, color: C.dark, align: 'center' });
  [xA, xB].forEach((x) => [0, 1, 2, 3].forEach((j) => L.text(s, '位置 ' + (j + 1), cell(x, j), y0 + 0.48, cw, 0.34, { fontSize: 18, align: 'center', color: C.sub })));

  // 俯视示意：每条腿由内到外为髋、大腿、小腿、轮
  const robot = (cx, cy, bad) => {
    const d = 0.18, sp = 0.24, x0 = 0.36;
    [0, 1, 2, 3].forEach((g) => {
      const sx = g % 2 ? 1 : -1, y = cy + (g > 1 ? 0.34 : -0.34);
      L.line(s, cx + sx * 0.24, y, cx + sx * (x0 + 3 * sp), y, { color: C.gray, w: 3, name: '腿' });
      [0, 1, 2, 3].forEach((t) => { const q = g === bad && t === 2, e = q ? 0.28 : d; L.oval(s, cx + sx * (x0 + t * sp) - e / 2, y - e / 2, e, e, { fill: q ? C.red : t === 3 ? C.dark : C.white, line: q ? C.red : C.dark, lw: 1.5, name: '电机' }); });
    });
    L.rect(s, cx - 0.24, cy - 0.52, 0.48, 1.04, { fill: C.light, line: C.dark, lw: 1.5, name: '机身' });
    L.text(s, '前', cx - 0.24, cy - 0.5, 0.48, 0.34, { fontSize: 18, align: 'center', color: C.dark });
  };

  L.rect(s, xB - 0.08, r0 - 0.14, cw + 0.16, pitch + ch + 0.28, { fill: C.orangePale, line: C.orange, lw: 5, name: '同一位置' });
  [[0, [0, 1, 2, 3], ['恒等变换'], C.main2], [3, [3, 2, 1, 0], ['左右镜像', '+ 前后换位'], C.main]].forEach(([bad, ord, act, ac], i) => {
    const y = r0 + i * pitch, cy = y + ch / 2;
    robot(G.x + wR / 2, cy - 0.06, bad);
    L.text(s, LEG[bad] + '腿', G.x, cy + 0.49, wR, 0.34, { fontSize: 20, bold: true, color: C.red, align: 'center' });
    [[xA, [0, 1, 2, 3]], [xB, ord]].forEach(([x, o]) => o.forEach((g, j) => { const f = g === bad; L.rect(s, cell(x, j) + 0.04, y, cw - 0.08, ch, { fill: f ? C.red : C.white, line: f ? C.red : C.gray, lw: 1.25, text: LEG[g], fontSize: f ? 24 : 20, bold: f, color: f ? C.white : C.sub, name: '标志格' }); }));
    L.block(s, xM + wM / 2 - 0.02, cy, { len: wM - 0.42, th: 0.6, color: ac });
    L.text(s, act.map((t, k) => ({ text: t, options: { breakLine: k < act.length - 1 } })), xM + 0.05, cy - 0.38 - 0.36 * act.length, wM - 0.18, 0.36 * act.length, { fontSize: 20, bold: true, color: C.dark, align: 'center' });
  });
  L.text(s, '失效标志：每个电机一位，失效为 1；方格表示各腿小腿电机的标志', xA, 5.74, xB - xA + 4 * cw + sep, 0.32, { fontSize: 18, color: C.sub });
  // 腿网络公式（论文式 4-3）
  const T = M.sub('T', 'i'), fy = 6.3, fh = 0.52;
  L.text(s, '腿网络：', G.x, fy, 1.3, fh, { fontSize: 20, bold: true, color: C.dark });
  L.formula(s, [M.sup('μ', [M.t('('), M.v('i'), M.t(')')]), M.t(' = '), M.ss('R', 'i', M.t('−1')), M.t(' '), M.sub('ℓ', 'θ'), M.t('('), T, M.v('o'), M.t(', '), T, M.hat('c'), M.t(', '), M.sub('b', 'i'), M.t(')')], G.x + 1.3, fy, 3.9, fh, { fontSize: 24, align: 'left' });
  const v = (a) => [{ text: a, options: { italic: true, fontFace: 'Cambria Math' } }, { text: 'i', options: { italic: true, fontFace: 'Cambria Math', subscript: true } }], t = (a) => ({ text: a, options: {} });
  L.text(s, [...v('T'), t('：视角重排；'), ...v('R'), t('：动作符号变换；'), ...v('b'), t('：前后腿标志位')], G.x + 5.3, fy, G.w - 5.3, fh, { fontSize: 20 });
};
