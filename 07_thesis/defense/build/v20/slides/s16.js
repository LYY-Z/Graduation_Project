// 第 16 页：5.2 研究结论与创新点（论文第 6 章）
module.exports = function (pres, L) {
  const { C, F, G } = L, n = (t, o) => ({ text: t, options: { ...o } });
  const s = L.slide({ nav: 4, title: '5.2 研究结论与创新点' });
  const h1 = 2.42, p = L.panel(s, { x: G.x, y: G.y0, w: G.w, h: h1, title: '主要结论（与对称网络相比）' }), g = 0.2, u = (p.w - 2 * g) / 3;
  [['行驶成功率更高', '+8、+10', ' 个百分点', '训练 1 万次迭代，', '失效 2 个、3 个电机', C.orange], ['训练效率更高', '3.4–3.9', ' 倍', '达到共享网络 5000 次迭代的水平，', '对称网络所需的迭代次数', C.main], ['优势保持稳定', '+7 至 +13', ' 个百分点', '更换失效组合、仿真器', '或由检测器给出失效标志', C.main]].forEach(([a, k, e, b, d, c], i) => { const x = p.x + i * (u + g); L.rect(s, x, p.y, u, p.h, { fill: C.pale, line: c, lw: 1.5, name: '结论底' }); L.text(s, a, x, p.y + 0.08, u, 0.36, { bold: true, fontSize: 20, color: C.dark, align: 'center' }); L.text(s, [n(k, { bold: true, fontSize: 30, color: c }), n(e, { bold: true, color: c })], x, p.y + 0.46, u, 0.6, { align: 'center', wrap: false }); L.text(s, [n(b, { breakLine: true }), n(d)], x, p.y + 1.08, u, p.h - 1.14, { fontSize: F.small, align: 'center', wrap: false }); });
  const y2 = G.y0 + h1 + G.vgap, h2 = G.y1 - y2, w1 = 8.3, a = L.panel(s, { x: G.x, y: y2, w: w1, h: h2, title: '创新点', fill: C.orange }), gg = 0.14, uh = (a.h - gg) / 2;
  [['将腿间参数共享用于多电机突然失效的容错控制', '四条腿共用一个网络，同类失效的经验可以共用'], ['设计失效标志与观测同步重排的观测对齐方法', '左右镜像与前后换位结合，并区分前后腿']].forEach(([t, d], i) => { const y = a.y + i * (uh + gg); L.tag(s, String(i + 1), a.x, y, 0.6, uh, { fill: C.orange, fontSize: 24 }); L.rect(s, a.x + 0.6, y, a.w - 0.6, uh, { fill: C.orangePale, name: '创新底' }); L.text(s, [n(t, { bold: true, color: C.dark, fontSize: 20, breakLine: true }), n(d, { fontSize: F.small })], a.x + 0.8, y, a.w - 0.9, uh, { wrap: false }); });
  const xb = G.x + w1 + G.gap, b = L.panel(s, { x: xb, y: y2, w: G.x + G.w - xb, h: h2, title: '研究不足', fill: C.gray });
  L.text(s, [n('目前在仿真环境中完成验证，', { breakLine: true }), n('尚未开展实机实验')], b.x, b.y, b.w, b.h, { align: 'center', wrap: false, lineSpacingMultiple: 1.3 });
  L.conclude(s, ['同一策略使机器人在更多失效情况下', L.num('保持直立并继续行驶')]);
};
