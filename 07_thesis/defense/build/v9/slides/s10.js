// 第 10 页：4.3 训练效率对比（论文 5.4 节；右侧为 5.7 节的可能解释）
module.exports = function (pres, L) {
  const { C, F, G, P } = L;
  const s = L.slide({ nav: 3, title: '4.3 训练效率对比', purpose: '比较对称网络与共享网络达到同一行驶成功率水平所需的训练迭代次数' });
  const h = G.y1 - G.y0, wA = 8.0, p = L.panel(s, { x: G.x, y: G.y0, w: wA, h, title: '达到共享网络第 5000 次迭代水平所需的训练迭代' });
  const ph = L.pic(s, P.FIG9 + '/b_efficiency.png', p.x, p.y + 0.02, p.w, '达到共享网络第 5000 次迭代的水平所需的训练迭代');
  L.note(s, '开发集；两种网络各取 3 次独立训练的均值；倍数由相邻评测点线性插值得到', p.x, p.y + p.h - 0.24, p.w);
  const x = G.x + wA + G.gap, q = L.panel(s, { x, y: G.y0, w: G.x + G.w - x, h, title: '共享网络的样本利用' }), g = 0.1, bw = (q.w - 3 * g) / 4;
  L.text(s, '训练效率较高的可能解释', q.x, q.y - 0.04, q.w, 0.32, { color: C.sub, align: 'center' });
  const y0 = q.y + 0.36, y1 = y0 + 1.36;
  ['左前', '右前', '左后', '右后'].forEach((t, i) => L.rect(s, q.x + i * (bw + g), y0, bw, 0.7, { fill: C.light, line: C.main, text: [{ text: t + '腿', options: { breakLine: true } }, { text: '样本' }], name: '腿' }));
  L.block(s, q.x + q.w / 2 - 0.62, (y0 + 0.7 + y1) / 2, { dir: 'down', len: 0.52, th: 0.42 });
  L.text(s, '共同更新', q.x + q.w / 2 - 0.28, (y0 + 0.7 + y1) / 2 - 0.2, 1.4, 0.4, { bold: true, color: C.main });
  L.rect(s, q.x, y1, q.w, 0.52, { fill: C.orange, color: C.white, bold: true, fontSize: 20, text: '同一组网络参数', name: '参数' });
  const y2 = y1 + 0.66, H = q.y + q.h - y2;
  L.rect(s, q.x, y2, q.w, H, { fill: C.pale, name: '说明底' });
  L.bullets(s, ['每个控制步为同一组参数提供四条腿的样本', '同类失效的经验可跨腿复用'], q.x + 0.12, y2, q.w - 0.2, H, { valign: 'middle', space: 3 });
  L.conclude(s, ['达到共享网络第 5000 次迭代的行驶成功率，对称网络约需 ', L.num('3.4–3.9'), ' 倍的训练迭代次数']);
};
