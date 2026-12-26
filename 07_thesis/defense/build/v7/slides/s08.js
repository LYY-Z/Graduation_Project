// 第 8 页：4.2 失效场景示例对比（论文 5.3 节示例回合、5.7 节失效 4 个电机的一类）
module.exports = function (pres, L) {
  const { C, F, G, D, NET } = L;
  const s = L.slide({ nav: 3, title: '4.2 失效场景示例对比', purpose: '同一失效组合、同一速度指令下，三种网络在失效后的行驶情况（红色为失效电机）' });
  const VW = 7.6, k = VW / 1920, VH = 480 * k, hh = 0.4, gap = 0.28, PX = [0, 650, 1300], y1 = G.y0 + hh, y2 = y1 + VH + gap;
  // 名称条在视频框外，两行共用
  PX.forEach((a, i) => L.rect(s, G.x + a * k, G.y0, 620 * k, hh, { fill: NET[i].color, color: C.white, name: '网络名称', text: [{ text: NET[i].name, options: { fontSize: 18, bold: true } }, { text: '  ' + ['速度不达标', '速度不达标', '行驶成功'][i], options: { fontSize: 16 } }] }));
  L.video(s, '../v7/b_k3', G.x, y1, VW, VH, { name: '视频失效3个', descr: '示例回合：失效 3 个电机，自左至右为整机、对称、共享网络', dur: 14000 });
  L.video(s, '../v7/b_k4', G.x, y2, VW, VH, { name: '视频失效4个', descr: '示例回合：失效 4 个电机，自左至右为整机、对称、共享网络', dur: 14000 });
  const x = G.x + VW + 0.3, w = G.x + G.w - x;
  const data = (y, h, title, bad, metric, vals, max, line) => {
    const p = L.panel(s, { x, y, w, h, title });
    L.text(s, bad, p.x, p.y - 0.06, p.w, 0.3, { color: C.red, bold: true, align: 'center', wrap: false });
    L.text(s, metric, p.x, p.y + 0.25, p.w, 0.3, { align: 'center' });
    const x0 = p.x + 1.92, full = p.w - 1.92, yb = p.y + 0.63, st = (p.y + p.h + 0.04 - yb) / 3, bh = st * 0.78;
    vals.forEach((v, i) => {
      const yy = yb + i * st, me = i === 2;
      L.text(s, NET[i].name, p.x, yy, 1.02, bh, { bold: me, color: me ? C.orange : C.ink });
      L.text(s, v, p.x + 1.04, yy, 0.8, bh, { align: 'right', bold: true, color: me ? C.orange : C.ink });
      L.rect(s, x0, yy, parseFloat(v) / max * full, bh, { fill: NET[i].color, name: '数据条' });
    });
    if (line) { const X = x0 + line / max * full; L.line(s, X, yb - 0.04, X, yb + 3 * st, { color: C.dark, w: 1.75, dash: true }); L.text(s, '指令的一半', X + 0.08, yb + st * 0.4, 1.15, 0.3, { fontSize: F.small, color: C.dark }); }
  };
  const r = D.k4_example.rate, hA = (G.y1 - G.y0 - 0.16) / 2;
  data(G.y0, hA, '失效 3 个电机', '左前髋、左前小腿、左后小腿', '该回合失效后平均速度（m/s）', ['0.34', '0.17', '0.87'], 1.02, 0.51);
  data(G.y0 + hA + 0.16, hA, '失效 4 个电机', '左前大腿、左前轮、左后轮、右后轮', '该组合的行驶成功率', NET.map((n) => L.pct(r[n.key]) + '%'), 55);
  L.conclude(s, '示例回合中，两种对照网络速度降到指令的一半以下，共享网络继续行驶');
};
