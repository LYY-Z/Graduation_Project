// 第 12 页：4.3 失效场景示例（论文 5.3 节示例回合；失效 4 个电机的回合见 media/SELECTION_RULE_examples_v2.md V6）。两段视频，右侧为该回合失效后平均速度
module.exports = function (pres, L) {
  const { C, F, G, D, NET } = L, n = (t, o) => ({ text: t, options: { ...o } });
  const s = L.slide({ nav: 3, title: '4.3 失效场景示例' }), E = D.examples.k4;
  if ([E.speed.plain, E.speed.sym, E.speed.leg, E.cmd].join() !== '0.23,0.00,0.46,0.74') throw new Error('失效 4 个电机示例速度不符');
  L.text(s, [n('红色', { bold: true, color: C.red }), n('：失效电机所带动的连杆')], 8.6, 0.95, G.x + G.w - 8.6, 0.36, { align: 'right', wrap: false });
  const hh = 0.42, g = 0.12, VH = (G.y1 - G.y0 - hh - g) / 2, VW = VH * 4, k = VW / 1920, Y = [G.y0 + hh, G.y0 + hh + VH + g], x = G.x + VW + 0.2, w = G.x + G.w - x;
  [0, 650, 1300].forEach((a, i) => L.tag(s, NET[i].name, G.x + a * k, G.y0, 620 * k, hh, { fill: NET[i].color, fontSize: 20 }));
  L.tag(s, '失效后平均速度 / (m/s)', x, G.y0, w, hh, { fill: C.dark, wrap: false });
  [['失效 3 个电机', '左前髋、左前小腿、左后小腿', '1.02', ['0.34', '0.17', '0.87'], '../v8/b_k3', '视频失效3个'], ['失效 4 个电机', '左前大腿和三个轮电机', E.cmd, [E.speed.plain, E.speed.sym, E.speed.leg], '../v8/b_k4', '视频失效4个']].forEach(([t, bad, cmd, V, f, name], j) => {
    const y = Y[j]; L.video(s, f, G.x, y, VW, VH, { name, descr: '示例回合：' + t + '，自左至右为整机、对称、共享网络', dur: 12600 });
    L.rect(s, x, y, w, VH, { fill: C.pale, line: C.main, name: '数据框' });
    L.text(s, [n(t, { bold: true, color: C.red, fontSize: 20, breakLine: true }), n(bad, { fontSize: F.small })], x, y + 0.06, w, 0.62, { align: 'center', wrap: false });
    const x0 = x + 1.72, full = w - 1.72 - 0.15, yb = y + 0.74, st = 0.33, bh = 0.26, mx = Number(cmd);
    V.forEach((q, i) => { const yy = yb + i * st, me = i === 2, o = { bold: me, color: me ? C.orange : C.ink, fontSize: F.small }; L.text(s, NET[i].name, x + 0.12, yy, 0.95, bh, { ...o, wrap: false }); L.text(s, q, x + 1.06, yy, 0.56, bh, { ...o, bold: true, align: 'right' }); if (Number(q)) L.rect(s, x0, yy, Number(q) / mx * full, bh, { fill: NET[i].color, name: '速度条' }); });
    L.line(s, x0 + full, yb - 0.02, x0 + full, yb + 3 * st, { color: C.dark, w: 1.75, dash: true }); L.text(s, '指令 ' + Number(cmd).toFixed(2), x + w - 1.6, yb + 3 * st + 0.02, 1.52, 0.28, { fontSize: F.small, align: 'right', bold: true, color: C.dark, wrap: false });
  });
  L.conclude(s, '失效 3 个和 4 个电机的示例中，对照网络几乎停止或明显减速，共享网络继续行驶');
};
