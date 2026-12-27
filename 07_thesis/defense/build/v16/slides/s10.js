// 第 10 页：4.1 行驶成功率对比（论文 5.1、5.2 节，表 5-1）。右侧给出对比网络与指标，替代单独的实验设置页
module.exports = function (pres, L) {
  const { C, F, G, P, NET } = L, n = (t, o) => ({ text: t, options: { ...o } });
  const s = L.slide({ nav: 3, title: '4.1 行驶成功率对比' });
  const h = G.y1 - G.y0, wA = 8.6, p = L.panel(s, { x: G.x, y: G.y0, w: wA, h, title: '三种网络的行驶成功率（357 类失效组合，训练 1 万次迭代）' });
  L.pic(s, P.FIG14 + '/b_bars.png', p.x, p.y + 0.04, p.w, '三种网络在无失效与失效 1–4 个电机时的行驶成功率');
  const x = G.x + wA + G.gap, w = G.x + G.w - x, h1 = 3.1, q = L.panel(s, { x, y: G.y0, w, h: h1, title: '对比网络' }), g = 0.12, u = (q.h - 2 * g) / 3;
  ['GRAM 原有结构', '左右镜像输出取平均', '四条腿共用（本文）'].forEach((t, i) => { const y = q.y + i * (u + g); L.rect(s, q.x, y, q.w, u, { fill: C.pale, name: '网络底' }); L.rect(s, q.x, y, 0.07, u, { fill: NET[i].color, name: '网络边' }); L.text(s, [n(NET[i].name, { bold: true, color: i ? NET[i].color : C.sub, breakLine: true }), n(t, { fontSize: F.small })], q.x + 0.22, y, q.w - 0.24, u, { wrap: false }); });
  const r = L.panel(s, { x, y: G.y0 + h1 + G.vgap, w, h: h - h1 - G.vgap, title: '行驶成功的条件' });
  L.text(s, [n('全程未摔倒', { breakLine: true }), n('失效后速度 ≥ 指令的一半', { bold: true, color: C.orange })], r.x, r.y, r.w, r.h, { align: 'center', wrap: false, lineSpacingMultiple: 1.25 });
  L.conclude(s, ['失效 2、3 个电机时，共享网络比对称网络高 ', L.num('8'), '、', L.num('10'), ' 个百分点']);
};
