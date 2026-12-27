// 第 12 页（重点页）：4.x 行驶成功率对比（论文 5.2 节表 5-1、5.3、5.7 节）
module.exports = function (pres, L) {
  const { C, G, D, P } = L;
  const s = L.slide({ nav: 3, title: '4.2 行驶成功率对比', tag: '工作 4' });
  const h = G.y1 - G.y0, wA = 8.6, p = L.panel(s, { x: G.x, y: G.y0, w: wA, h, title: '三种网络的行驶成功率（开发集 357 类，训练 1 万次迭代）' });
  L.pic(s, P.FIG14 + '/b_bars.png', p.x, p.y + 0.04, p.w, '三种网络在无失效与失效 1–4 个电机时的行驶成功率');
  const x = G.x + wA + G.gap, q = L.panel(s, { x, y: G.y0, w: G.x + G.w - x, h, title: '主要结果' }), S = D.survival_split.survival.judge, PC = D.per_class.by_k.all, g = 0.16, h0 = (q.h - 2 * g) / 3.3, Hs = [h0, h0, 1.3 * h0];
  if (!S || S.k2.diff !== '-0.004' || S.k3.diff !== '+0.001') throw new Error('存活率之差不符');
  [[String(PC.gt_sym), ' 类', ['行驶成功率高于对称网络', '（开发集共 357 类）'], C.orange], ['2.07', ' 倍', ['失效 4 个电机，', '相对整机网络'], C.dark], ['存活率相当', '', ['失效 2、3 个电机时，', '与对称网络相比，', '差别在速度跟随'], C.dark]].forEach(([n, u, t, c], i) => {
    const y = q.y + i * (h0 + g), H = Hs[i];
    L.rect(s, q.x, y, q.w, H, { fill: C.pale, name: '要点底' }); L.rect(s, q.x, y, 0.07, H, { fill: c, name: '要点边' });
    L.text(s, [{ text: n, options: { fontSize: 28, bold: true, color: c } }, { text: u, options: { bold: true, color: c, breakLine: true } }, ...t.map((r, j) => ({ text: r, options: { breakLine: j < t.length - 1 } }))], q.x + 0.24, y, q.w - 0.26, H, { wrap: false });
  });
  L.conclude(s, ['失效 ', L.num('2–4'), ' 个电机时，共享网络的行驶成功率均高于两种对照网络']);
};
