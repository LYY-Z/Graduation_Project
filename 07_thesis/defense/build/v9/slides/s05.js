// 第 5 页：3.1 失效建模与评测方法（论文 3.2–3.5 节，式 3-1，表 3-2，图 3-4）
module.exports = function (pres, L) {
  const { C, F, G, D, M } = L;
  const s = L.slide({ nav: 2, title: '3.1 失效建模与评测方法', tag: '创新点 1', purpose: '建立电机失效模型，确定失效后行驶能力的评价指标与评测集' });
  const T = D.combos, y0 = G.y0, h = 3.14, wL = 8.0, xb = G.x + wL + G.gap;
  if (T.total !== 2516 || T.classes_total !== 1276 || T.dev_total !== 357 || T.test_total !== 244) throw new Error('第 5 页类数不符');

  // ── 失效模型与单回合时间线 ──
  const p = L.panel(s, { x: G.x, y: y0, w: wL, h, title: '失效模型与单回合时间线' });
  const u = p.w / 20, X = (t) => p.x + t * u, iw = 1.62, ih = iw * 630 / 750, iy = p.y, bar = iy + ih + 0.12, bh = 0.4;
  const pc = (f, x, c, t) => { L.pic(s, f, x, iy, iw, t); L.rect(s, x, iy, iw, ih, { line: c, lw: 1.5, name: '图框' }); };
  const ax = p.x + p.w - iw; pc('a_before.jpg', X(0), C.dark, '失效前的仿真画面'); pc('a_after.jpg', ax, C.red, '失效后的仿真画面');
  L.line(s, X(5), iy, X(5), bar - 0.02, { color: C.red, w: 3, head: true, name: '失效时刻' });
  const mx = X(5) + 0.14, mw = ax - 0.1 - mx, tj = M.sub('τ', 'j'), qd = M.sub(M.dot('q'), 'j'), kj = M.sub('κ', 'j');
  L.text(s, '1–4 个电机的输出力矩突变为零', mx, iy, mw, 0.34, { bold: true, color: C.red, align: 'center', wrap: false });
  L.formula(s, [tj, M.t(' = '), M.sub(M.t('clip'), M.t('DC')), M.t('('), kj, M.t(' '), M.ss('τ', 'j', M.t('PD')), M.t('; '), qd, M.t('),\u2002'), kj, M.t(' = 0')], mx, iy + 0.32, mw, 0.44, { fontSize: 20 });
  const mt = { italic: true, fontFace: 'Cambria Math' };
  L.text(s, [{ text: 'κ', options: mt }, { text: 'j', options: { ...mt, subscript: true } }, { text: '：强度系数；', options: {} }, { text: 'τ', options: mt }, { text: 'PD', options: { fontFace: 'Cambria Math', superscript: true } }, { text: '：PD 控制力矩', options: {} }], mx, iy + 0.78, mw, 0.28, { fontSize: F.small, align: 'center' });
  L.block(s, mx + mw / 2, iy + ih - 0.12, { len: mw - 0.3, th: 0.26, color: C.red });
  L.rect(s, X(0), bar, 5 * u, bh, { fill: C.light, line: C.dark, text: '正常行驶' });
  L.rect(s, X(5), bar, u, bh, { fill: C.white, line: C.dark, name: '过渡' });
  L.rect(s, X(6), bar, 14 * u, bh, { fill: C.main, line: C.dark, text: '计算失效后平均速度', bold: true, color: C.white });
  [[0, '0', 'left'], [5, '5 s', 'center'], [6, '6 s', 'center'], [20, '20 s', 'right']].forEach(([t, q, al]) => { const dx = t === 5 ? -0.14 : t === 6 ? 0.14 : 0; L.text(s, q, (al === 'left' ? X(t) : al === 'right' ? X(t) - 0.6 : X(t) - 0.3) + dx, bar + bh + 0.04, 0.6, 0.28, { fontSize: F.small, bold: t === 5, color: t === 5 ? C.red : C.ink, align: al }); });
  L.note(s, 'Isaac Lab 仿真；失效标志在失效时刻直接给定；红色为失效电机所带动的连杆', p.x, y0 + h - 0.32, p.w);

  // ── 评价指标（论文 3.5 节）──
  const q = L.panel(s, { x: xb, y: y0, w: G.x + G.w - xb, h, title: '评价指标' }), ac = (e) => ({ k: 'acc', c: '\u0304', e: [M.v(e)] }), H1 = 1.7;
  L.rect(s, q.x, q.y, q.w, H1, { fill: C.pale, name: '指标底' }); L.rect(s, q.x, q.y, 0.07, H1, { fill: C.orange, name: '指标色条' });
  const tx = q.x + 0.2, tw = q.w - 0.24;
  L.text(s, '行驶成功率', tx, q.y + 0.05, tw, 0.36, { fontSize: 20, bold: true, color: C.orange });
  L.text(s, '存活，且失效后平均速度满足', tx, q.y + 0.42, tw, 0.32, { wrap: false });
  L.formula(s, [ac('v'), M.t(' ≥ 0.5 '), M.sup(ac('v'), M.t('cmd'))], tx, q.y + 0.77, tw, 0.46, { fontSize: 22 });
  L.formula(s, [M.sup(ac('v'), M.t('cmd'))], tx, q.y + 1.26, 0.62, 0.36, { fontSize: 16, align: 'left' }); L.text(s, '：同期平均指令速度', tx + 0.52, q.y + 1.28, tw - 0.52, 0.34, { fontSize: F.small });
  const y2 = q.y + H1 + 0.1, H2 = q.y + q.h + 0.02 - y2;
  L.rect(s, q.x, y2, q.w, H2, { fill: C.pale, name: '指标底' }); L.rect(s, q.x, y2, 0.07, H2, { fill: C.main, name: '指标色条' });
  L.text(s, [{ text: '存活率', options: { bold: true, color: C.main, fontSize: 18 } }, { text: '（辅助指标）', options: { color: C.main, breakLine: true } }, { text: '机身、大腿等未触地且末步直立', options: {} }], tx, y2, tw, H2);

  // ── 组合与评测集（论文表 3-2）──
  const yb = y0 + h + 0.14, r = { x: G.x + G.pad, y: yb + G.labelH + 0.09, w: G.w - 2 * G.pad, h: 0.66 };
  L.panel(s, { x: G.x, y: yb, w: G.w, h: G.y1 - yb, title: '失效组合归并与评测集划分' });
  const cell = (x, w, a, b, o = {}) => { L.rect(s, x, r.y, w, r.h, { fill: o.fill || C.light, line: C.main, name: '组合框' }); L.text(s, [{ text: a, options: { fontSize: 20, bold: true, color: C.dark } }, ...(o.n ? [{ text: ' ' + o.n + ' 类', options: { fontSize: 20, bold: true, color: C.main } }] : []), { text: o.unit || '', options: { breakLine: true } }, { text: b, options: { fontSize: F.small } }], x, r.y, w, r.h, { align: 'center' }); };
  const act = (x, w, t) => { L.text(s, t, x, r.y, w, 0.3, { fontSize: F.small, bold: true, color: C.main, align: 'center', wrap: false }); L.block(s, x + w / 2, r.y + 0.47, { len: w - 0.24, th: 0.28 }); };
  const w1 = 1.7, wa = 1.42; let x = r.x;
  cell(x, w1, '2516', '1–4 个电机失效', { unit: ' 种组合' }); x += w1; act(x, wa, '镜像归并'); x += wa; cell(x, w1, '1276', '按失效个数分层', { unit: ' 类' }); x += w1; act(x, wa, '抽取 817 类'); x += wa;
  const sw = (r.x + r.w - x - 0.24) / 3;
  [['开发集', 357, '方法选择与比较'], ['测试集', 244, '方法确定后确认'], ['留出集', 216, '不用于方法选择']].forEach(([t, n, d], i) => cell(x + i * (sw + 0.12), sw, t, d, { n, fill: C.white }));
  L.conclude(s, ['以行驶成功率评价失效后继续行驶的能力，评测覆盖 ', L.num('817'), ' 个失效组合镜像类']);
};
