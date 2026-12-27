// 第 12 页：4.3 训练效率对比（论文 5.4 节，图 5-3）
module.exports = function (pres, L) {
  const { C, G, P } = L;
  const s = L.slide({ nav: 3, title: '4.3 训练效率对比', purpose: '比较共享网络与对称网络达到相同行驶成功率所需的训练迭代次数' });
  const h = G.y1 - G.y0, wA = 6.95, p = L.panel(s, { x: G.x, y: G.y0, w: wA, h, labelSize: 16, title: '达到共享网络第 5000 次迭代水平所需的训练迭代次数（开发集）' });
  L.pic(s, P.FIG12 + '/b_efficiency.png', p.x, p.y + 0.02, p.w, '达到共享网络第 5000 次迭代的水平所需的训练迭代次数');
  const x = G.x + wA + G.gap, q = L.panel(s, { x, y: G.y0, w: G.x + G.w - x, h, labelSize: 16, title: '学习曲线（失效 3 个电机，各次训练均值）' });
  L.pic(s, P.FIG12 + '/b_curve.png', q.x, q.y + 0.02, q.w, '失效 3 个电机时行驶成功率随训练迭代次数的变化');
  L.rect(s, q.x, q.y + q.h - 0.66, q.w, 0.7, { fill: C.pale, color: C.dark, name: '结论底', text: [{ text: '共享网络训练 1 万次迭代，与对称网络', options: { breakLine: true } }, { text: '训练 2.35 万次迭代的行驶成功率相当', options: {} }], bold: true, fontSize: 18 });
  L.conclude(s, ['达到相同行驶成功率，对称网络约需共享网络 ', L.num('3.4–3.9'), ' 倍的训练迭代次数']);
};
