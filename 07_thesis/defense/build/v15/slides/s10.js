// 第 10 页：3.5 观测对齐（论文 4.2、4.4 节，图 4-2）。上：小腿失效标志重排示例；下：各腿视角变换表与两点说明
module.exports = function (pres, L) {
  const { C, F, G, R } = L;
  const s = L.slide({ nav: 2, title: '3.5 观测对齐', tag: '工作 3 · 创新点 2' });
  const LEG = ['左前', '右前', '左后', '右后'], h1 = 2.52, y0 = G.y0, mi = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), n = (t, o) => ({ text: t, options: { ...o } });
  const p = L.panel(s, { x: G.x, y: y0, w: G.w, h: h1, title: '示例：小腿电机失效标志的重排' });
  const cw = 0.74, ch = 0.5, xL = p.x, wL = 1.5, xA = xL + wL + 0.15, sep = 0.14, xB = p.x + p.w - 4 * cw - sep - 0.04, cx = (x, j) => x + j * cw + (x === xB && j ? sep : 0), xM = xA + 4 * cw, wM = xB - xM, hy = p.y - 0.02, r0 = hy + 0.66, pitch = 0.66;
  L.text(s, '失效电机', xL, hy, wL, 0.3, { bold: true, color: C.dark });
  L.text(s, '重排前：标志位置不同', xA, hy, 4 * cw, 0.3, { bold: true, color: C.dark, align: 'center', wrap: false }); L.text(s, '重排后：标志位置相同', xB, hy, 4 * cw + sep, 0.3, { bold: true, color: C.orange, align: 'center', wrap: false });
  [xA, xB].forEach((x) => [0, 1, 2, 3].forEach((j) => L.text(s, '位置 ' + (j + 1), cx(x, j), hy + 0.32, cw, 0.28, { fontSize: F.small, align: 'center', wrap: false })));
  L.rect(s, xB - 0.05, r0 - 0.06, cw + 0.1, pitch + ch + 0.12, { fill: C.orangePale, line: C.orange, lw: 2.5, name: '同一位置' });
  [[0, [0, 1, 2, 3], '左前腿视角：保持不变'], [3, [3, 2, 1, 0], '右后腿视角：左右镜像 + 前后换位']].forEach(([bad, ord, act], i) => {
    const y = r0 + i * pitch, cy = y + ch / 2; L.text(s, LEG[bad] + '小腿', xL, y, wL, ch, { bold: true, color: C.red, fontSize: 20 });
    [[xA, [0, 1, 2, 3]], [xB, ord]].forEach(([x, o]) => o.forEach((g, j) => { const f = g === bad; L.rect(s, cx(x, j) + 0.04, y, cw - 0.08, ch, { fill: f ? C.red : C.white, line: f ? C.red : C.gray, lw: 1.25, text: LEG[g], bold: f, color: f ? C.white : C.ink, wrap: false, name: '标志格' }); }));
    L.text(s, act, xM, cy - 0.32, wM, 0.3, { fontSize: F.small, bold: true, color: C.dark, align: 'center', wrap: false }); L.block(s, xM + wM / 2, cy + 0.12, { len: wM - 0.5, th: 0.24 });
  });
  const yb = y0 + h1 + G.vgap, hb = G.y1 - yb, wa = 5.6, q = L.panel(s, { x: G.x, y: yb, w: wa, h: hb, title: '四条腿的视角变换' });
  L.table(s, [[{ text: [n('腿 '), mi('i')] }, { text: [n('视角变换 '), mi('T'), mi('i', { subscript: true })] }, { text: [n('前后腿标志位 '), mi('b'), mi('i', { subscript: true })] }], ...[['保持不变', '0'], ['左右镜像', '0'], ['前后换位', '1'], ['左右镜像 + 前后换位', '1']].map(([a, b], i) => [{ text: LEG[i], options: { bold: true } }, a, b])], { x: q.x, y: q.y - 0.02, w: q.w, colW: [0.9, 2.4, q.w - 3.3], rowH: Array(5).fill((q.h + 0.06) / 5), fontSize: F.small });
  const r = L.panel(s, { x: G.x + wa + G.gap, y: yb, w: G.w - wa - G.gap, h: hb, title: '设计要点' }), g = 0.12, u = (r.h - g + 0.04) / 2;
  [['失效标志与观测同步重排', '关节角、关节速度、上一步动作采用同一变换'], ['以标志位区分前后腿', '前后腿的大腿限位不同，机身质心偏前']].forEach(([a, b], i) => { const y = r.y + i * (u + g); L.rect(s, r.x, y, r.w, u, { fill: C.pale, name: '要点底' }); L.rect(s, r.x, y, 0.07, u, { fill: C.orange, name: '要点边' }); L.text(s, [n(a, { bold: true, color: C.orange, breakLine: true }), n(b, { fontSize: F.small })], r.x + 0.24, y, r.w - 0.3, u, { wrap: false }); });
  L.conclude(s, '对齐后，同类失效在各腿自身视角下的输入位置相同，参数得以共用');
};
