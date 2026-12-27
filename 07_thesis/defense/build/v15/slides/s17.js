// 第 17 页：5 总结（论文第 6 章）。研究工作一句 → 三项结论 → 创新点与不足 → 结论带
module.exports = function (pres, L) {
  const { C, F, G } = L, n = (t, o) => ({ text: t, options: { ...o } });
  const s = L.slide({ nav: 4, title: '5 总结' });
  const h0 = 0.86, tw0 = 1.5; L.tag(s, '研究工作', G.x, G.y0, tw0, h0, { fill: C.dark, fontSize: 20 }); L.rect(s, G.x + tw0, G.y0, G.w - tw0, h0, { fill: C.pale, name: '工作底' });
  L.text(s, [n('以 GRAM 为基础，完成 Go2-W 平台适配与多电机失效建模，', { breakLine: true }), n('设计腿间参数共享策略网络，由同一策略应对 1–4 个电机突然失效')], G.x + tw0 + 0.22, G.y0, G.w - tw0 - 0.3, h0, { wrap: false, lineSpacingMultiple: 1.1 });
  const y1 = G.y0 + h0 + G.vgap, h1 = 1.92, p = L.panel(s, { x: G.x, y: y1, w: G.w, h: h1, title: '主要结论' }), g = 0.2, u = (p.w - 2 * g) / 3;
  [['行驶成功率更高', '+8、+10', ' 个百分点', '失效 2、3 个电机，相对对称网络', C.orange], ['训练效率更高', '3.4–3.9', ' 倍', '达到同等水平，对称网络所需迭代', C.main], ['结论稳定', '+7 至 +13', ' 个百分点', '失效 2、3 个电机，更换三种评测条件', C.main]].forEach(([a, k, e, b, c], i) => { const x = p.x + i * (u + g); L.rect(s, x, p.y, u, p.h, { fill: C.pale, line: c, lw: 1.5, wrap: false, name: '结论', text: [n(a, { bold: true, color: C.dark, breakLine: true }), n(k, { bold: true, fontSize: 26, color: c }), n(e, { bold: true, color: c, breakLine: true }), n(b, { fontSize: F.small })] }); });
  const y2 = y1 + h1 + G.vgap, h2 = G.y1 - y2, w1 = 7.1;
  [[G.x, w1, '创新点', C.orange, ['将腿间参数共享用于多电机突发失效的容错控制', '失效标志与观测同步重排，并处理前后腿差异']], [G.x + w1 + G.gap, G.w - w1 - G.gap, '研究不足', C.gray, ['实验限于仿真平地，尚无实机验证', '仅考虑零力矩失效，未含关节锁死等']]].forEach(([x, w, t, c, v]) => { const q = L.panel(s, { x, y: y2, w, h: h2, title: t, fill: c }); v.forEach((r, i) => L.text(s, [n(i ? '② ' : '① ', { bold: true, color: c }), n(r)], q.x + 0.04, q.y + i * q.h / 2, q.w - 0.06, q.h / 2, { wrap: false })); });
  L.conclude(s, '腿间参数共享提高了多电机失效下的行驶成功率与训练效率');
};
