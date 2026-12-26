// 第 6 页（重点页）：3.3 观测对齐与腿间参数共享（论文 4.2、4.4 节，图 4-2）
module.exports = function (pres, L) {
  const { C, F, G } = L;
  const s = L.slide({ nav: 2, title: '3.3 观测对齐与腿间参数共享', tag: '创新点 2', purpose: '同一类失效发生在不同的腿上，怎样让网络把它们当作同一种情况' });
  const LEG = ['左前', '右前', '左后', '右后'], cw = 0.9, ch = 0.66;
  const xR = G.x, wR = 2.2, xA = 2.8, xB = G.x + G.w - 4 * cw - 0.2, xM = xA + 4 * cw + 0.12, wM = xB - 0.1 - xM;
  const y0 = G.y0, hd = 0.4, r0 = y0 + 0.86, pitch = 1.32;

  // 表头
  L.tag(s, '重排前：在整机输入中', xA - 0.1, y0, 4 * cw + 0.2, hd, { fill: C.gray });
  L.tag(s, '重排后：在失效腿自己的输入中', xB - 0.06, y0, 4 * cw + 0.26, hd, { fill: C.orange });
  L.text(s, '失效的小腿电机', xR, y0, wR, hd, { bold: true, color: C.dark, align: 'center' });
  [xA, xB].forEach((x) => [1, 2, 3, 4].forEach((n, j) => L.text(s, '位置 ' + n, x + j * cw + (x === xB && j ? 0.14 : 0), y0 + hd + 0.05, cw, 0.3, { fontSize: F.small, align: 'center', color: C.sub })));

  // 俯视小图：腿横向展开，四个圆点由内到外为髋、大腿、小腿、轮
  const robot = (cx, cy, bad) => {
    const d = 0.17, sp = 0.215;
    [0, 1, 2, 3].forEach((g) => {
      const sx = g % 2 ? 1 : -1, y = cy + (g > 1 ? 0.25 : -0.25), f = g === bad;
      L.line(s, cx + sx * 0.2, y, cx + sx * (0.32 + 3 * sp), y, { color: C.gray, w: 3, name: '腿' });
      [0, 1, 2, 3].forEach((t) => { const q = f && t === 2, e = q ? 0.24 : d; L.oval(s, cx + sx * (0.32 + t * sp) - e / 2, y - e / 2, e, e, { fill: q ? C.red : t === 3 ? C.dark : C.white, line: q ? C.red : C.dark, lw: 1.25, name: '电机' }); });
    });
    L.rect(s, cx - 0.2, cy - 0.39, 0.4, 0.78, { fill: C.light, line: C.dark, lw: 1.25, text: '前', fontSize: F.small, name: '机身' });
  };
  const strip = (x, y, ord, bad, hot) => ord.forEach((g, j) => { const f = g === bad; L.rect(s, x + j * cw + 0.03 + (x === xB && j ? 0.14 : 0), y, cw - 0.06, ch, { fill: f ? C.red : C.white, line: f ? C.red : C.gray, lw: 1.25, text: LEG[g], fontSize: 20, bold: f, color: f ? C.white : C.sub, name: '标志格' }); });

  // 重排后的共同位置：竖框
  L.rect(s, xB - 0.05, r0 - 0.1, cw + 0.1, pitch + ch + 0.2, { fill: C.orangePale, line: C.orange, lw: 3, name: '同一位置' });
  [[0, [0, 1, 2, 3], ['保持不变']], [3, [3, 2, 1, 0], ['左右镜像 + 前后换位']]].forEach(([bad, ord, act], i) => {
    const y = r0 + i * pitch, cy = y + ch / 2;
    robot(xR + wR / 2, cy - 0.08, bad);
    L.text(s, LEG[bad] + '小腿', xR, cy + 0.36, wR, 0.32, { bold: true, color: C.red, align: 'center' });
    strip(xA, y, [0, 1, 2, 3], bad); strip(xB, y, ord, bad);
    L.block(s, xM + wM / 2, cy, { len: wM - 0.1, th: 0.52 });
    L.text(s, act[0], xM - 0.05, cy - 0.6, wM + 0.1, 0.32, { bold: true, color: C.dark, align: 'center' });
  });
  const ny = r0 + pitch + ch + 0.16;
  L.text(s, '失效标志的位置不同', xA, ny, 4 * cw, 0.34, { fontSize: 20, bold: true, color: C.sub, align: 'center' });
  L.text(s, '失效标志落在同一位置', xB - 0.05, ny, 4 * cw + 0.1, 0.34, { fontSize: 20, bold: true, color: C.orange, align: 'left' });

  // ── 同一腿网络 × 4 ──
  const by = ny + 0.5, bh = G.y1 - by, bx = 4.3, bw = 4.7, ih = (bh - 0.1) / 2;
  L.rect(s, G.x, by - 0.08, G.w, 0.01, { fill: C.rule, name: '分隔线' });
  LEG.forEach((t, i) => { const x = G.x + (i % 2) * 1.55, y = by + Math.floor(i / 2) * (ih + 0.1); L.rect(s, x, y, 1.45, ih, { fill: C.white, line: C.main, text: t + '腿输入', name: '视角' }); });
  L.block(s, (G.x + 3.0 + bx) / 2, by + bh / 2, { len: 0.55, th: 0.42 });
  L.rect(s, bx, by, bw, bh, { fill: C.orange, name: '腿网络' }); L.text(s, [{ text: '同一腿网络 × 4', options: { fontSize: 22, bold: true, breakLine: true } }, { text: '四条腿共用一组参数，标志位区分前后腿', options: {} }], bx, by, bw, bh, { color: C.white, align: 'center' });
  L.block(s, bx + bw + 0.42, by + bh / 2, { len: 0.55, th: 0.42 });
  const ox = bx + bw + 0.84; L.rect(s, ox, by, G.x + G.w - ox, bh, { fill: C.pale, line: C.main, name: '动作' }); L.text(s, [{ text: '每条腿 4 个电机', options: { bold: true, breakLine: true } }, { text: '合为整机 16 维动作', options: {} }], ox, by, G.x + G.w - ox, bh, { align: 'center' });
  L.conclude(s, '一条腿学到的失效应对方式，可复用于其余三条腿');
};
