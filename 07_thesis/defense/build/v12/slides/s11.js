// 第 11 页：4.2 失效场景示例（论文 5.3 节示例回合、5.7 节失效 4 个电机的一类；回合结局见 media/README.md）
module.exports = function (pres, L) {
  const { C, F, G, D, NET } = L;
  const s = L.slide({ nav: 3, title: '4.2 失效场景示例', purpose: '通过两组失效组合的示例回合，直观比较三种网络失效后的运动情况' });
  const VW = 7.1, k = VW / 1920, VH = 480 * k, hh = 0.42, g = 0.1, y1 = G.y0 + hh, y2 = y1 + VH + g;
  [0, 650, 1300].forEach((a, i) => L.rect(s, G.x + a * k, G.y0, 620 * k, hh, { fill: NET[i].color, color: C.white, name: '网络名称', text: [{ text: NET[i].name, options: { fontSize: 18, bold: true } }, { text: ' ' + ['速度不达标', '速度不达标', '行驶成功'][i], options: { fontSize: 16 } }] }));
  L.video(s, '../v8/b_k3', G.x, y1, VW, VH, { name: '视频失效3个', descr: '示例回合：失效 3 个电机，自左至右为整机、对称、共享网络', dur: 12600 });
  L.video(s, '../v8/b_k4', G.x, y2, VW, VH, { name: '视频失效4个', descr: '示例回合：失效 4 个电机，自左至右为整机、对称、共享网络', dur: 12600 });
  L.text(s, '红色：失效电机所带动的连杆', G.x, y2 + VH + 0.04, VW, G.y1 - y2 - VH - 0.04, { fontSize: F.small, align: 'center' });
  const x = G.x + VW + G.gap, w = G.x + G.w - x, hA = (G.y1 - G.y0 - 0.2) / 2;
  const data = (y, title, bad, metric, vals, max, line) => {
    const p = L.panel(s, { x, y, w, h: hA, title });
    L.text(s, bad, p.x, p.y - 0.06, p.w, 0.3, { color: C.red, bold: true, align: 'center', wrap: false });
    L.text(s, metric, p.x, p.y + 0.24, p.w, 0.3, { fontSize: 16, align: 'center', wrap: false });
    const x0 = p.x + 1.76, full = p.w - 1.76, yb = p.y + 0.62, st = (p.y + p.h + 0.06 - yb) / 3, bh = st * 0.78;
    vals.forEach((v, i) => {
      const yy = yb + i * st, me = i === 2;
      L.text(s, NET[i].name, p.x, yy, 1.05, bh, { bold: me, color: me ? C.orange : C.ink });
      L.text(s, v, p.x + 1.06, yy, 0.62, bh, { align: 'right', bold: true, color: me ? C.orange : C.ink });
      L.rect(s, x0, yy, parseFloat(v) / max * full, bh, { fill: NET[i].color, name: '数据条' });
    });
    if (line) { const X = x0 + line / max * full; L.line(s, X, yb - 0.03, X, yb + 3 * st - 0.04, { color: C.dark, w: 1.75, dash: true }); L.text(s, [{ text: '指令速度的', options: { breakLine: true } }, { text: '一半：0.51', options: {} }], X + 0.08, yb, 1.35, st * 1.85, { fontSize: F.small, color: C.dark }); }
  };
  const r = D.k4_example.rate;
  data(G.y0, '示例一：失效 3 个电机', '左前髋、左前小腿、左后小腿', '该回合失效后平均速度 / (m/s)', ['0.34', '0.17', '0.87'], 1.1, 0.51);
  data(G.y0 + hA + 0.2, '示例二：失效 4 个电机', '左前大腿、左前轮、左后轮、右后轮', '该失效组合的行驶成功率 / %（各次训练均值）', NET.map((n) => L.pct(r[n.key])), 55);
  L.conclude(s, '两组示例中，共享网络失效后的行驶表现均好于两种对照网络');
};
