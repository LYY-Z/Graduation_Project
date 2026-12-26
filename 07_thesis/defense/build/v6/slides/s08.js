// 第 8 页：3.4 观测对齐与腿间参数共享
module.exports = function (pres, L) {
  const { C, F, G, M } = L;
  const s = L.slide({ nav: 2, title: '3.4 观测对齐与腿间参数共享', tag: '创新点 2' });
  const [a, rt] = L.cols([3.2, 8.813]);
  const [up, dn] = L.rows([3.5, 1.13], rt);
  const [b, c] = L.cols([5.1, 3.293], up);
  const LEG = ['左前', '右前', '左后', '右后'];

  // ── 示例：俯视图 ──（编号规则：论文图 3-1）
  const p = L.panel(s, { ...a, title: '示例' }), cx = a.x + a.w / 2, cy = p.y + 2.1, d = 0.36, BAD = 8;
  const node = (leg, t) => [cx + (leg % 2 ? 1 : -1) * (0.62 + 0.22 * t), cy + (leg > 1 ? 1 : -1) * (0.42 + 0.36 * t)];
  for (let g = 0; g < 4; g++) {
    const e = node(g, 3), h = node(g, 0); L.line(s, cx + (g % 2 ? 0.38 : -0.38), h[1] + (g > 1 ? -0.1 : 0.1), h[0], h[1], { color: C.gray, w: 5 }); L.line(s, h[0], h[1], e[0], e[1], { color: C.gray, w: 5 });
    for (let t = 0; t < 4; t++) { const [x, y] = node(g, t), n = t * 4 + g, f = n === BAD; L.oval(s, x - d / 2, y - d / 2, d, d, { fill: f ? C.red : t === 3 ? C.dark : C.white, line: f ? C.red : C.dark, lw: 1.5, text: String(n), fontSize: F.small, bold: true, color: f || t === 3 ? C.white : C.dark, name: '电机' + n }); }
    L.text(s, LEG[g] + '腿', cx + (g % 2 ? 1 : -1) * 1.22 - 0.35, cy + (g > 1 ? 1 : -1) * 0.5 - 0.15, 0.7, 0.3, { fontSize: F.small, bold: true, color: C.main, align: 'center' });
  }
  ['髋', '大腿', '小腿', '轮'].forEach((t, i) => { const [x, y] = node(1, i); if (i) L.text(s, t, x - 0.24 - 0.5, y - 0.14, 0.5, 0.28, { fontSize: F.small, align: 'right', color: C.sub }); else L.text(s, t, x - 0.18, y + 0.2, 0.36, 0.26, { fontSize: F.small, align: 'center', color: C.sub }); });
  L.rect(s, cx - 0.4, cy - 0.6, 0.8, 1.2, { fill: C.light, line: C.dark, lw: 1.5, text: '机身', name: '机身' });
  L.line(s, cx, cy - 0.68, cx, cy - 1.12, { color: C.main, w: 2.25, head: true }); L.text(s, '前进', cx - 0.4, cy - 1.42, 0.8, 0.28, { fontSize: F.small, color: C.main, align: 'center' });
  const [bx, byy] = node(0, 2);
  L.text(s, '左前小腿电机失效', p.x + 0.42, p.y - 0.02, 2.4, 0.32, { bold: true, color: C.red });
  L.line(s, bx + 0.12, p.y + 0.31, bx + 0.02, byy - d / 2 - 0.02, { color: C.red, w: 1.75, head: true });
  L.rect(s, p.x, p.y + p.h - 0.4, p.w, 0.4, { fill: C.pale });
  L.text(s, '失效标志', p.x + 0.4, p.y + p.h - 0.4, 0.95, 0.4);
  L.formula(s, [M.sub('m', M.t('8')), M.t(' : 0 → 1')], p.x + 1.35, p.y + p.h - 0.4, 1.3, 0.4, { fontSize: 16, align: 'left' });

  // ── 视角重排 ──（论文图 4-2(a)）
  const q = L.panel(s, { ...b, title: '视角重排' });
  const ord = [[0, 1, 2, 3], [1, 0, 3, 2], [2, 3, 0, 1], [3, 2, 1, 0]], tr = [['恒等 ', 'I'], ['左右镜像 ', 'M'], ['前后换位 ', 'P'], ['复合 ', 'PM']];
  const w0 = 0.58, w1 = 1.14, wc = 0.6, wb = q.w - w0 - w1 - 4 * wc, hy = q.y - 0.02, hh = 0.36, y0 = hy + hh + 0.08, ph = 0.51, chh = 0.42;
  const cX = (j) => q.x + w0 + w1 + j * wc;
  L.rect(s, q.x, hy, q.w, hh, { fill: C.light, name: '表头底' });
  L.line(s, q.x, hy, q.x + q.w, hy, { color: C.main, w: 1.5 }); L.line(s, q.x, y0 + 4 * ph + 0.07, q.x + q.w, y0 + 4 * ph + 0.07, { color: C.main, w: 1.5 });
  const hd = (t, x, w) => L.text(s, t, x, hy, w, hh, { fontSize: F.small, bold: true, color: C.dark, align: 'center', wrap: false });
  hd('本腿', q.x, w0); hd('视角变换', q.x + w0, w1); [0, 1, 2, 3].forEach((j) => hd('位置' + (j + 1), cX(j), wc)); hd([{ text: '标志 ', options: {} }, { text: 'b', options: { italic: true, fontFace: 'Cambria' } }], cX(4), wb);
  L.rect(s, cX(0), y0 - 0.01, wc, 4 * ph + 0.02, { fill: C.orangePale, line: C.orange, lw: 1.75, name: '本腿列' });
  ord.forEach((o, i) => {
    const y = y0 + i * ph, ym = y + (ph - chh) / 2;
    L.text(s, LEG[i], q.x, y, w0, ph, { align: 'center', bold: true });
    L.text(s, [{ text: tr[i][0], options: {} }, { text: tr[i][1], options: { italic: true, fontFace: 'Cambria' } }], q.x + w0, y, w1, ph, { align: 'center', fontSize: F.small });
    o.forEach((g, j) => { const bad = g === 0; L.rect(s, cX(j) + 0.05, ym, wc - 0.1, chh, { fill: bad ? C.red : C.white, line: bad ? C.red : j ? C.gray : C.orange, lw: 1, text: LEG[g], fontSize: F.small, bold: bad || !j, color: bad ? C.white : C.ink, name: '格' }); });
    L.text(s, i < 2 ? '0' : '1', cX(4), y, wb, ph, { align: 'center' });
  });
  const ly = y0 + 4 * ph + 0.16, lg = (x, f, l, t, w) => { L.rect(s, x, ly + 0.05, 0.26, 0.2, { fill: f, line: l, lw: 1.25 }); L.text(s, t, x + 0.34, ly, w, 0.3, { fontSize: F.small }); };
  lg(q.x + 0.1, C.orangePale, C.orange, '本腿：位置1', 1.2); lg(q.x + 1.75, C.red, C.red, '失效腿', 0.8);
  L.text(s, [{ text: 'b', options: { italic: true, fontFace: 'Cambria' } }, { text: '：前腿 0，后腿 1', options: {} }], q.x + 2.95, ly, 1.8, 0.3, { fontSize: F.small, align: 'right' });

  // ── 效果 ──
  const e = L.panel(s, { ...c, title: '效果：同类失效对齐' });
  const k = 0.215, ex = e.x + 0.92, ex2 = e.x + e.w - 4 * k, h2 = (t, x, w) => L.text(s, t, x, hy, w, hh, { fontSize: F.small, bold: true, color: C.dark, align: 'center' });
  L.rect(s, e.x, hy, e.w, hh, { fill: C.light, name: '表头底' });
  L.line(s, e.x, hy, e.x + e.w, hy, { color: C.main, w: 1.5 }); L.line(s, e.x, y0 + 4 * ph + 0.07, e.x + e.w, y0 + 4 * ph + 0.07, { color: C.main, w: 1.5 });
  h2('失效电机', e.x, 0.86); h2('重排前', ex, 4 * k); h2('重排后', ex2, 4 * k);
  LEG.forEach((t, i) => {
    const y = y0 + i * ph; L.text(s, t + '小腿', e.x, y, 0.86, ph, { fontSize: F.small, align: 'center' });
    [[ex, i], [ex2, 0]].forEach(([x, on]) => [0, 1, 2, 3].forEach((j) => L.rect(s, x + j * k, y + (ph - 0.3) / 2, k, 0.3, { fill: j === on ? C.red : C.white, line: C.gray, lw: 1, name: '标志格' })));
    L.block(s, (ex + 4 * k + ex2) / 2, y + ph / 2, { len: 0.22, th: 0.2 });
  });
  L.text(s, '小腿标志', e.x, ly, 0.86, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
  L.text(s, '位置各异', ex - 0.1, ly, 4 * k + 0.2, 0.3, { fontSize: F.small, bold: true, color: C.sub, align: 'center' });
  L.text(s, '同一位置', ex2 - 0.1, ly, 4 * k + 0.2, 0.3, { fontSize: F.small, bold: true, color: C.orange, align: 'center' });

  // ── 参数共享 ──（论文式 4-3）
  const z = L.panel(s, { ...dn, title: '腿间参数共享' }), zy = z.y - 0.03, zh = dn.y + dn.h - zy - 0.1;
  const T = M.sub('T', 'i');
  L.formula(s, [M.ss('μ', 't', [M.t('('), M.v('i'), M.t(')')]), M.t(' = '), M.ss('R', 'i', M.t('−1')), M.t(' '), M.sub('ℓ', 'θ'), M.t(' ( '), T, M.sub('o', 't'), M.t(' , '), T, M.hat('c'), M.t(' , '), M.sub('b', 'i'), M.t(' )')], z.x, zy, 3.6, zh, { fontSize: 20 });
  const f1 = z.x + 3.75, bw = [1.15, 2.1, 1.1], gp = (z.x + z.w - f1 - bw[0] - bw[1] - bw[2]) / 2, bhh = 0.48, byy2 = zy + (zh - bhh) / 2;
  L.rect(s, f1, byy2, bw[0], bhh, { fill: C.pale, line: C.main, text: '84 维输入' });
  L.rect(s, f1 + bw[0] + gp, byy2, bw[1], bhh, { fill: C.orange, text: '同一腿网络 × 4 次', color: C.white, bold: true });
  L.rect(s, f1 + bw[0] + bw[1] + 2 * gp, byy2, bw[2], bhh, { fill: C.pale, line: C.main, text: '4 维动作' });
  [f1 + bw[0], f1 + bw[0] + gp + bw[1]].forEach((x) => L.line(s, x + 0.02, byy2 + bhh / 2, x + gp - 0.02, byy2 + bhh / 2, { color: C.dark, w: 1.75, head: true }));

  L.arrow(s, a, b); L.arrow(s, b, c); L.arrow(s, b, dn, 'down');
  L.conclude(s, '一条腿学到的失效应对方式，可复用于其余三条腿');
};
