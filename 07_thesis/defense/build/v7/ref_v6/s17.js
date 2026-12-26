// 第 17 页（备用）：存活率与行驶成功率的分解（论文图 5-2、5.3 节）
module.exports = function (pres, L) {
  const { C, F, D } = L;
  const s = L.slide({ nav: null, title: '存活率与行驶成功率的分解' });
  const [a, rt] = L.cols([7.9, 4.113]), [b, c] = L.rows([1.95, 2.68], rt);
  const p = L.panel(s, { ...a, title: '存活率与行驶成功率' });
  const h = L.pic(s, 'b_survival.png', p.x, p.y, p.w, '存活率与行驶成功率的对比');
  L.text(s, '训练 1 万次迭代；开发集', p.x, p.y + h + 0.03, p.w, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
  const q = L.panel(s, { ...b, title: '共享网络 − 对称网络' }), S = D.survival_split.survival.judge, J = D.main.judge;
  const v = (t) => (Number(t) < 0 ? '−' : '+') + (Math.abs(Number(t)) * 100).toFixed(1), o = (t) => ({ text: t, options: { bold: true, color: C.orange } });
  L.table(s, [['百分点', '失效 2 个', '失效 3 个'], ['存活率', v(S.k2.diff), v(S.k3.diff)], ['行驶成功率', o(v(J.k2.diff)), o(v(J.k3.diff))]], { x: q.x, y: q.y + 0.04, w: q.w, colW: [1.35, 1.2315, 1.2315], rowH: [0.42, 0.42, 0.42], fontSize: 16 });
  const r = L.panel(s, { ...c, title: '两项指标' }), hh = (r.h - 0.12) / 2;
  [['存活率', '全程保持直立'], ['行驶成功率', '保持直立，且失效后平均速度不低于指令速度的一半']].forEach(([t, u], i) => { const y = r.y + i * (hh + 0.12); L.rect(s, r.x, y, r.w, hh, { fill: C.pale, name: '指标底' }); L.text(s, [{ text: t, options: { bold: true, color: C.dark, breakLine: true } }, { text: u }], r.x + 0.12, y, r.w - 0.24, hh); });
  L.block(s, (a.x + a.w + rt.x) / 2, b.y + b.h / 2);
  L.conclude(s, '共享网络与对称网络的存活率相当，差距主要来自失效后能否跟随速度指令');
};
