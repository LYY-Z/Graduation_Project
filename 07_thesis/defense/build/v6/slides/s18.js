// 第 18 页（备用）：各次独立训练的结果与逐类统计（论文 5.2 节）
module.exports = function (pres, L) {
  const { C, F, D } = L;
  const s = L.slide({ nav: null, title: '各次独立训练的结果与逐类统计' });
  const [a, rt] = L.cols([7.9, 4.113]), [b, c] = L.rows([2.35, 2.28], rt), A = D.per_class.by_k.all;
  const p = L.panel(s, { ...a, title: '各次独立训练的行驶成功率' });
  const h = L.pic(s, 'b_strip.png', p.x, p.y, p.w, '各次独立训练的行驶成功率');
  L.text(s, '训练 1 万次迭代；共享、对称、整机网络分别为 4、4、3 次独立训练', p.x, p.y + h + 0.03, p.w, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
  const q = L.panel(s, { ...b, title: '共享网络领先的失效类' });
  [['高于对称网络', A.gt_sym, C.main], ['高于整机网络', A.gt_plain, C.gray]].forEach(([t, n, col], i) => {
    const y = q.y + i * 0.88; L.text(s, t, q.x, y, 1.6, 0.36); L.text(s, [{ text: String(n), options: { bold: true, fontSize: 20, color: C.orange } }, { text: ' / ' + A.n + ' 类' }], q.x + 1.6, y, q.w - 1.6, 0.36, { align: 'right' });
    L.rect(s, q.x, y + 0.42, q.w, 0.24, { fill: C.rest, name: '全部' }); L.rect(s, q.x, y + 0.42, q.w * n / A.n, 0.24, { fill: C.orange, name: '领先' });
  });
  const r = L.panel(s, { ...c, title: '单次训练两两比较' });
  L.table(s, [['共享 − 对称', '失效 2 个', '失效 3 个'], ['方向为正', D.main.judge.k2.pairs.replace('/', ' / '), D.main.judge.k3.pairs.replace('/', ' / ')]], { x: r.x, y: r.y + 0.04, w: r.w, colW: [1.35, 1.2315, 1.2315], rowH: [0.4, 0.4], fontSize: 16 });
  L.rect(s, r.x, r.y + 1.0, r.w, r.h - 1.0, { fill: C.pale, name: '说明底', text: [{ text: '4 次训练全部高于对称网络', options: { breakLine: true } }, { text: D.separated[0] + ' 类', options: { bold: true, color: C.dark } }] });
  L.conclude(s, ['开发集 ', L.num(String(A.n)), ' 类中，共享网络在 ', L.num(String(A.gt_sym)), ' 类上高于对称网络，在 ', L.num(String(A.gt_plain)), ' 类上高于整机网络']);
};
