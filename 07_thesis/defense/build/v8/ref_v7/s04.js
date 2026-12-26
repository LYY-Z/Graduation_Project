// 第 4 页：3.1 失效建模与评测方法（论文 3.2–3.4 节，表 3-2，图 3-4）
module.exports = function (pres, L) {
  const { C, F, G, D, M } = L;
  const s = L.slide({ nav: 2, title: '3.1 失效建模与评测方法', tag: '创新点 1', purpose: '说明电机怎样失效、怎样评价失效后的行驶能力、在哪些失效组合上评测' });
  const T = D.combos, y0 = G.y0, h = 3.04, wL = 8.4, a = { x: G.x, y: y0, w: wL, h }, b = { x: G.x + wL + 0.3, y: y0, w: G.w - wL - 0.3, h };

  // ── 主视觉：单回合时间线 ──
  L.rect(s, a.x, a.y, a.w, a.h, { line: C.main, lw: 1, name: '时间线框' });
  const x0 = a.x + 0.2, u = (a.w - 0.4) / 20, X = (t) => x0 + t * u, iy = a.y + 0.14, iw = 5 * u - 0.05, ih = iw * 630 / 750, bar = iy + ih + 0.14, bh = 0.54;
  L.pic(s, 'a_before.jpg', X(0), iy, iw, '失效前的仿真画面'); L.rect(s, X(0), iy, iw, ih, { line: C.dark, lw: 1.5, name: '图框' });
  const ax = X(12.6); L.pic(s, 'a_after.jpg', ax, iy, iw, '失效后的仿真画面'); L.rect(s, ax, iy, iw, ih, { line: C.red, lw: 1.5, name: '图框' });
  L.text(s, '红色：', ax + iw + 0.1, iy + ih - 0.62, 0.9, 0.3, { fontSize: F.small, color: C.red, bold: true }); L.text(s, '失效电机', ax + iw + 0.1, iy + ih - 0.34, 0.9, 0.3, { fontSize: F.small, color: C.red });
  L.text(s, [{ text: '第 5 s 突然失效', options: { breakLine: true } }, { text: '1–4 个电机', options: { breakLine: true } }, { text: '输出力矩变为零', options: {} }], X(5) + 0.2, iy + 0.02, 2.3, 1.05, { bold: true, color: C.red });
  L.line(s, X(5) + 0.07, iy + 0.05, X(5) + 0.07, bar - 0.02, { color: C.red, w: 3, head: true, name: '失效时刻' });
  L.block(s, (X(5) + 0.25 + ax - 0.12) / 2, iy + ih - 0.3, { len: ax - X(5) - 0.4, th: 0.42, color: C.red });
  L.rect(s, X(0), bar, 5 * u, bh, { fill: C.light, line: C.dark, text: '正常行驶' });
  L.rect(s, X(5), bar, u, bh, { fill: C.white, line: C.dark, name: '调整' });
  L.rect(s, X(6), bar, 14 * u, bh, { fill: C.main, line: C.dark, text: '第 6–20 s：检查平均速度', bold: true, color: C.white });
  [0, 5, 6, 20].forEach((t) => { L.line(s, X(t), bar + bh, X(t), bar + bh + 0.09, { color: C.dark, w: 1.5 }); L.text(s, t === 20 ? '20 s' : String(t), t === 0 ? X(0) : t === 20 ? X(20) - 0.6 : X(t) - 0.3, bar + bh + 0.1, 0.6, 0.28, { fontSize: F.small, align: t === 0 ? 'left' : t === 20 ? 'right' : 'center' }); });

  // ── 两项指标 ──
  const g = 0.16, h1 = 1.0, h2 = h - h1 - g;
  const box = (y, hh, t, c) => { L.rect(s, b.x, y, b.w, hh, { fill: C.pale, name: '指标底' }); L.rect(s, b.x, y, 0.09, hh, { fill: c, name: '指标色条' }); L.text(s, t, b.x + 0.25, y + 0.12, b.w - 0.4, 0.36, { fontSize: 20, bold: true, color: c }); };
  box(b.y, h1, '存活率', C.main); L.text(s, '全程保持直立', b.x + 0.25, b.y + 0.5, b.w - 0.4, 0.38);
  const yb = b.y + h1 + g, bar_ = (e) => ({ k: 'acc', c: '\u0304', e: [M.v(e)] });
  box(yb, h2, '行驶成功率', C.orange);
  L.text(s, [{ text: '保持直立，且失效后平均速度', options: { breakLine: true } }, { text: '不低于指令速度的一半', options: { bold: true } }], b.x + 0.25, yb + 0.5, b.w - 0.4, 0.68);
  L.formula(s, [bar_('v'), M.t(' ≥ 0.5 '), { k: 'sup', e: [bar_('v')], p: [M.t('cmd')] }], b.x + 0.25, yb + 1.24, b.w - 0.56, 0.5, { fontSize: 24 });

  // ── 组合与评测集 ──（论文表 3-2）
  if (T.total !== 2516 || T.classes_total !== 1276 || T.dev_total !== 357 || T.test_total !== 244) throw new Error('第 4 页类数不符');
  const y = y0 + h + 0.2, bh2 = G.y1 - y;
  const src = (x, w, n, t) => { L.rect(s, x, y, w, bh2, { fill: C.light, line: C.main, name: '组合框' }); L.text(s, [{ text: n, options: { fontSize: 24, bold: true, color: C.dark, breakLine: true } }, { text: t, options: {} }], x, y, w, bh2, { align: 'center' }); };
  const act = (x, w, t) => { L.text(s, t, x, y + 0.08, w, 0.32, { fontSize: F.body, bold: true, color: C.main, align: 'center' }); L.block(s, x + w / 2, y + 0.63, { len: w - 0.3, th: 0.34 }); };
  const w1 = 1.62, wa = 1.2; let x = G.x;
  src(x, w1, String(T.total), '种失效组合'); x += w1; act(x, wa, '镜像归并'); x += wa; src(x, w1, String(T.classes_total), '个镜像类'); x += w1; act(x, wa, '分层抽取'); x += wa;
  const sw = (G.x + G.w - x - 0.28) / 3;
  [['开发集', T.dev_total, '方法选择与比较'], ['测试集', T.test_total, '方法确定后确认'], ['留出集', 216, '不用于方法选择']].forEach(([t, n, d], i) => { const q = x + i * (sw + 0.14); L.rect(s, q, y, sw, bh2, { fill: C.white, line: C.main, lw: 1.5, name: '评测集' }); L.text(s, [{ text: t + ' ', options: { bold: true, color: C.dark, fontSize: 20 } }, { text: n + ' 类', options: { bold: true, color: C.main, fontSize: 20, breakLine: true } }, { text: d, options: {} }], q, y, sw, bh2, { align: 'center' }); });
  L.conclude(s, '用存活率和行驶成功率，区分“保持直立”与“继续行驶”');
};
