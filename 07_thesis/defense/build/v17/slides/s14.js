// 第 14 页：5 总结（论文第 6 章）。研究工作一句 → 三项结论 → 创新点与不足 → 结论带
module.exports = function (pres, L) {
  const { C, F, G } = L, n = (t, o) => ({ text: t, options: { ...o } });
  const s = L.slide({ nav: 4, title: '5 总结' });
  const h0 = 0.86, tw0 = 1.5; L.tag(s, '研究工作', G.x, G.y0, tw0, h0, { fill: C.dark, fontSize: 20 }); L.rect(s, G.x + tw0, G.y0, G.w - tw0, h0, { fill: C.pale, name: '工作底' });
  L.text(s, [n('以 GRAM 为基础，建立多电机失效模型，设计腿间参数共享与观测对齐的策略网络，', { breakLine: true }), n('用同一策略应对轮足机器人 1–4 个电机突然失效')], G.x + tw0 + 0.22, G.y0, G.w - tw0 - 0.3, h0, { wrap: false, lineSpacingMultiple: 1.1 });
  const y1 = G.y0 + h0 + G.vgap, h1 = 1.92, p = L.panel(s, { x: G.x, y: y1, w: G.w, h: h1, title: '主要结论（与对称网络相比）' }), g = 0.2, u = (p.w - 2 * g) / 3;
  [['行驶成功率更高', '+8、+10', ' 个百分点', '训练 1 万次迭代，失效 2、3 个电机', C.orange], ['训练效率更高', '3.4–3.9', ' 倍', '达到同等水平，对称网络所需迭代', C.main], ['优势保持稳定', '+7 至 +13', ' 个百分点', '更换失效组合、仿真器与检测方式', C.main]].forEach(([a, k, e, b, c], i) => { const x = p.x + i * (u + g); L.rect(s, x, p.y, u, p.h, { fill: C.pale, line: c, lw: 1.5, wrap: false, name: '结论', text: [n(a, { bold: true, color: C.dark, breakLine: true }), n(k, { bold: true, fontSize: 26, color: c }), n(e, { bold: true, color: c, breakLine: true }), n(b, { fontSize: F.small })] }); });
  const y2 = y1 + h1 + G.vgap, h2 = G.y1 - y2, w1 = 7.1;
  [[G.x, w1, '创新点', C.orange, ['将腿间参数共享用于多电机突发失效的容错控制', '设计失效标志与观测同步重排的观测对齐方法']], [G.x + w1 + G.gap, G.w - w1 - G.gap, '研究不足', C.gray, ['目前在仿真环境中完成验证，', '尚未开展实机实验']]].forEach(([x, w, t, c, v]) => { const q = L.panel(s, { x, y: y2, w, h: h2, title: t, fill: c }); v.forEach((r, i) => L.text(s, c === C.gray ? [n(r)] : [n(i ? '② ' : '① ', { bold: true, color: c }), n(r)], q.x + 0.04, q.y + i * q.h / 2, q.w - 0.06, q.h / 2, { wrap: false, align: c === C.gray ? 'center' : 'left' })); });
  L.conclude(s, '腿间参数共享提高了多电机失效下的行驶成功率与训练效率');
};
