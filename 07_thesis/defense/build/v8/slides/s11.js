// 第 11 页：4.4 消融实验（论文 5.5 节，表 5-3、表 5-4）
module.exports = function (pres, L) {
  const { C, F, G, P } = L;
  const s = L.slide({ nav: 3, title: '4.4 消融实验', claim: '统一输入后共享网络仍高 4.0、5.1 个百分点；取消前后换位后下降 4.8、6.4 个百分点' });
  const w = 10.4, x = G.x + (G.w - w) / 2, h = L.pic(s, P.FIG8 + '/b_ablation.png', x, G.y0, w, '左：统一输入后共享网络与对称网络的行驶成功率之差；右：取消前后换位后行驶成功率的变化');
  L.text(s, [{ text: '统一输入对称网络：输入路径与探索噪声参数化均与共享网络相同', options: { breakLine: true } }, { text: '训练 1 万次迭代；开发集；独立训练次数：共享网络 4 次，统一输入对称网络与无前后换位变体各 3 次', options: {} }], x, G.y0 + h + 0.08, w, 0.58, { fontSize: F.small, color: C.sub, align: 'center' });
};
