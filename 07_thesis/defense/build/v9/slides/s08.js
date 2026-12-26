// 第 8 页（重点页）：4.1 行驶成功率对比（论文 5.2 节表 5-1、5.7 节）
module.exports = function (pres, L) {
  const { C, F, G, D, P } = L;
  const s = L.slide({ nav: 3, title: '4.1 行驶成功率对比', purpose: '在相同训练迭代次数与评测集下，比较三种网络在不同失效电机数时的行驶成功率' });
  const h = G.y1 - G.y0, wA = 8.9, p = L.panel(s, { x: G.x, y: G.y0, w: wA, h, title: '三种网络的行驶成功率' });
  const ph = L.pic(s, P.FIG9 + '/b_bars.png', p.x, p.y, p.w, '三种网络在无失效与失效 1–4 个电机时的行驶成功率');
  L.note(s, '训练 1 万次迭代；开发集；误差线为独立训练的标准差（整机、对称、共享网络各 3、4、4 次）', p.x, p.y + ph + 0.06, p.w);
  const x = G.x + wA + G.gap, q = L.panel(s, { x, y: G.y0, w: G.x + G.w - x, h, title: '主要结果' }), A = D.per_class.by_k.all, vs = D.relative.vs_sym, g = 0.12, st = (q.h + g) / 3;
  if (A.gt_sym !== 296 || A.n !== 357) throw new Error('逐类比较数不符');
  [[L.pp(vs.k2.diff) + '、' + L.pp(vs.k3.diff), ' 个百分点', ['失效 2、3 个电机时，', '共享网络高于对称网络'], C.orange], ['2.07', ' 倍', ['失效 4 个电机时，', '共享网络相对整机网络'], C.dark], ['296', ' / 357 类', ['开发集逐类比较中，', '共享网络高于对称网络'], C.dark]].forEach(([n, u, t, c], i) => {
    const y = q.y + i * st, H = st - g;
    L.rect(s, q.x, y, q.w, H, { fill: C.pale, name: '要点底' }); L.rect(s, q.x, y, 0.07, H, { fill: c, name: '要点边' });
    L.text(s, [{ text: n, options: { fontSize: 28, bold: true } }, { text: u, options: { fontSize: 18, bold: true } }], q.x + 0.18, y + 0.05, q.w - 0.2, 0.5, { color: c, wrap: false });
    L.text(s, t.map((r, j) => ({ text: r, options: { breakLine: !j } })), q.x + 0.18, y + 0.55, q.w - 0.2, H - 0.6);
  });
  L.conclude(s, ['训练 1 万次迭代，失效 ', L.num('2–4'), ' 个电机时，共享网络的行驶成功率均高于两种对照网络']);
};
