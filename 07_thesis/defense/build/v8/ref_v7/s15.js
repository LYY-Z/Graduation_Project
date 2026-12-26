// 第 15 页（备 3）：长训练曲线与失效标志延迟（论文 5.4、5.6 节，图 5-3、图 5-5）
module.exports = function (pres, L) {
  const { C, F, G, D, P, NET } = L;
  const s = L.slide({ nav: null, title: '长训练曲线与失效标志延迟', purpose: '训练更久、失效标志有延迟时，三种网络的行驶成功率如何变化' });
  const [a, b] = L.cols([6.8, 5.3], undefined, 0.333);
  const p = L.panel(s, { ...a, title: '完整学习曲线（失效 3 个电机）' }), h = L.pic(s, P.FIG7 + '/b_curve.png', p.x, p.y, p.w, '行驶成功率随训练迭代次数的变化');
  L.text(s, '均值：共享、对称网络各 3 次训练，整机网络 2 次', p.x, p.y + h + 0.02, p.w, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
  const q = L.panel(s, { ...b, title: '失效标志延迟' }), h2 = L.pic(s, P.FIG7 + '/b_delay.png', q.x, q.y, q.w, '失效标志延迟下的行驶成功率');
  L.text(s, '颜色同左图；训练 1 万次，2 次独立训练的均值', q.x, q.y + h2 + 0.02, q.w, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
  L.conclude(s, '共享网络 1 万次与对称网络 2.35 万次水平相当；标志延迟 0.20 s 以内仍领先');
};
