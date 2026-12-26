// 第 3 页：2 研究思路。左：失效组合数（论文 3.2、3.4 节，表 3-2）；右：腿间参数共享（论文 4.1 节）
module.exports = function (pres, L) {
  const { C, F, G, D } = L;
  const s = L.slide({ nav: 1, title: '2.1 研究思路', purpose: '针对失效组合多、单一组合训练样本少的难点，提出四条腿共用策略参数的研究思路' });
  const N = [16, 120, 560, 1820];
  if (N.reduce((a, b) => a + b) !== 2516 || D.combos.total !== 2516) throw new Error('第 3 页组合数不符');
  const [a, b] = L.cols([1, 1], undefined, 0.7);

  // ── 左：问题难点 ──
  const p = L.panel(s, { ...a, title: '问题难点：失效组合数多' }), lab = 1.2, u = (p.w - lab) / 4, x0 = p.x + lab, base = p.y + 2.06, H = 1.55, bw = 0.72;
  L.text(s, '组合数 / 种', p.x, p.y, 1.3, 0.3, { fontSize: F.small });
  L.text(s, [{ text: '合计 ', options: { fontSize: 20 } }, { text: '2516', options: { fontSize: 36 } }, { text: ' 种', options: { fontSize: 20 } }], x0 + 0.1, p.y + 0.42, 2.7, 0.62, { bold: true, color: C.dark });
  N.forEach((n, i) => { const h = Math.max(H * n / 1820, 0.03), x = x0 + i * u; L.rect(s, x + (u - bw) / 2, base - h, bw, h, { fill: C.main, name: '组合数柱' }); L.text(s, String(n), x, base - h - 0.33, u, 0.3, { bold: true, color: C.main, align: 'center' }); });
  L.line(s, x0, base, p.x + p.w, base, { color: C.dark, w: 1.5 });
  const row = (y, t, v, o = {}) => { L.text(s, t, p.x, y, lab, 0.32, { fontSize: F.small }); v.forEach((q, i) => L.text(s, q, x0 + i * u, y, u, 0.32, { align: 'center', ...o })); };
  row(base + 0.06, '失效电机数', ['1 个', '2 个', '3 个', '4 个']);
  const ty = base + 0.44, th = p.y + p.h - ty;
  L.rect(s, p.x, ty, p.w, th, { fill: C.pale, name: '说明底' });
  const n = (t) => ({ text: t, options: { bold: true, color: C.dark } }), k = (t, e) => ({ text: t, options: { breakLine: !!e } });
  L.text(s, [n('组合数越多，每种组合的训练回合数越少'), k('', 1), k('失效 1 个：每种组合约 '), n('16000'), k(' 个训练回合', 1), k('失效 4 个：每种组合约 '), n('56'), k(' 个训练回合')], p.x + 0.16, ty, p.w - 0.2, th - 0.24, { lineSpacingMultiple: 1.05 });
  L.note(s, '以整机网络训练 1 万次迭代为例，不含整腿失效的附加采样', p.x + 0.16, p.y + p.h - 0.28, p.w - 0.2, { align: 'left' });

  L.arrow(s, a, b); 
  // ── 右：研究思路 ──
  const q = L.panel(s, { ...b, title: '研究思路：腿间参数共享' }), g = 0.14, lw = (q.w - 3 * g) / 4, lh = 1.4, ny = q.y + lh + 0.32, nh = 0.54;
  ['左前', '右前', '左后', '右后'].forEach((t, i) => {
    const x = q.x + i * (lw + g), c = x + lw / 2, y = q.y + 0.02;
    L.rect(s, x, y, lw, lh, { fill: C.white, line: C.main, lw: 1.25, name: '腿' });
    const A = [c - 0.13, y + 0.17], K = [c + 0.17, y + 0.47], E = [c - 0.09, y + 0.79];
    L.line(s, ...A, ...K, { color: C.dark, w: 4, name: '大腿' }); L.line(s, ...K, ...E, { color: C.dark, w: 4, name: '小腿' });
    [A, K].forEach((v) => L.oval(s, v[0] - 0.07, v[1] - 0.07, 0.14, 0.14, { fill: C.white, line: C.dark, lw: 1.75, name: '关节' }));
    L.oval(s, E[0] - 0.16, E[1] - 0.16, 0.32, 0.32, { fill: C.dark, name: '轮' }); L.oval(s, E[0] - 0.06, E[1] - 0.06, 0.12, 0.12, { fill: C.white, name: '轮毂' });
    L.text(s, t + '腿', x, y + lh - 0.38, lw, 0.34, { bold: true, color: C.dark, align: 'center' });
    L.line(s, c, y + lh + 0.03, c, ny - 0.03, { color: C.dark, w: 2, head: true });
  });
  L.rect(s, q.x, ny, q.w, nh, { fill: C.orange, text: '同一腿网络（共用一组参数）', fontSize: 20, bold: true, color: C.white, name: '腿网络' });
  const py = ny + nh + 0.14, ph = q.y + q.h - py;
  L.rect(s, q.x, py, q.w, ph, { fill: C.pale, name: '说明底' });
  [['结构依据', '四条腿的关节构成与电机配置相同'], ['经验复用', '同类失效的应对经验可跨腿复用'], ['实现条件', '需先将输入对齐到各腿视角']].forEach(([t, d], i) => { const h = ph / 3, y = py + i * h; L.text(s, t, q.x + 0.14, y, 0.8, h, { bold: true, color: C.main, wrap: false }); L.text(s, d, q.x + 1.24, y, q.w - 1.26, h, { fontSize: F.body }); });
  L.conclude(s, '将整机输入对齐到各腿视角，四条腿共用同一腿网络，以提高训练样本的利用效率');
};
