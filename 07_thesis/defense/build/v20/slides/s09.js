// 第 9 页：3.4 观测对齐（论文 4.2、4.4 节，图 4-2）。上：小腿失效标志重排示例；下：两点设计要点
module.exports = function (pres, L) {
  const { C, F, G } = L;
  const s = L.slide({ nav: 2, title: '3.4 观测对齐', tag: '创新点 2' });
  const LEG = ['左前', '右前', '左后', '右后'], h1 = 3.4, y0 = G.y0, n = (t, o) => ({ text: t, options: { ...o } });
  const p = L.panel(s, { x: G.x, y: y0, w: G.w, h: h1, title: '示例：不同腿的小腿电机失效' });
  const cw = 0.8, ch = 0.8, wL = 2.5, xA = p.x + wL + 0.1, sep = 0.14, xB = p.x + p.w - 4 * cw - sep - 0.04, cx = (x, j) => x + j * cw + (x === xB && j ? sep : 0), xM = xA + 4 * cw, wM = xB - xM, hy = p.y - 0.02, r0 = hy + 0.8, pitch = 1.02;
  L.text(s, '失效电机所在腿', p.x, hy, wL, 0.3, { bold: true, color: C.dark, wrap: false });
  L.text(s, '对齐前：失效位置不同', xA, hy, 4 * cw, 0.3, { bold: true, color: C.dark, align: 'center', wrap: false }); L.text(s, '对齐后：失效位置相同', xB, hy, 4 * cw + sep, 0.3, { bold: true, color: C.orange, align: 'center', wrap: false });
  [xA, xB].forEach((x) => [0, 1, 2, 3].forEach((j) => L.text(s, '位置 ' + (j + 1), cx(x, j), hy + 0.42, cw, 0.28, { fontSize: F.small, align: 'center', wrap: false })));
  L.rect(s, xB - 0.05, r0 - 0.06, cw + 0.1, pitch + ch + 0.12, { fill: C.orangePale, line: C.orange, lw: 2.5, name: '同一位置' });
  [[0, [0, 1, 2, 3], '保持不变'], [3, [3, 2, 1, 0], '左右镜像 + 前后换位']].forEach(([bad, ord, act], i) => {
    const y = r0 + i * pitch, cy = y + ch / 2; L.text(s, LEG[bad] + '腿', p.x, y, 0.85, ch, { bold: true, color: C.red, fontSize: 20, wrap: false });
    // 俯视示意：车头朝左
    const bx = p.x + 1.0, bw = 1.15; L.rect(s, bx, y + 0.24, bw, ch - 0.48, { fill: C.light, line: C.main, lw: 1.25, name: '机身' });
    [[0, 1], [0, 0], [1, 1], [1, 0]].forEach(([back, left], k) => L.rect(s, bx + (back ? bw - 0.34 : 0.04), left ? y + ch - 0.2 : y + 0.04, 0.3, 0.16, { fill: k === bad ? C.red : C.gray, name: '腿' }));
    L.text(s, '前', bx, y + 0.24, 0.3, ch - 0.48, { fontSize: F.small, align: 'center', wrap: false });
    [[xA, [0, 1, 2, 3]], [xB, ord]].forEach(([x, o]) => o.forEach((g, j) => { const f = g === bad; L.rect(s, cx(x, j) + 0.04, y, cw - 0.08, ch, { fill: f ? C.red : C.white, line: f ? C.red : C.gray, lw: 1.25, text: LEG[g], bold: f, color: f ? C.white : C.ink, wrap: false, name: '标志格' }); }));
    L.text(s, act, xM, cy - 0.34, wM, 0.3, { bold: true, color: C.dark, align: 'center', wrap: false }); L.block(s, xM + wM / 2, cy + 0.12, { len: wM - 0.4, th: 0.26 });
  });
  const yb = y0 + h1 + G.vgap, hb = G.y1 - yb, uw = (G.w - G.gap) / 2;
  [['失效标志与观测同步重排', '本腿始终排在第 1 位，输入含义一致'], ['增加前后腿标志位', '使共用的网络能够区分前腿与后腿']].forEach(([a, b], i) => { const x = G.x + i * (uw + G.gap); L.rect(s, x, yb, uw, hb, { fill: C.pale, line: C.orange, lw: 1.25, name: '要点底' }); L.text(s, [n(a, { bold: true, color: C.orange, fontSize: 20, breakLine: true }), n(b)], x, yb, uw, hb, { align: 'center', wrap: false, lineSpacingMultiple: 1.2 }); });
  L.conclude(s, ['同类失效无论发生在哪条腿，网络都能得到', L.num('相同形式的输入')]);
};
