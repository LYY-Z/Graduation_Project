// 第 8 页：4.1 行驶成功率（论文 5.2 节表 5-1、5.7 节）
module.exports = function (pres, L) {
  const { C, F, G, P } = L;
  const s = L.slide({ nav: 3, title: '4.1 行驶成功率对比', claim: '失效 2、3 个电机时，共享网络的行驶成功率比对称网络高 8、10 个百分点' });
  const w = 9.95, h = L.pic(s, P.FIG8 + '/b_bars.png', G.x, G.y0, w, '三种网络在无失效与失效 1–4 个电机时的行驶成功率');
  L.text(s, '训练 1 万次迭代；开发集 357 类；误差线为各次独立训练的标准差（整机、对称、共享网络各 3、4、4 次）', G.x, G.y0 + h + 0.08, G.w, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
  // 与图中最右一组柱子同高
  const x = G.x + w + 0.35, W = G.x + G.w - x;
  L.text(s, '失效 4 个电机时', x, 3.94, W, 0.38, { fontSize: 20 });
  L.text(s, '共享网络为', x, 4.32, W, 0.38, { fontSize: 20 });
  L.text(s, '整机网络的', x, 4.7, W, 0.38, { fontSize: 20 });
  L.text(s, '2.07 倍', x, 5.1, W, 0.62, { fontSize: 32, bold: true, color: C.dark });
};
