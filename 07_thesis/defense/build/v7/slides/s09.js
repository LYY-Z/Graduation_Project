// 第 9 页：4.3 训练效率（论文 5.4 节；机理一句见 4.1 节）
module.exports = function (pres, L) {
  const { C, F, G, P } = L;
  const s = L.slide({ nav: 3, title: '4.3 训练效率', purpose: '达到共享网络第 5000 次迭代的行驶成功率，对称网络需要多少次训练迭代' });
  const h = L.pic(s, P.FIG7 + '/b_efficiency.png', G.x, G.y0 + 0.1, 7.7, '达到共享网络第 5000 次迭代的水平所需的训练迭代');
  L.text(s, '倍数由相邻评测点线性插值得到；共享、对称网络各 3 次独立训练', G.x, G.y0 + h + 0.18, 7.7, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
  const x = 8.75, w = G.x + G.w - x, p = L.panel(s, { x, y: G.y0 + 0.05, w, h: G.y1 - G.y0 - 0.1, title: '共享网络的样本利用' }), g = 0.1, bw = (p.w - 3 * g) / 4;
  const y0 = p.y + 0.2, y1 = y0 + 1.6;
  ['左前', '右前', '左后', '右后'].forEach((t, i) => { const X = p.x + i * (bw + g); L.rect(s, X, y0, bw, 0.72, { fill: C.light, line: C.main, text: [{ text: t + '腿', options: { breakLine: true } }, { text: '样本' }], name: '腿' }); });
  L.block(s, p.x + p.w / 2 - 0.62, (y0 + 0.72 + y1) / 2, { dir: 'down', len: 0.66, th: 0.46 });
  L.text(s, '共同更新', p.x + p.w / 2 - 0.26, y0 + 0.91, 1.4, 0.5, { fontSize: 20, bold: true, color: C.main });
  L.rect(s, p.x, y1, p.w, 0.62, { fill: C.orange, color: C.white, bold: true, fontSize: 20, text: '同一组网络参数', name: '参数' });
  L.text(s, ['同类失效的经验', '可在各腿之间复用'].map((t, i) => ({ text: t, options: { breakLine: !i } })), p.x, y1 + 0.72, p.w, p.y + p.h - y1 - 0.72, { fontSize: 20, bold: true, color: C.dark, align: 'center' });
  L.conclude(s, ['达到共享网络第 5000 次迭代的水平，对称网络约需 ', L.num('3.4–3.9'), ' 倍的训练迭代']);
};
