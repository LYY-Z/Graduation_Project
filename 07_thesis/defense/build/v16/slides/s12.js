// 第 12 页：4.3 训练效率与消融实验（论文 5.4、5.5 节，图 5-3，表 5-3、5-4）
module.exports = function (pres, L) {
  const { C, F, G, P } = L, n = (t, o) => ({ text: t, options: { ...o } });
  const s = L.slide({ nav: 3, title: '4.3 训练效率与消融实验' });
  const h = G.y1 - G.y0, wA = 6.9, p = L.panel(s, { x: G.x, y: G.y0, w: wA, h, labelSize: 16, title: '训练效率：达到共享网络 5000 次迭代水平所需的迭代次数' });
  L.pic(s, P.FIG13 + '/b_efficiency.png', p.x, p.y + 0.04, p.w, '达到共享网络第 5000 次迭代的水平所需的训练迭代次数');
  const x = G.x + wA + G.gap, w = G.x + G.w - x, u = (h - G.vgap) / 2;
  [['消融一：统一输入与探索噪声', '共享网络仍高于对称网络', ['+4.0', '+5.1'], '说明网络结构本身有效', C.orange], ['消融二：取消前后换位', '共享网络的行驶成功率下降', ['−4.8', '−6.4'], '说明前后换位有效', C.red]].forEach(([t, d, v, e, c], i) => {
    const q = L.panel(s, { x, y: G.y0 + i * (u + G.vgap), w, h: u, title: t }), g = 0.2, bw = (q.w - g) / 2, by = q.y + 0.38, bh = q.h - 0.8;
    L.text(s, d + '（百分点）', q.x, q.y - 0.02, q.w, 0.34, { align: 'center', wrap: false });
    v.forEach((k, j) => L.rect(s, q.x + j * (bw + g), by, bw, bh, { fill: C.pale, name: '数值', wrap: false, text: [n('失效 ' + (j + 2) + ' 个  ', { fontSize: F.small }), n(k, { fontSize: 28, bold: true, color: c })] }));
    L.text(s, e, q.x, q.y + q.h - 0.36, q.w, 0.36, { bold: true, color: C.dark, align: 'center', wrap: false });
  });
  L.conclude(s, ['对称网络约需 ', L.num('3.4–3.9'), ' 倍迭代；网络结构与前后换位均有贡献']);
};
