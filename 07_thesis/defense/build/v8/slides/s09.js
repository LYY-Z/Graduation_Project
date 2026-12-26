// 第 9 页：4.2 示例回合（论文 5.3 节示例回合、5.7 节失效 4 个电机的一类）
module.exports = function (pres, L) {
  const { C, F, G, D, NET } = L;
  const s = L.slide({ nav: 3, title: '4.2 失效场景示例', claim: '示例回合中，相同失效组合与速度指令下，共享网络在失效后保持行驶' });
  const VW = 8.1, k = VW / 1920, VH = 480 * k, hh = 0.42, y1 = G.y0 + hh + 0.06, y2 = y1 + VH + 0.1;
  [0, 650, 1300].forEach((a, i) => L.rect(s, G.x + a * k, G.y0, 620 * k, hh, { fill: NET[i].color, color: C.white, bold: true, fontSize: 20, name: '网络名称', text: NET[i].name }));
  L.video(s, '../v8/b_k3', G.x, y1, VW, VH, { name: '视频失效3个', descr: '示例回合：失效 3 个电机，自左至右为整机、对称、共享网络', dur: 12600 });
  L.video(s, '../v8/b_k4', G.x, y2, VW, VH, { name: '视频失效4个', descr: '示例回合：失效 4 个电机，自左至右为整机、对称、共享网络', dur: 12600 });
  const x = G.x + VW + 0.45, w = G.x + G.w - x;
  L.text(s, '注：红色为失效电机所带动的连杆；上行三个失效电机中不含轮电机', G.x, y2 + VH + 0.05, VW, 0.3, { fontSize: F.small, color: C.sub });
  const data = (y, head, sub, metric, vals, max, line) => {
    const y9 = y + (sub ? 2.48 : VH), hd = sub ? 1.22 : 0.84;
    L.text(s, head, x, y, w, 0.36, { fontSize: 20, color: C.red, bold: true, wrap: false });
    if (sub) L.text(s, sub, x, y + 0.38, w, 0.34, { fontSize: 20, color: C.red });
    L.text(s, metric, x, y + hd - 0.46, w, 0.36, { fontSize: 20 });
    const yb = y + hd, st = (y9 - yb) / 3, bh = st * 0.8, x0 = x + 1.12, full = w - 1.12;   // 数值列在左，条形在右，颜色与视频上方名称条一致
    vals.forEach((v, i) => {
      const bw = parseFloat(v) / max * full, yy = yb + i * st;
      L.rect(s, x0, yy, bw, bh, { fill: NET[i].color, name: '数据条' });
      L.text(s, v, x, yy, 1.0, bh, { fontSize: i === 2 ? 24 : 20, align: 'right', wrap: false, bold: true, color: i === 2 ? C.orange : C.ink });
    });
    if (line) { const X = x0 + line / max * full; L.line(s, X, yb - 0.04, X, yb + 3 * st, { color: C.dark, w: 1.75, dash: true }); L.text(s, [{ text: '指令速度', options: { breakLine: true } }, { text: '的一半', options: {} }], X + 0.1, yb + st * 0.1, 1.25, 0.62, { fontSize: 18, color: C.dark }); }
  };
  const r = D.k4_example.rate;
  data(G.y0, '失效 3 个电机', '左前髋、左前小腿、左后小腿', '该回合失效后平均速度 / (m/s)', ['0.34', '0.17', '0.87'], 1.02, 0.51);
  data(y2, '失效 4 个电机（含 3 个轮电机）', null, '该组合的行驶成功率 / %', NET.map((n) => L.pct(r[n.key])), 50.5);
};
