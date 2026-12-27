// 第 11 页：4.2 行驶成功率对比（论文 5.1、5.2 节，表 5-1）。右侧给出对比网络与指标，替代单独的实验设置页
module.exports = function (pres, L) {
  const { C, F, G, P, NET } = L, n = (t, o) => ({ text: t, options: { ...o } });
  const s = L.slide({ nav: 3, title: '4.2 行驶成功率对比' });
  const h = G.y1 - G.y0, wA = 8.6, p = L.panel(s, { x: G.x, y: G.y0, w: wA, h, title: '三种网络的行驶成功率（训练 1 万次迭代）' });
  L.pic(s, P.FIG14 + '/b_bars.png', p.x, p.y + 0.04, p.w, '三种网络在无失效与失效 1–4 个电机时的行驶成功率');
  const x = G.x + wA + G.gap, w = G.x + G.w - x, h1 = 3.0, q = L.panel(s, { x, y: G.y0, w, h: h1, title: '共享网络的提升' }), g = 0.1, u = (q.h - 2 * g) / 3;
  if (!(0.244 / 0.118 > 2.05)) throw new Error('倍数不符');
  [['失效 2 个', '+8', ' 个百分点', '高于对称网络'], ['失效 3 个', '+10', ' 个百分点', '高于对称网络'], ['失效 4 个', '2.1', ' 倍', '为整机网络的']].forEach(([a, k, e, d], i) => { const y = q.y + i * (u + g); L.rect(s, q.x, y, q.w, u, { fill: C.pale, name: '提升底' }); L.text(s, [n(a, { bold: true, color: C.dark, breakLine: true }), n(d, { fontSize: F.small })], q.x + 0.1, y, 1.75, u, { wrap: false, fontSize: F.small }); L.text(s, [n(k, { bold: true, fontSize: 26, color: C.orange }), n(e, { bold: true, fontSize: F.small, color: C.orange })], q.x + 1.4, y, q.w - 1.48, u - 0.24, { align: 'right', wrap: false }); });
  // 存活率（论文 5.3 节）：失效 2、3 个电机时共享与对称网络之差为 −0.004、+0.001
  const r = L.panel(s, { x, y: G.y0 + h1 + G.vgap, w, h: h - h1 - G.vgap, title: '提升的来源' });
  L.text(s, [n('与对称网络直立能力相当', { fontSize: F.small, breakLine: true }), n('失效后更能跟随速度指令', { bold: true, color: C.orange })], r.x, r.y, r.w, r.h, { align: 'center', wrap: false, lineSpacingMultiple: 1.3 });
  L.conclude(s, ['失效 2、3 个电机时，共享网络比对称网络高 ', L.num('8'), '、', L.num('10'), ' 个百分点']);
};
