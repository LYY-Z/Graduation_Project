// 第 11 页：4.3 训练效率（论文 5.4 节；曲线为同批训练均值）
module.exports = function (pres, L) {
  const { C, F, G, D } = L;
  const s = L.slide({ nav: 3, title: '4.3 训练效率' });
  const [a, rt] = L.cols([7.9, 4.113]);
  const [b, c] = L.rows([2.95, 1.68], rt);
  const p = L.panel(s, { ...a, title: '失效 3 个电机时行驶成功率随训练的变化' });
  const h = L.pic(s, 'b_curve.png', p.x, p.y, p.w, '行驶成功率随训练迭代次数的变化');
  L.text(s, '同批训练的均值；开发集 ' + D.combos.dev_per_k[2] + ' 类', p.x, p.y + h + 0.03, p.w, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });

  const q = L.panel(s, { ...b, title: '所需迭代倍数' }), E = D.efficiency.common;
  L.text(s, '达到共享网络 5000 次的成功率', q.x, q.y - 0.03, q.w, 0.3, { align: 'center' });
  const x0 = q.x + 1.05, u = (q.w - 1.05 - 0.85) / 4, y0 = q.y + 0.42, st = 0.395;
  const row = (i, t, v, col, tail) => { const y = y0 + i * st; L.text(s, t, q.x, y, 1.0, 0.29); L.rect(s, x0, y, v * u, 0.29, { fill: col, name: '数据条' }); L.text(s, tail, x0 + v * u + 0.08, y, 1.2, 0.29, { bold: true }); };
  row(0, '共享网络', 1, C.orange, '1');
  [1, 2, 3, 4].forEach((k) => row(k, `失效 ${k} 个`, Number(E['k' + k].at5000[1]), C.main, E['k' + k].at5000[1] + ' 倍'));
  L.line(s, x0, y0 - 0.05, x0, y0 + 5 * st - 0.05, { color: C.ink, w: 1 });

  const r = L.panel(s, { ...c, title: '成功率相当时的训练量' }), rx = r.x + 1.05, ru = (r.w - 1.05 - 1.15) / 2.35;
  [['共享网络', 1, C.orange, '1 万次'], ['对称网络', 2.35, C.main, '2.35 万次']].forEach(([t, v, col, tail], i) => {
    const y = r.y + 0.08 + i * 0.5; L.text(s, t, r.x, y, 1.0, 0.36); L.rect(s, rx, y, v * ru, 0.36, { fill: col, name: '数据条' });
    L.text(s, tail, rx + v * ru + 0.08, y, 1.3, 0.36, { fontSize: 18, bold: true, color: i ? C.ink : C.orange });
  });
  L.line(s, rx, r.y + 0.02, rx, r.y + 1.0, { color: C.ink, w: 1 });
  L.block(s, (a.x + a.w + rt.x) / 2, b.y + b.h / 2);
  L.conclude(s, ['达到同等成功率，对称网络约需 ', L.num('3.5'), ' 倍的训练迭代']);
};
