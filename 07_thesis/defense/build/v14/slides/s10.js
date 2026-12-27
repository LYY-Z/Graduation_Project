// 第 10 页：3.5 评测方法（论文 3.3、3.4 节，式 3-5、3-6，表 3-2，图 3-3）
module.exports = function (pres, L) {
  const { C, F, G, D, M, R } = L;
  const s = L.slide({ nav: 2, title: '3.5 评测方法' });
  const T = D.combos, hB = 1.34, hA = G.y1 - G.y0 - hB - G.vgap, wA = 7.1, xb = G.x + wA + G.gap;
  if (T.total !== 2516 || T.classes_total !== 1276 || T.dev_total !== 357 || T.test_total !== 244 || 357 + 244 + 216 !== 817) throw new Error('第 10 页类数不符');

  // ── 评测流程 ──
  const p = L.panel(s, { x: G.x, y: G.y0, w: wA, h: hA, title: '评测流程' }), iw = 1.86, ih = iw * 630 / 750, ax = p.x + p.w - iw, mw = p.w - 2 * iw;
  [['a_before.jpg', '失效前', p.x, C.dark], ['a_after.jpg', '失效后', ax, C.red]].forEach(([f, t, x, c]) => { L.pic(s, f, x, p.y, iw, t + '的仿真画面'); L.rect(s, x, p.y, iw, ih, { line: c, lw: 1.5, name: '图框' }); L.tag(s, t, x, p.y, 0.84, 0.32, { fill: c }); });
  L.text(s, [{ text: '第 5 s', options: { breakLine: true } }, { text: '1–4 个电机力矩突变为零', options: { breakLine: true } }, { text: '失效标志同时给定', options: {} }], p.x + iw, p.y + 0.02, mw, 0.94, { bold: true, color: C.red, align: 'center', wrap: false });
  L.block(s, p.x + p.w / 2, p.y + 1.24, { len: mw - 0.5, th: 0.38, color: C.red });
  // 时间条三段（示意，不按比例）；速度检查窗口为第 300–998 步，即 6–20 s
  const bar = p.y + ih + 0.24, bh = 0.4, sw3 = [1.75, 0.8, p.w - 2.55];
  let bx = p.x;
  [['正常行驶', C.light, C.ink, false], ['过渡', C.main3, C.ink, false], ['速度检查窗口', C.main, C.white, true]].forEach(([t, f, c, b], i) => { L.rect(s, bx, bar, sw3[i], bh, { fill: f, line: C.dark, text: t, bold: b, color: c, name: '时间条', wrap: false }); bx += sw3[i]; });
  [['0', p.x, 'left'], ['5 s', p.x + sw3[0] - 0.5, 'center'], ['6 s', p.x + sw3[0] + sw3[1] - 0.5, 'center'], ['20 s', p.x + p.w - 1, 'right']].forEach(([t, x, al], i) => L.text(s, t, x, bar + bh + 0.03, 1, 0.28, { fontSize: F.small, align: al, bold: i === 1, color: i === 1 ? C.red : C.ink }));

  // ── 评价指标 ──
  const q = L.panel(s, { x: xb, y: G.y0, w: G.x + G.w - xb, h: hA, title: '评价指标' }), ac = (e) => ({ k: 'acc', c: '\u0304', e: [M.v(e)] }), tx = q.x + 0.12, tw = q.w - 0.2, v = M.v, m = M.t;
  const B = (t, c) => ({ text: t, options: { bold: true, color: c || C.dark } }), n = (t, b) => ({ text: t, options: { breakLine: !!b } }), rule = (y) => L.rect(s, q.x, y, q.w, 0.012, { fill: C.rule, name: '分隔线' });
  L.text(s, [B('存活率'), n('：全程机身等部位未触地，', true), n('且结束时直立')], tx, q.y - 0.02, tw, 0.6, { wrap: false });
  rule(q.y + 0.66);
  L.text(s, [B('行驶成功率', C.orange), n('：存活，且')], tx, q.y + 0.74, 2.4, 0.4, { wrap: false });
  L.formula(s, [ac('v'), m(' ≥ 0.5 '), M.sup(ac('v'), m('cmd'))], tx + 2.62, q.y + 0.74, tw - 2.62, 0.4, { fontSize: 20, align: 'left' });
  L.text(s, [{ text: 'v\u0304', options: { italic: true, fontFace: 'Cambria Math' } }, n('：失效后沿指令方向的平均速度')], tx, q.y + 1.15, tw, 0.3, { fontSize: F.small, wrap: false });
  rule(q.y + 1.53);
  L.text(s, [B('汇总方式'), n('：各类行驶成功率的平均')], tx, q.y + 1.6, tw, 0.32, { wrap: false });
  const Ck = M.sub(m('𝒞'), 'k'), fw = 2.05;
  L.formula(s, [M.sub('D', 'k'), m(' = '), M.frac(m('1'), [m('|'), Ck, m('|')]), M.sum([v('C'), m('∈'), Ck], m('\u200b'))], tx, q.y + 1.94, fw, 0.7, { fontSize: 18, align: 'left' });
  L.text(s, [{ text: '（类 ', options: {} }, { text: 'C', options: { italic: true, fontFace: 'Cambria Math' } }, { text: ' 的成功回合比例）', options: {} }], tx + 1.54, q.y + 2.03, tw - 1.54, 0.4, { wrap: false });

  // ── 评测集（论文表 3-2）──
  const r = L.panel(s, { x: G.x, y: G.y1 - hB, w: G.w, h: hB, title: '评测集' }), h = 0.74, y = r.y + (r.h - h) / 2, my = y + h / 2;
  const box = (x, w, a, n, b) => L.rect(s, x, y, w, h, { fill: C.light, line: C.main, name: '组合框', wrap: false, text: [{ text: a, options: {} }, { text: n, options: { fontSize: 22, bold: true, color: C.dark } }, { text: ' ' + b[0], options: { breakLine: b.length > 1 } }, { text: b[1] || '', options: {} }].filter((v) => v.text) });
  const act = (x, w, t) => { L.text(s, t, x, my - 0.37, w, 0.28, { fontSize: F.small, bold: true, color: C.main, align: 'center', wrap: false }); L.block(s, x + w / 2, my + 0.06, { len: w - 0.24, th: 0.24 }); };
  const ws = [1.3, 1.3, 1.3], wa = 1.15, sg = 0.12, wb = 0.26; let x = r.x;
  box(x, ws[0], '', '2516', ['种', '失效组合']); x += ws[0]; act(x, wa, '镜像归并'); x += wa; box(x, ws[1], '', '1276', ['个', '镜像类']); x += ws[1]; act(x, wa, '分层抽取'); x += wa; box(x, ws[2], '', '817', ['类', '参与评测']); x += ws[2] + 0.12;
  s.addShape(R.leftBrace, { x, y, w: wb, h, line: { color: C.main, width: 2 }, objectName: '划分括号' }); x += wb + 0.12;
  const sw = (r.x + r.w - x - 2 * sg) / 3;
  [['开发集', 357, '方法选择与比较'], ['测试集', 244, '确认评测'], ['留出集', 216, '不用于方法选择']].forEach(([t, c, d], i) => L.rect(s, x + i * (sw + sg), y, sw, h, { fill: C.white, line: C.main, name: '评测集框', wrap: false, text: [{ text: t, options: { bold: true, color: C.main } }, { text: ' ' + c + ' 类', options: { breakLine: true } }, { text: d, options: { fontSize: F.small } }] }));
  L.conclude(s, ['以行驶成功率评价失效后继续行驶的能力，评测覆盖 ', L.num('817'), ' 个失效组合镜像类']);
};
