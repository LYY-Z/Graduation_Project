// 第 11 页：4.3 训练效率对比（论文 5.4 节，图 5-3）
module.exports = function (pres, L) {
  const { C, G, P } = L;
  const s = L.slide({ nav: 3, title: '4.3 训练效率对比', purpose: '比较对称网络与共享网络达到同一行驶成功率所需的训练迭代' });
  const h = G.y1 - G.y0, wA = 6.3, p = L.panel(s, { x: G.x, y: G.y0, w: wA, h, title: '达到共享网络第 5000 次迭代水平所需的训练迭代' });
  L.pic(s, P.FIG10 + '/b_efficiency.png', p.x, p.y + 0.02, p.w, '达到共享网络第 5000 次迭代的水平所需的训练迭代');
  const x = G.x + wA + G.gap, q = L.panel(s, { x, y: G.y0, w: G.x + G.w - x, h, title: '学习曲线（失效 3 个电机）' });
  L.pic(s, P.FIG10 + '/b_curve.png', q.x, q.y + 0.02, q.w, '失效 3 个电机时行驶成功率随训练迭代次数的变化');
  L.rect(s, q.x, q.y + q.h - 0.44, q.w, 0.44, { fill: C.pale, name: '结论底', text: [{ text: '共享网络 1 万次', options: { color: C.orange } }, { text: ' ≈ ', options: { color: C.dark } }, { text: '对称网络 2.35 万次', options: { color: C.main } }], bold: true, fontSize: 20 });
  L.conclude(s, ['达到共享网络 5000 次的水平，对称网络约需 ', L.num('3.4–3.9'), ' 倍训练迭代']);
};
