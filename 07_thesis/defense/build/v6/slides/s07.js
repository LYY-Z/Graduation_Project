// 第 7 页：3.3 三种策略网络结构（论文图 4-1，式 4-1 至 4-3，5.1 节）
module.exports = function (pres, L) {
  const { C, F, G } = L;
  const s = L.slide({ nav: 2, title: '3.3 三种策略网络结构' });
  const hw = 1.32, x0 = G.x + hw + 0.14, W = G.x + G.w - x0, gap = 0.2, ws = [3.1, 3.3, 4.17].map((v) => v * (W - 2 * gap) / 10.57), xs = [x0, x0 + ws[0] + gap, x0 + ws[0] + ws[1] + 2 * gap];
  const y = 1.55, H = 3.46, col = [C.gray, C.main, C.orange], names = ['整机网络（对照）', '对称网络（对照）', '共享网络（本文）'];
  L.rect(s, G.x, y, hw, H, { fill: C.light, text: '网络结构', bold: true, color: C.dark, name: '行名' });
  names.forEach((t, i) => { L.rect(s, xs[i], y, ws[i], H, { line: col[i], lw: i === 2 ? 2.5 : 1.25, name: '版块框' }); L.tag(s, t, xs[i] + (ws[i] - 2.1) / 2, y, 2.1, G.labelH, { fill: col[i], fontSize: F.label }); });
  const it = (t) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math' } }), sb = (t) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', subscript: true } }), tx = (t, o) => ({ text: t, options: { ...o } }), CH = 'c\u0302';
  const box = (t, x, yy, w, h, o = {}) => { L.rect(s, x, yy, w, h, { fill: C.pale, line: C.dark, lw: 1, name: '框', ...o }); L.text(s, t, x, yy, w, h, { fontSize: F.small, align: 'center', color: o.color || C.ink, bold: o.bold }); };
  const dn = (x, p, q) => L.line(s, x, p, x, q, { color: C.dark, w: 1.5, head: true });
  // 各层宽度的柱形示意：柱高示意层宽，柱下标层宽
  const net = (dims, x, yy, w, h, c, fill, title) => {
    L.rect(s, x, yy, w, h, { fill, line: c, lw: 2, name: '网络' });
    L.text(s, title, x, yy + 0.04, w, 0.27, { fontSize: F.small, bold: true, color: c === C.gray ? C.ink : c, align: 'center' });
    const u = w / dims.length, hh = [0.17, 0.3, 0.24, 0.19, 0.09], base = yy + h - 0.33;
    for (let i = 0; i < 4; i++) L.line(s, x + (i + 0.5) * u + 0.09, base - 0.045, x + (i + 1.5) * u - 0.09, base - 0.045, { color: C.gray, w: 1 });
    dims.forEach((d, i) => { L.rect(s, x + (i + 0.5) * u - 0.09, base - hh[i], 0.18, hh[i], { fill: c, name: '层' }); L.text(s, String(d), x + i * u, base + 0.03, u, 0.26, { fontSize: F.small, align: 'center' }); });
  };
  const t0 = y + G.labelH + 0.12, bot = y + H - 0.12;   // 2.03 – 4.89

  // ── 整机网络 ──
  { const x = xs[0] + 0.15, w = ws[0] - 0.3, hf = (w - 0.2) / 2, ny = t0 + 1.33;
    box([tx('条件向量 '), it(CH), tx('：30 维')], x, t0, hf + 0.42, 0.36); box([it('o'), tx('：53 维')], x + hf + 0.62, t0, hf - 0.42, 0.36);
    box('编码器 enc', x, t0 + 0.55, hf + 0.42, 0.36, { fill: C.white });
    const c1 = x + (hf + 0.42) / 2, c2 = x + w - (hf - 0.42) / 2;
    dn(c1, t0 + 0.37, t0 + 0.54); dn(c1, t0 + 0.92, ny - 0.01); dn(c2, t0 + 0.37, ny - 0.01);
    L.text(s, [it('z'), tx('：8 维')], c1 + 0.08, t0 + 0.98, 0.8, 0.27, { fontSize: F.small });
    net([61, 512, 256, 128, 16], x, ny, w, 0.96, C.gray, C.pale, [tx('MLP '), it('f'), sb('θ')]);
    dn(x + w / 2, ny + 0.97, bot - 0.37); box([tx('动作均值 '), it('μ'), tx('：16 维')], x + 0.4, bot - 0.36, w - 0.8, 0.36); }

  // ── 对称网络 ──
  { const x = xs[1] + 0.15, w = ws[1] - 0.3, hf = (w - 0.16) / 2, xb = x + hf + 0.16, c1 = x + hf / 2, c2 = xb + hf / 2, ny = t0 + 0.55;
    box([tx('原输入 '), it('o'), tx('、'), it(CH)], x, t0, hf, 0.36); box([tx('镜像输入 '), it('M')], xb, t0, hf, 0.36);
    [c1, c2].forEach((c) => dn(c, t0 + 0.37, ny - 0.01));
    L.rect(s, x, ny, w, 0.98, { fill: C.light, line: C.main, lw: 2, name: '共用权重' });
    L.text(s, [tx('同一组权重 ', { bold: true, color: C.main }), it('θ')], x, ny + 0.03, w, 0.27, { fontSize: F.small, align: 'center' });
    [x + 0.08, xb].forEach((q) => box([tx('enc + MLP', { breakLine: true }), tx('512-256-128')], q, ny + 0.32, hf - 0.08, 0.58, { fill: C.white, line: C.main }));
    const my = ny + 1.17, ay = my + 0.53;
    dn(c2, ny + 0.99, my - 0.01); box([tx('动作镜像 '), it('M'), sb('a')], xb, my, hf, 0.34, { fill: C.white });
    dn(c1, ny + 0.99, bot - 0.37); dn(c2, my + 0.35, bot - 0.37);
    box([tx('取平均 → '), it('μ'), tx('：16 维')], x, bot - 0.36, w, 0.36); }

  // ── 共享网络 ──
  { const x = xs[2] + 0.15, w = ws[2] - 0.3, u = (w - 0.3) / 4, vy = t0 + 0.54, ny = vy + 0.52 + 0.27;
    box([tx('观测 '), it('o'), tx('：53 维　+　条件向量 '), it(CH), tx('：30 维')], x, t0, w, 0.36);
    [['左前', 'I', 0], ['右前', 'M', 0], ['左后', 'P', 1], ['右后', 'PM', 1]].forEach(([t, m, b], i) => {
      const q = x + i * (u + 0.1), c = q + u / 2;
      dn(c, t0 + 0.37, vy - 0.01);
      box([tx(t + ' '), { text: m, options: { italic: true, fontFace: 'Cambria Math', breakLine: true } }, it('b'), tx(' = ' + b)], q, vy, u, 0.51, { fill: C.white, line: C.orange });
      dn(c, vy + 0.52, ny - 0.01); L.text(s, '84 维', c - 0.55, vy + 0.52, 0.51, 0.26, { fontSize: F.small, align: 'right' });
      dn(c, ny + 0.97, bot - 0.37);
    });
    net([84, 512, 256, 128, 4], x, ny, w, 0.96, C.orange, C.orangePale, [tx('同一腿网络 '), it('ℓ'), sb('θ'), tx(' × 4 次')]);
    box([tx('4 维 × 4，放回原位 → '), it('μ'), tx('：16 维')], x, bot - 0.36, w, 0.36); }

  // ── 比较表（与上方三列对齐）──
  const ty = y + H + 0.1, rh = (G.y1 - ty) / 4, T = [['对称性的利用', '无结构约束', '左右镜像', '左右镜像 + 前后换位'], ['权重共享', '无跨腿复用', '原输入与镜像输入共用', '四条腿共用一个腿网络'], ['每步计算次数', '1 次', '2 次', '4 次（每条腿 1 次）'], ['参数量', '204696（含编码器）', '204696（含编码器）', '208260']];
  L.rect(s, G.x, ty, hw, 4 * rh, { fill: C.light, name: '行名底' }); L.rect(s, xs[2], ty, ws[2], 4 * rh, { fill: C.orangePale, name: '本文列' });
  T.forEach((r, i) => {
    const yy = ty + i * rh;
    L.line(s, G.x, yy, G.x + G.w, yy, { color: i ? C.rule : C.main, w: i ? 0.75 : 1.5 });
    L.text(s, r[0], G.x, yy, hw, rh, { fontSize: F.small, bold: true, color: C.dark, align: 'center' });
    [0, 1, 2].forEach((j) => L.text(s, r[j + 1], xs[j], yy, ws[j], rh, { fontSize: j === 2 ? 16 : F.small, bold: j === 2, align: 'center', color: j === 2 ? C.dark : C.ink }));
  });
  L.line(s, G.x, G.y1, G.x + G.w, G.y1, { color: C.main, w: 1.5 });
  L.conclude(s, '三种网络参数量相近，训练算法、奖励函数与失效采样相同');
};
