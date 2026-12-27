// 第 6 页：3.1 失效建模与评测方法（论文 3.2、3.4、3.5 节，式 3-1，表 3-2，图 3-3）
module.exports = function (pres, L) {
  const { C, F, G, D, M, R } = L;
  const s = L.slide({ nav: 2, title: '3.1 失效建模与评测方法' });
  const T = D.combos, hB = 1.56, hA = G.y1 - G.y0 - hB - G.vgap, wA = 7.2, xb = G.x + wA + G.gap;
  if (T.total !== 2516 || T.classes_total !== 1276 || T.dev_total !== 357 || T.test_total !== 244 || 357 + 244 + 216 !== 817) throw new Error('第 6 页类数不符');

  // ── 失效模型 ──
  const p = L.panel(s, { x: G.x, y: G.y0, w: wA, h: hA, title: '失效模型' }), iw = 1.9, ih = iw * 630 / 750, ax = p.x + p.w - iw, mw = p.w - 2 * iw;
  [['a_before.jpg', '失效前', p.x, C.dark], ['a_after.jpg', '失效后', ax, C.red]].forEach(([f, t, x, c]) => { L.pic(s, f, x, p.y, iw, t + '的仿真画面'); L.rect(s, x, p.y, iw, ih, { line: c, lw: 1.5, name: '图框' }); L.tag(s, t, x, p.y, 0.84, 0.32, { fill: c }); });
  L.text(s, [{ text: '第 5 s', options: { breakLine: true } }, { text: '1–4 个电机力矩突变为零', options: {} }], p.x + iw, p.y + 0.12, mw, 0.66, { bold: true, color: C.red, align: 'center', wrap: false });
  L.block(s, p.x + p.w / 2, p.y + 1.06, { len: mw - 0.5, th: 0.38, color: C.red });
  const bar = p.y + ih + 0.2, bh = 0.38, w5 = p.w / 4;
  L.rect(s, p.x, bar, w5, bh, { fill: C.light, line: C.dark, text: '正常行驶', name: '时间条' });
  L.rect(s, p.x + w5, bar, p.w - w5, bh, { fill: C.main, line: C.dark, text: '失效后行驶', bold: true, color: C.white, name: '时间条' });
  [['0', p.x, 'left'], ['5 s', p.x + w5 - 0.5, 'center'], ['20 s', p.x + p.w - 1, 'right']].forEach(([t, x, al], i) => L.text(s, t, x, bar + bh + 0.03, 1, 0.28, { fontSize: F.small, align: al, bold: i === 1, color: i === 1 ? C.red : C.ink }));

  // ── 评价指标 ──
  const q = L.panel(s, { x: xb, y: G.y0, w: G.x + G.w - xb, h: hA, title: '评价指标' }), ac = (e) => ({ k: 'acc', c: '\u0304', e: [M.v(e)] }), tx = q.x + 0.12, tw = q.w - 0.2;
  L.text(s, '行驶成功率', tx, q.y, tw, 0.36, { fontSize: 20, bold: true, color: C.orange });
  L.text(s, '回合结束时仍直立，且', tx, q.y + 0.42, tw, 0.32);
  L.formula(s, [ac('v'), M.t(' ≥ 0.5 '), M.sup(ac('v'), M.t('cmd'))], tx, q.y + 0.8, tw, 0.5, { fontSize: 28 });
  L.text(s, '失效后平均速度不低于指令速度的一半', tx, q.y + 1.36, tw, 0.32, { wrap: false });
  L.rect(s, q.x, q.y + 1.9, q.w, 0.012, { fill: C.rule, name: '分隔线' });
  L.text(s, [{ text: '存活率', options: { bold: true, color: C.dark } }, { text: '：回合结束时仍直立', options: {} }], tx, q.y + 2.02, tw, 0.36);

  // ── 评测集（论文表 3-2）──
  const r = L.panel(s, { x: G.x, y: G.y1 - hB, w: G.w, h: hB, title: '评测集' }), h = 0.74, y = r.y + (r.h - h) / 2, my = y + h / 2;
  const box = (x, w, a, n, b) => { L.rect(s, x, y, w, h, { fill: C.light, line: C.main, name: '组合框' }); L.text(s, [{ text: a, options: { bold: true, color: C.dark } }, { text: n, options: { fontSize: 22, bold: true, color: C.dark } }, { text: b, options: {} }].filter((v) => v.text), x, y, w, h, { align: 'center', wrap: false }); };
  const act = (x, w, t) => { L.text(s, t, x, my - 0.37, w, 0.28, { fontSize: F.small, bold: true, color: C.main, align: 'center', wrap: false }); L.block(s, x + w / 2, my + 0.06, { len: w - 0.24, th: 0.24 }); };
  const ws = [2.3, 2.05, 1.75], wa = 1.15, sg = 0.12, wb = 0.26; let x = r.x;
  box(x, ws[0], '', '2516', ' 种失效组合'); x += ws[0]; act(x, wa, '镜像归并'); x += wa; box(x, ws[1], '', '1276', ' 个镜像类'); x += ws[1]; act(x, wa, '分层抽取'); x += wa; box(x, ws[2], '评测 ', '817', ' 类'); x += ws[2] + 0.12;
  s.addShape(R.leftBrace, { x, y, w: wb, h, line: { color: C.main, width: 2 }, objectName: '划分括号' }); x += wb + 0.12;
  const sw = (r.x + r.w - x - 2 * sg) / 3;
  [['开发集', 357], ['测试集', 244], ['留出集', 216]].forEach(([t, n], i) => L.rect(s, x + i * (sw + sg), y, sw, h, { fill: C.white, line: C.main, name: '评测集框', wrap: false, text: [{ text: t, options: { bold: true, color: C.main, breakLine: true } }, { text: n + ' 类', options: {} }] }));
  L.conclude(s, ['以行驶成功率评价失效后继续行驶的能力，评测覆盖 ', L.num('817'), ' 个失效组合镜像类']);
};
