// 第 7 页：3.2 失效建模与训练难点（论文 3.1、3.2、3.4 节）。左：怎样加入失效；右：加入后遇到的难点，引出共享
module.exports = function (pres, L) {
  const { C, F, G, M, D } = L, m = M.t;
  const s = L.slide({ nav: 2, title: '3.2 失效建模与训练难点' });
  const mi = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), n = (t, o) => ({ text: t, options: { ...o } }), sb = (t) => mi(t, { subscript: true });
  const N = [16, 120, 560, 1820]; if (N.reduce((a, b) => a + b) !== 2516 || D.combos.total !== 2516) throw new Error('组合数不符');
  const [a, b] = L.cols([1, 1], undefined, 0.7);
  const p = L.panel(s, { ...a, title: '失效建模：力矩突变为零' }), gx = p.x + 0.1, gw = p.w - 0.3, tf = gx + gw * 0.5, yb = p.y + 1.95, yT = p.y + 0.55;
  L.line(s, gx, yb, gx + gw, yb, { head: true }); L.line(s, gx, yb, gx, p.y + 0.08, { head: true }); L.text(s, '力矩', gx + 0.12, p.y, 0.8, 0.3, { fontSize: F.small }); L.text(s, '时间', gx + gw - 0.45, yb + 0.06, 0.6, 0.3, { fontSize: F.small, wrap: false });
  const pts = [0.2, -0.1, 0.25, -0.05, 0.18, 0.02, 0.2], px = (i) => gx + (tf - gx) * i / 6, py = (i) => yT + 0.35 - pts[i] * 1.5;
  for (let i = 0; i < 6; i++) L.line(s, px(i), py(i), px(i + 1), py(i + 1), { color: C.main, w: 3, name: '正常力矩' });
  L.line(s, tf, py(6), tf, yb, { color: C.red, w: 3, name: '突变' }); L.line(s, tf, yb, gx + gw - 0.25, yb, { color: C.red, w: 5, name: '零力矩' });
  L.text(s, '失效时刻', tf - 0.5, yb + 0.06, 1, 0.3, { fontSize: F.small, bold: true, color: C.red, align: 'center', wrap: false }); L.text(s, '不再输出力矩', tf + 0.35, yb - 0.45, 1.6, 0.3, { fontSize: F.small, bold: true, color: C.red, wrap: false });
  const fy = p.y + 2.45, fh = 0.86; L.rect(s, p.x, fy, p.w, fh, { fill: C.pale, name: '公式底' });
  L.formula(s, [M.sub('τ', 'j'), m(' = '), M.sub(m('clip'), m('DC')), m('('), M.sub('κ', 'j'), M.ss('τ', 'j', m('PD')), m('; '), M.sub(M.dot('q'), 'j'), m(')')], p.x + 0.05, fy, 2.75, fh, { fontSize: 20 });
  L.text(s, [n('强度 '), mi('κ'), sb('j'), n('：失效时取 0', { bold: true, color: C.red })], p.x + 3.0, fy, p.w - 3, fh, { wrap: false });
  const ry = fy + fh + 0.12; L.rect(s, p.x, ry, p.w, p.y + p.h - ry, { fill: C.pale, name: '注入底', wrap: false, text: [n('训练时随机注入：', { bold: true, color: C.main }), n('失效个数、电机与时刻')] });
  L.arrow(s, a, b);
  const q = L.panel(s, { ...b, title: '训练难点：组合多、样本少' }), lab = 1.2, u = (q.w - lab) / 4, x0 = q.x + lab, base = q.y + 2.3, H = 1.76, bw = 0.72;
  L.text(s, '组合数 / 种', q.x, q.y, 1.3, 0.3, { fontSize: F.small }); L.text(s, [n('合计 ', { fontSize: 20 }), n('2516', { fontSize: 36 }), n(' 种', { fontSize: 20 })], x0 + 0.1, q.y + 0.5, 2.7, 0.62, { bold: true, color: C.dark });
  N.forEach((k, i) => { const h = Math.max(H * k / 1820, 0.03), x = x0 + i * u; L.rect(s, x + (u - bw) / 2, base - h, bw, h, { fill: C.main, name: '组合数柱' }); L.text(s, String(k), x, base - h - 0.33, u, 0.3, { bold: true, color: C.main, align: 'center' }); L.text(s, i + 1 + ' 个', x, base + 0.06, u, 0.32, { align: 'center' }); });
  L.line(s, x0, base, q.x + q.w, base, { color: C.dark }); L.text(s, '失效电机数', q.x, base + 0.06, lab, 0.32, { fontSize: F.small });
  const ty = base + 0.5, th = q.y + q.h - ty, hw = [2.85, q.w - 0.42 - 2.85]; L.rect(s, q.x, ty, q.w, th, { fill: C.pale, name: '说明底' });
  L.text(s, '每种组合的平均训练回合数（整机网络，1 万次迭代）', q.x, ty + 0.06, q.w, 0.36, { fontSize: F.small, wrap: false, bold: true, color: C.dark, align: 'center' });
  [['失效 1 个', '16000'], ['失效 4 个', '56']].forEach(([t, v], i) => L.rect(s, q.x + 0.14 + i * (hw[0] + 0.14), ty + 0.48, hw[i], th - 0.62, { fill: C.white, line: i ? C.red : C.main, name: '回合数', text: [n(t + '：约 '), n(v, { fontSize: 24, bold: true, color: i ? C.red : C.main })] }));
  L.conclude(s, '失效电机越多，每种组合的训练样本越少，需要提高样本利用率');
};
