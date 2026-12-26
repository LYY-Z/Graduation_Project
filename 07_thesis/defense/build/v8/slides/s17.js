// 第 17 页（备用 3）：长训练学习曲线与失效标志延迟（论文 5.4、5.6 节，图 5-3、图 5-5）
module.exports = function (pres, L) {
  const { C, F, G, P } = L;
  const s = L.slide({ nav: null, title: '长训练学习曲线与失效标志延迟的影响', claim: '共享网络训练 1 万次迭代，即与对称网络训练 2.35 万次迭代的水平相当' });
  let x = G.x;
  [[6.9, '完整学习曲线', 'b_curve', '行驶成功率随训练迭代次数的变化', '开发集，失效 3 个电机；共享、对称、整机网络各 3、3、2 次训练均值'], [5.0, '失效标志延迟', 'b_delay', '失效标志延迟下的行驶成功率', '失效 3 个电机；训练 1 万次迭代；各 2 次训练均值']].forEach(([w, t, f, alt, note]) => {
    L.text(s, t, x, G.y0, w, 0.42, { fontSize: 22, bold: true, color: C.dark, align: 'center' });
    const h = L.pic(s, P.FIG8 + '/' + f + '.png', x, G.y0 + 0.46, w, alt);
    L.text(s, note, x - 0.1, G.y0 + 0.46 + h + 0.06, w + 0.2, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
    x += w + 0.533;
  });
};
