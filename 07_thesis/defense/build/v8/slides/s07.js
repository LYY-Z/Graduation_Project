// 第 7 页：3.3 评测方法（论文 3.4、3.5 节，图 3-4）
module.exports = function (pres, L) {
  const { C, G, D, M } = L;
  const s = L.slide({ nav: 2, title: '3.3 评测方法', claim: '第 5 秒令 1–4 个电机突然失效，以行驶成功率评价失效后的行驶能力' });
  if (D.combos.dev_total !== 357 || D.combos.test_total !== 244 || D.combos.total !== 2516 || D.combos.classes_total !== 1276) throw new Error('第 7 页类数不符');
  const u = G.w / 20, X = (t) => G.x + t * u, iy = 2.15, iw = 2.9, ih = iw * 630 / 750, bar = 4.95, bh = 0.62, ax = 5.42;
  // ── 失效前后两帧与失效时刻 ──
  L.pic(s, 'a_before.jpg', G.x, iy, iw, '失效前的仿真画面'); L.pic(s, 'a_after.jpg', ax, iy, iw, '失效后的仿真画面，红色为失效电机');
  L.line(s, X(5), iy, X(5), bar - 0.03, { color: C.red, w: 6, head: true, name: '失效时刻' });
  L.text(s, [{ text: '1–4 个电机', options: { breakLine: true } }, { text: '突然失效', options: {} }], X(5) + 0.2, iy + 0.6, 1.62, 0.9, { fontSize: 22, bold: true, color: C.red });
  // ── 时间线 ──
  L.rect(s, X(0), bar, 5 * u, bh, { fill: C.main3, text: '正常行驶', fontSize: 20, color: C.dark, bold: true, name: '时间线' });
  L.rect(s, X(5), bar, 15 * u, bh, { fill: C.main, text: '失效后', fontSize: 20, bold: true, color: C.white, name: '时间线' });
  [[0, '0', 'left'], [5, '5 s', 'center'], [20, '20 s', 'right']].forEach(([t, q, al]) => L.text(s, q, al === 'left' ? X(t) : al === 'right' ? X(t) - 0.9 : X(t) - 0.45, bar + bh + 0.06, 0.9, 0.36, { fontSize: 20, bold: t === 5, color: t === 5 ? C.red : C.ink, align: al }));
  L.text(s, '2516 种组合按左右镜像归并为 1276 类，评测其中 817 类（开发集 357、测试集 244、留出集 216）', G.x, 6.48, G.w, 0.38, { fontSize: 20, align: 'center' });
  L.text(s, 'Isaac Lab 仿真，单个回合 20 s；失效标志在失效时刻直接给定', X(5) + 0.6, bar + bh + 0.06, 15 * u - 1.6, 0.36, { fontSize: 18, color: C.sub, align: 'center' });
  // ── 评价指标（论文 3.5 节，式 3-4、3-5）──
  const mx = 8.75, mw = G.x + G.w - mx, bar_ = (e) => ({ k: 'acc', c: '\u0304', e: [M.v(e)] }), vc = M.sup(bar_('v'), M.t('cmd'));
  L.text(s, '行驶成功率', mx, iy - 0.04, mw, 0.5, { fontSize: 28, bold: true, color: C.main });
  L.text(s, '保持直立，且失效后平均速度', mx, iy + 0.52, mw, 0.4, { fontSize: 20 });
  L.formula(s, [bar_('v'), M.t(' ≥ 0.5 '), vc], mx, iy + 1.0, mw, 0.6, { fontSize: 26, align: 'left' });
  L.text(s, [{ text: 'v\u0304', options: { italic: true, fontFace: 'Cambria Math' } }, { text: '：失效后 1 s 至回合结束沿指令', options: { breakLine: true } }, { text: '方向的平均速度', options: { breakLine: true } }, { text: 'v\u0304', options: { italic: true, fontFace: 'Cambria Math' } }, { text: 'cmd', options: { superscript: true, fontFace: 'Cambria Math' } }, { text: '：同期平均指令速度', options: {} }], mx, iy + 1.62, mw, 0.96, { fontSize: 18, color: C.sub });
};
