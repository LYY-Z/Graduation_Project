// 第 14 页：4.4 性能提升来源分析（论文 4.5 节变体定义、5.5 节，表 5-3、5-4）。左右两个面板结构相同：两行示意 → 差值柱状图 → 面板结论
module.exports = function (pres, L) {
  const { C, F, G, P } = L;
  const s = L.slide({ nav: 3, title: '4.4 性能提升来源分析' });
  const [a, b] = L.cols([1, 1]), bh = 0.44, Y = (p, i) => p.y + 0.08 + i * 0.64;
  const bot = (p, t) => L.rect(s, p.x - 0.08, p.y + p.h - 0.5, p.w + 0.16, 0.54, { fill: C.pale, color: C.dark, bold: true, wrap: false, name: '结论底', text: t });
  const chart = (p, f, alt) => { const w = 5.7, h = w * 1.92 / 5.7, t = p.y + 1.16, e = p.y + p.h - 0.52; L.pic(s, P.FIG14 + '/' + f, p.x + (p.w - w) / 2, (t + e - h) / 2 + 0.04, w, alt); };

  // ── 左：统一输入对照 ──
  const p = L.panel(s, { ...a, title: '统一输入对照' });
  const bx = (t, x, y, w, c, f, tc) => L.rect(s, x, y, w, bh, { fill: f, line: c, lw: 1.25, text: t, fontSize: F.small, color: tc || C.ink, bold: !!tc, wrap: false, name: '框' });
  const go = (x1, y, x2, c) => L.line(s, x1, y, x2, y, { color: c || C.dark, w: 2, head: true });
  const xn = p.x + 2.16, wc = 1.02, wn = 1.06, xo = p.x + p.w - wn, we = 0.8, xe = (xn + wc + xo - we) / 2;
  [['对称网络', C.main, 1], ['统一输入对称网络', C.orange, 0]].forEach(([t, c, enc], i) => {
    const y = Y(p, i), m = y + bh / 2;
    L.text(s, t, p.x, y, 2.05, bh, { bold: true, color: c, wrap: false });
    bx('条件向量', xn, y, wc, C.dark, C.white);
    if (enc) { bx('编码器', xe, y, we, C.dark, C.light); go(xn + wc, m, xe); go(xe + we, m, xo); } else { go(xn + wc, m, xo, C.orange); L.text(s, '直接读取', xn + wc, m - 0.32, xo - xn - wc, 0.28, { fontSize: F.small, bold: true, color: C.orange, align: 'center' }); }
    bx('对称网络', xo, y, wn, C.main, C.main, C.white);
  });
  chart(p, 'b_fair.png', '共享网络减去统一输入对称网络的行驶成功率之差：失效 2 个电机 +4.0，失效 3 个电机 +5.1 个百分点');
  bot(p, '输入与探索噪声设置相同，仍高 4.0、5.1 个百分点');

  // ── 右：结构消融（左后腿视角下各类关节量内部的腿顺序，论文图 4-2）──
  const q = L.panel(s, { ...b, title: '结构消融' }), cw = 0.8, xs = q.x + q.w - 4 * cw;
  [['共享网络（完整）', ['左后', '右后', '左前', '右前'], 0], ['取消前后换位', ['左前', '右前', '左后', '右后'], 2]].forEach(([t, o, me], i) => {
    const y = Y(q, i);
    L.text(s, t, q.x, y, xs - q.x - 0.1, bh, { bold: true, color: i ? C.dark : C.orange, wrap: false });
    o.forEach((g, j) => L.rect(s, xs + j * cw + 0.08, y, cw - 0.08, bh, { fill: j === me ? C.orange : C.white, line: j === me ? C.orange : C.gray, lw: 1.25, text: g, fontSize: F.small, bold: j === me, color: j === me ? C.white : C.ink, wrap: false, name: '腿顺序' }));
  });
  L.text(s, '以左后腿视角为例', q.x, Y(q, 1) + bh + 0.02, 2.2, 0.28, { fontSize: F.small });
  chart(q, 'b_flip.png', '取消前后换位后行驶成功率的变化：失效 2 个电机 −4.8，失效 3 个电机 −6.4 个百分点');
  bot(q, '取消前后换位，行驶成功率下降 4.8、6.4 个百分点');
  L.conclude(s, '输入设置统一后仍高 4.0、5.1 个百分点，前后换位有助于提升行驶成功率');
};
