// 第 19 页（备用）：失效标志延迟、误报条件下的结果（论文表 5-5、图 5-5）
module.exports = function (pres, L) {
  const { C, F, D } = L;
  const s = L.slide({ nav: null, title: '失效标志延迟、误报条件下的结果' });
  const [a, b] = L.cols([7.9, 4.233], undefined, 0.3), V = D.flag_means;
  const p = L.panel(s, { ...a, title: '失效标志延迟' });
  const h = L.pic(s, 'b_delay.png', p.x, p.y, p.w, '失效标志延迟下的行驶成功率');
  L.text(s, '训练 1 万次迭代；每种网络 2 次独立训练的均值', p.x, p.y + h + 0.03, p.w, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
  const q = L.panel(s, { ...b, title: '标志来源与误报' }), R = 0.4;
  L.text(s, '行驶成功率 / %', q.x, q.y - 0.05, q.w, 0.28, { fontSize: F.small });
  const sec = (t) => [{ text: t, options: { colspan: 4, bold: true, color: C.dark, fill: { color: C.pale } } }];
  const rows = (k) => [['真实标志', 'd0'], ['检测器闭环', 'detector'], ['误报', 'false_alarm']].map(([t, c]) => [t, ...['plain', 'sym', 'leg'].map((n) => L.pct(V[c][k][n]))]);
  L.table(s, [['条件', '整机', '对称', '共享'], sec('失效 2 个电机'), ...rows('k2'), sec('失效 3 个电机'), ...rows('k3')].map((r) => (r.length === 4 && r[0] !== '条件' ? [...r.slice(0, 3), { text: r[3], options: { bold: true, color: C.dark } }] : r)),
    { x: q.x, y: q.y + 0.28, w: q.w, colW: [1.35, 0.86, 0.86, 0.863], rowH: Array(9).fill(R), fontSize: 16 });
  L.text(s, '误报：另有一个健康电机被报为失效', q.x, q.y + 0.28 + 9 * R + 0.05, q.w, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
  L.conclude(s, '标志延迟、误报或由检测器给出时，共享网络均高于两种对照网络');
};
