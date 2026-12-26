// 第 7 页：4.1 总体性能（论文 5.2 节、5.7 节；重点页）
module.exports = function (pres, L) {
  const { C, F, G, D, P } = L;
  const s = L.slide({ nav: 3, title: '4.1 总体性能', purpose: '电机失效后，哪种网络更能保持直立并按指令继续行驶' });
  const h = L.pic(s, P.FIG7 + '/b_bars.png', G.x, G.y0 + 0.02, 8.75, '三种网络在无失效与失效 1–4 个电机时的行驶成功率');
  L.text(s, '训练 1 万次迭代；开发集 ' + D.combos.dev_total + ' 类；误差线为各次独立训练的标准差', G.x, G.y0 + h + 0.07, 8.75, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
  const x = 9.62, w = G.x + G.w - x, A = D.per_class.by_k.all, st = 1.5, vs = D.relative.vs_sym;
  [[L.pp(vs.k2.diff) + '、' + L.pp(vs.k3.diff), ' 个百分点', ['失效 2、3 个电机时', '较对称网络'], C.orange], ['约 2', ' 倍', ['失效 4 个电机时', '与整机网络相比'], C.dark], [String(A.gt_sym), ' / ' + A.n + ' 类', ['逐类比较中', '高于对称网络'], C.dark]].forEach(([n, u, t, c], i) => {
    const y = G.y0 + 0.05 + i * st;
    L.rect(s, x, y, 0.07, 1.26, { fill: c, name: '要点边' });
    L.text(s, [{ text: n, options: { fontSize: 32, bold: true, color: c } }, { text: u, options: { fontSize: 20, bold: true, color: c } }], x + 0.22, y, w - 0.22, 0.6);
    L.text(s, t.map((r, j) => ({ text: r, options: { breakLine: !j } })), x + 0.22, y + 0.62, w - 0.22, 0.64);
  });
  L.conclude(s, ['训练 1 万次迭代：失效 2、3 个电机时，成功率比对称网络高 ', L.num('8'), '、', L.num('10'), ' 个百分点']);
};
