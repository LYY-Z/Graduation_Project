// 第 9 页：4.1 总体性能
module.exports = function (pres, L) {
  const { C, F, G, D } = L;
  const s = L.slide({ nav: 3, title: '4.1 总体性能' });
  const [a, rt] = L.cols([7.9, 4.113]);
  const [b, c] = L.rows([2.03, 2.60], rt);
  const p = L.panel(s, { ...a, title: '不同失效电机数下的行驶成功率' });
  const h = L.pic(s, 'bars.png', p.x, p.y, p.w, '三种网络的行驶成功率');
  L.text(s, '训练 1 万次迭代；开发集 ' + D.combos.dev_total + ' 类；误差线为各次独立训练的标准差', p.x, p.y + h + 0.03, p.w, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });

  const q = L.panel(s, { ...b, title: '共享网络的提升（百分点）' }), V = D.relative, row = (k) => [2, 3, 4].map((n) => L.pp(V[k]['k' + n].diff));
  L.table(s, [['失效电机数', '2 个', '3 个', '4 个'], ['较对称网络', ...row('vs_sym')], ['较整机网络', ...row('vs_plain')]].map((r, i) => (i === 1 ? r.map((t, j) => (j ? { text: t, options: { bold: true, color: C.dark } } : t)) : r)),
    { x: q.x, y: q.y, w: q.w, colW: [1.35, 0.82, 0.82, 0.823], rowH: [0.36, 0.36, 0.36], fontSize: 16 });
  L.text(s, ['失效 4 个电机时约为整机网络的 ', '2', ' 倍'].map((t, i) => ({ text: t, options: i === 1 ? { bold: true, color: C.orange } : {} })), q.x, q.y + 1.13, q.w, 0.3, { align: 'center' });

  const r = L.panel(s, { ...c, title: '逐类比较' }), A = D.per_class.by_k.all;
  L.pic(s, 'b_scatter.png', r.x, r.y - 0.03, 2.3, '357 类的逐类行驶成功率');
  const tx = r.x + 2.4, tw = r.x + r.w - tx;
  L.text(s, [{ text: String(A.gt_sym), options: { fontSize: 28, bold: true, color: C.orange, breakLine: true } }, { text: '/ ' + A.n + ' 类', options: { fontSize: 18, bold: true, color: C.ink } }], tx, r.y + 0.08, tw, 0.95, { align: 'center' });
  L.text(s, [{ text: '共享网络', options: { breakLine: true } }, { text: '高于' , options: { breakLine: true } }, { text: '对称网络' }], tx, r.y + 1.06, tw, 0.85, { align: 'center' });
  L.block(s, (a.x + a.w + rt.x) / 2, c.y + c.h / 2);

  L.conclude(s, ['训练 1 万次迭代：失效 2、3 个电机时成功率比对称网络高 ', L.num('8'), '、', L.num('10'), ' 个百分点']);
};
