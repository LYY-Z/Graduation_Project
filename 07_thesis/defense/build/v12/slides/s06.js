// 第 6 页：3.1 失效建模与评测方法（论文 3.2、3.4、3.5 节，式 3-1，表 3-2，图 3-3）
module.exports = function (pres, L) {
  const { C, F, G, D, M } = L;
  const s = L.slide({ nav: 2, title: '3.1 失效建模与评测方法', purpose: '建立电机失效模型，确定能反映失效后继续行驶能力的评价指标与评测集' });
  const T = D.combos, H = G.y1 - G.y0, wR = 4.5, wL = G.w - wR - G.gap, hA = 2.6, yb = G.y0 + hA + 0.14, xb = G.x + wL + G.gap;
  if (T.total !== 2516 || T.classes_total !== 1276 || T.dev_total !== 357 || T.test_total !== 244 || 357 + 244 + 216 !== 817 || 817 - 8 - 64 - 280 !== 465) throw new Error('第 6 页类数不符');

  // ── 失效模型与单回合时间线 ──
  const p = L.panel(s, { x: G.x, y: G.y0, w: wL, h: hA, title: '失效模型与单回合时间线' });
  const X = (t) => p.x + (t <= 5 ? t * 0.36 : t < 6 ? 0 : 1.8 + 0.52 + (t - 6) * (p.w - 2.32) / 14), iw = 1.46, ih = iw * 630 / 750, iy = p.y - 0.02, bar = iy + ih + 0.14, bh = 0.36;
  const pc = (f, x, c, t) => { L.pic(s, f, x, iy, iw, t); L.rect(s, x, iy, iw, ih, { line: c, lw: 1.5, name: '图框' }); };
  const ax = p.x + p.w - iw; pc('a_before.jpg', X(0), C.dark, '失效前的仿真画面'); pc('a_after.jpg', ax, C.red, '失效后的仿真画面');
  L.line(s, X(5), iy, X(5), bar - 0.02, { color: C.red, w: 3, head: true, name: '失效时刻' });
  const mx = X(5) + 0.12, mw = ax - 0.1 - mx, tj = M.sub('τ', 'j'), qd = M.sub(M.dot('q'), 'j'), kj = M.sub('κ', 'j');
  L.text(s, [{ text: '失效电机输出力矩为零，', options: { breakLine: true } }, { text: '仍受被动摩擦阻力', options: {} }], mx, iy, mw, 0.56, { bold: true, color: C.red, align: 'center', wrap: false });
  L.formula(s, [tj, M.t(' = '), M.sub(M.t('clip'), M.t('DC')), M.t('('), kj, M.t(' '), M.ss('τ', 'j', M.t('PD')), M.t('; '), qd, M.t('),\u2002'), kj, M.t(' = 0')], mx, iy + 0.55, mw, 0.42, { fontSize: 20 });
  const mt = { italic: true, fontFace: 'Cambria Math' };
  L.text(s, [{ text: 'κ', options: mt }, { text: 'j', options: { ...mt, subscript: true } }, { text: '：强度系数；', options: {} }, { text: 'τ', options: mt }, { text: 'PD', options: { fontFace: 'Cambria Math', superscript: true } }, { text: '：PD 控制力矩', options: {} }], mx, iy + 0.95, mw, 0.28, { fontSize: F.small, align: 'center', wrap: false });
  L.rect(s, X(0), bar, 1.8, bh, { fill: C.light, line: C.dark, text: '正常行驶' });
  L.rect(s, X(5), bar, 0.52, bh, { fill: C.white, line: C.dark, text: '不计', fontSize: F.small, wrap: false, name: '不计' });
  L.rect(s, X(6), bar, p.x + p.w - X(6), bh, { fill: C.main, line: C.dark, text: '计算失效后平均速度', bold: true, color: C.white });
  [[0, '0', 'left'], [5, '5 s 失效', 'right'], [6, '6 s', 'left'], [20, '20 s', 'right']].forEach(([t, q, al]) => { const w = 1.0; L.text(s, q, al === 'left' ? X(t) : t === 5 ? X(t) - w + 0.12 : X(t) - w, bar + bh + 0.02, w, 0.28, { fontSize: F.small, bold: t === 5, color: t === 5 ? C.red : C.ink, align: al }); });

  // ── 组合与评测集（论文表 3-2）──
  const r = L.panel(s, { x: G.x, y: yb, w: wL, h: G.y1 - yb, title: '失效组合归并与评测集划分' }), y1 = r.y - 0.04, h1 = 0.57, h2 = 0.54, y2 = G.y1 - 0.07 - h2;
  const cell = (x, w, a, b, o = {}) => { L.rect(s, x, y1, w, h1, { fill: o.fill || C.light, line: C.main, name: '组合框' }); L.text(s, [{ text: a, options: { fontSize: 20, bold: true, color: C.dark } }, { text: o.unit, options: { fontSize: 18 } }], x, y1, w, h1, { align: 'center', wrap: false }); };
  const act = (x, w, t) => { L.text(s, t, x, y1 - 0.02, w, 0.28, { fontSize: F.small, bold: true, color: C.main, align: 'center', wrap: false }); L.block(s, x + w / 2, y1 + 0.42, { len: w - 0.3, th: 0.22 }); };
  const w1 = 1.55, w2 = 1.75, wa = 1.25, w3 = r.w - w1 - w2 - 2 * wa; let x = r.x;
  cell(x, w1, '2516', '失效 1–4 个电机', { unit: ' 种组合' }); x += w1; act(x, wa, '镜像归并'); x += wa; cell(x, w2, '1276', '', { unit: ' 个镜像类' }); x += w2; act(x, wa, '分层抽取'); x += wa;
  cell(x, w3, '评测 817', '失效 4 个抽取 465 类', { unit: ' 类' });
  const sw = (r.w - 0.24) / 3, ym = (y1 + h1 + y2) / 2, ln = { color: C.main, w: 2, name: '划分线' }, cs = [0, 1, 2].map((i) => r.x + i * (sw + 0.12) + sw / 2);
  L.line(s, cs[2], y1 + h1, cs[2], ym, ln); L.line(s, cs[0], ym, cs[2], ym, ln); cs.forEach((q) => L.line(s, q, ym, q, y2, ln));
  [['开发集', 357, '方法比较'], ['测试集', 244, '结论确认'], ['留出集', 216, '独立复核']].forEach(([t, n, d], i) => { const xx = r.x + i * (sw + 0.12); L.rect(s, xx, y2, sw, h2, { fill: C.white, line: C.main, name: '评测集框' }); L.text(s, [{ text: t + ' ' + n + ' 类', options: { bold: true, color: C.main, breakLine: true } }, { text: d, options: { fontSize: F.small } }], xx, y2, sw, h2, { fontSize: F.small, align: 'center', wrap: false }); });

  // ── 评价指标（论文 3.5 节）──
  const q = L.panel(s, { x: xb, y: G.y0, w: wR, h: H, title: '评价指标' }), ac = (e) => ({ k: 'acc', c: '\u0304', e: [M.v(e)] }), H1 = 2.86;
  L.rect(s, q.x, q.y, q.w, H1, { fill: C.pale, name: '指标底' }); L.rect(s, q.x, q.y, 0.07, H1, { fill: C.orange, name: '指标色条' });
  const tx = q.x + 0.2, tw = q.w - 0.26;
  L.text(s, '行驶成功率', tx, q.y + 0.05, tw, 0.36, { fontSize: 20, bold: true, color: C.orange });
  L.text(s, ['存活至回合结束，', '且失效后沿指令方向的平均速度', '不低于指令速度的一半'].map((t, i) => ({ text: t, options: { breakLine: i < 2 } })), tx, q.y + 0.42, tw, 0.9);
  L.formula(s, [ac('v'), M.t(' ≥ 0.5 '), M.sup(ac('v'), M.t('cmd'))], tx, q.y + 1.33, tw, 0.48, { fontSize: 24 });
  L.formula(s, [ac('v')], tx, q.y + 1.82, 0.3, 0.34, { fontSize: 16, align: 'left' }); L.text(s, '：失效后沿指令方向的平均速度', tx + 0.17, q.y + 1.84, tw - 0.17, 0.32, { fontSize: F.small });
  L.formula(s, [M.sup(ac('v'), M.t('cmd'))], tx, q.y + 2.12, 0.62, 0.36, { fontSize: 16, align: 'left' }); L.text(s, '：同期平均指令速度', tx + 0.48, q.y + 2.15, tw - 0.48, 0.32, { fontSize: F.small });
  L.text(s, '（低于 0.2 m/s 时不检查速度条件）', tx, q.y + 2.47, tw, 0.32, { fontSize: F.small });
  const y3 = q.y + H1 + 0.08, H2 = q.y + q.h + 0.02 - y3;
  L.rect(s, q.x, y3, q.w, H2, { fill: C.pale, name: '指标底' }); L.rect(s, q.x, y3, 0.07, H2, { fill: C.main, name: '指标色条' });
  L.text(s, [{ text: '存活率', options: { bold: true, color: C.main, fontSize: 20 } }, { text: '（辅助指标）', options: { color: C.main, breakLine: true } }, { text: '机身、大腿等未触地，', options: { breakLine: true } }, { text: '回合结束时仍直立', options: {} }], tx, y3, tw, H2);
  L.conclude(s, ['以行驶成功率评价失效后继续行驶的能力，评测覆盖 ', L.num('817'), ' 个失效组合镜像类']);
};
