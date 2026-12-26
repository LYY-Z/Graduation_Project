// 第 10 页：4.3 训练效率（论文 5.4 节）
module.exports = function (pres, L) {
  const { C, F, G, P } = L;
  const s = L.slide({ nav: 3, title: '4.3 训练效率对比', claim: '达到共享网络第 5000 次迭代的行驶成功率，对称网络约需 3.4–3.9 倍的训练迭代' });
  const w = 10.4, x = G.x + (G.w - w) / 2, h = L.pic(s, P.FIG8 + '/b_efficiency.png', x, G.y0, w, '达到共享网络第 5000 次迭代的水平所需的训练迭代');
  L.text(s, '开发集，两种网络各取 3 次独立训练的均值；倍数由相邻评测点线性插值得到', x, G.y0 + h + 0.1, w, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
};
