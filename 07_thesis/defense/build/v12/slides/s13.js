// 第 13 页：4.4 性能提升来源分析（论文 4.5 节变体定义、5.5 节，表 5-3、5-4）
module.exports = function (pres, L) {
  const { C, F, G, P } = L;
  const s = L.slide({ nav: 3, title: '4.4 性能提升来源分析', purpose: '通过统一输入对照与结构消融，分析共享网络性能提升的来源' });
  const [a, b] = L.cols([1, 1]), B = (t, c) => ({ text: t, options: { bold: true, color: c || C.dark } }), n = (t) => ({ text: t, options: {} });
  const HT = 0.98, bot = (p, t) => L.rect(s, p.x, p.y + p.h - 0.42, p.w, 0.44, { fill: C.pale, color: C.dark, bold: true, name: '结论底', text: t });
  const chart = (p, f, alt) => { const w = 5.7; L.pic(s, P.FIG12 + '/' + f, p.x + (p.w - w) / 2, p.y + p.h - 0.42 - 1.68, w, alt); };

  // ── 左：统一输入对照 ──
  const p = L.panel(s, { ...a, title: '统一输入对照（开发集，失效 2、3 个电机）' });
  const bx = (t, x, y, w, c, f, tc) => L.rect(s, x, y, w, 0.38, { fill: f, line: c, lw: 1.25, text: t, fontSize: F.small, color: tc || C.ink, bold: !!tc, wrap: false, name: '框' });
  const go = (x1, y, x2, c) => L.line(s, x1, y, x2, y, { color: c || C.dark, w: 2, head: true });
  const xn = p.x + 2.14, wc = 0.96, wn = 1.02, xo = p.x + p.w - wn;
  [['对称网络', C.main, 1], ['统一输入对称网络', C.orange, 0]].forEach(([t, c, enc], i) => {
    const y = p.y + 0.02 + i * 0.5, m = y + 0.19;
    L.text(s, t, p.x, y, 1.95, 0.38, { bold: true, color: i ? C.orange : C.main, wrap: false });
    bx('条件向量', xn, y, wc, C.dark, C.white);
    if (enc) { bx('编码器', xn + wc + 0.28, y, 0.78, C.dark, C.light); go(xn + wc, m, xn + wc + 0.28); go(xn + wc + 1.06, m, xo); } else { go(xn + wc, m, xo, C.orange); L.text(s, '直接读取', xn + wc, y - 0.1, xo - xn - wc, 0.28, { fontSize: F.small, bold: true, color: C.orange, align: 'center' }); }
    bx('对称网络', xo, y, wn, C.main, C.main, C.white);
  });
  L.text(s, '对称网络改用与共享网络相同的输入方式（直接读取部署条件向量）和探索噪声设置', p.x, p.y + HT + 0.08, p.w, 0.62);
  chart(p, 'b_fair.png', '共享网络减去统一输入对称网络的行驶成功率之差：失效 2 个电机 +4.0，失效 3 个电机 +5.1 个百分点');
  bot(p, '输入方式统一后，共享网络仍高 4.0、5.1 个百分点');

  // ── 右：结构消融（左后腿视角下各类关节量内部的腿顺序，论文图 4-2）──
  const q = L.panel(s, { ...b, title: '结构消融（开发集，失效 2、3 个电机）' }), cw = 0.76, xs = q.x + q.w - 4 * cw;
  [['共享网络（完整）', ['左后', '右后', '左前', '右前'], 0], ['取消前后换位', ['左前', '右前', '左后', '右后'], 2]].forEach(([t, o, me], i) => {
    const y = q.y + 0.02 + i * 0.5;
    L.text(s, t, q.x, y, xs - q.x - 0.1, 0.38, { bold: true, color: i ? C.dark : C.orange, wrap: false });
    o.forEach((g, j) => L.rect(s, xs + j * cw + 0.03, y, cw - 0.06, 0.38, { fill: j === me ? C.orange : C.white, line: j === me ? C.orange : C.gray, lw: 1.25, text: g, bold: j === me, color: j === me ? C.white : C.ink, wrap: false, name: '腿顺序' }));
  });
  L.text(s, [B('取消前后换位：'), n('后腿不换到前腿视角，本腿由位置 1 变为位置 3（以左后腿为例）')], q.x, q.y + HT + 0.08, q.w, 0.62);
  chart(q, 'b_flip.png', '取消前后换位后行驶成功率的变化：失效 2 个电机 −4.8，失效 3 个电机 −6.4 个百分点');
  bot(q, '取消前后换位，行驶成功率下降 4.8、6.4 个百分点');
  L.conclude(s, '输入方式统一后共享网络仍然占优，前后换位是观测对齐中起作用的环节');
};
