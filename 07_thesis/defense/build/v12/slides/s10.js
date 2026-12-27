// 第 10 页（重点页）：4.1 行驶成功率对比（论文 5.2 节表 5-1、5.3、5.7 节）
module.exports = function (pres, L) {
  const { C, F, G, D, P } = L;
  const s = L.slide({ nav: 3, title: '4.1 行驶成功率对比', purpose: '在相同训练迭代次数和评测集上，比较三种网络在电机失效后的行驶成功率' });
  const h = G.y1 - G.y0, wA = 8.6, p = L.panel(s, { x: G.x, y: G.y0, w: wA, h, title: '三种网络的行驶成功率（开发集 357 类，训练 1 万次迭代）' });
  L.pic(s, P.FIG12 + '/b_bars.png', p.x, p.y, p.w, '三种网络在无失效与失效 1–4 个电机时的行驶成功率');
  const x = G.x + wA + G.gap, q = L.panel(s, { x, y: G.y0, w: G.x + G.w - x, h, title: '主要结果' }), S = D.survival_split.survival.judge, vs = D.relative.vs_sym, g = 0.1, HS = [1.12, 1.12, 1.44].map((v) => v * (q.h - 0.2) / 3.68);
  if (!S || S.k2.diff !== '-0.004' || S.k3.diff !== '+0.001') throw new Error('存活率之差不符');
  let y = q.y;
  [[L.pp(vs.k2.diff) + '、' + L.pp(vs.k3.diff), ' 个百分点', ['失效 2、3 个电机时，', '共享网络高于对称网络'], C.orange], ['2.07', ' 倍', ['失效 4 个电机时，共享网络', '24.4%，整机网络 11.8%'], C.dark], ['存活率相当', '', ['与对称网络相差不超过 0.4', '个百分点（失效 2、3 个），', '差别在失效后的速度跟随'], C.dark]].forEach(([n, u, t, c], i) => {
    const H = HS[i];
    L.rect(s, q.x, y, q.w, H, { fill: C.pale, name: '要点底' }); L.rect(s, q.x, y, 0.07, H, { fill: c, name: '要点边' });
    L.text(s, [{ text: n, options: { fontSize: i === 2 ? 24 : 28, bold: true } }, { text: u, options: { fontSize: 18, bold: true } }], q.x + 0.18, y + 0.03, q.w - 0.2, 0.42, { color: c, wrap: false });
    L.text(s, t.map((r, j) => ({ text: r, options: { breakLine: j < t.length - 1 } })), q.x + 0.18, y + 0.44, q.w - 0.18, H - 0.46, { wrap: false });
    y += H + g;
  });
  L.conclude(s, ['失效 ', L.num('2–4'), ' 个电机时，共享网络的行驶成功率均高于两种对照网络']);
};
