// 第 10 页：4.2 典型失效场景对比（论文 5.3 节示例回合、5.7 节失效 4 个电机的一类）
module.exports = function (pres, L) {
  const { C, F, G, D, NET } = L;
  const s = L.slide({ nav: 3, title: '4.2 典型失效场景对比' });
  const RH = 2.32, VW = RH * 1920 / 608, rw = L.rows([1, 1], undefined, G.y1 - G.y0 - 2 * RH);
  const PX = [[0, 620], [650, 1270], [1300, 1920]], k = VW / 1920, res = ['速度不达标', '速度不达标', '行驶成功'];
  const scene = (r, file, name, descr, title, bad, vals, fmt, max, extra) => {
    L.video(s, file, r.x, r.y, VW, RH, { name, descr, dur: 14000 });
    // 三种网络的名称条盖住视频自带的小字标题
    PX.forEach(([a, b], i) => L.rect(s, r.x + a * k - 0.01, r.y - 0.01, (b - a) * k + 0.02, 0.36, { fill: NET[i].color, color: C.white, text: [{ text: NET[i].name, options: { fontSize: 16, bold: true } }, { text: '　' + res[i], options: { fontSize: 14 } }], name: '网络名称' }));
    const b = { x: r.x + VW + G.gap, y: r.y, w: G.w - VW - G.gap, h: RH }, p = L.panel(s, { ...b, title });
    L.block(s, r.x + VW + G.gap / 2, r.y + RH / 2);
    L.text(s, [{ text: '失效：', options: { bold: true, color: C.red } }, { text: bad }], p.x, p.y - 0.04, p.w, 0.3, { wrap: false });
    const x0 = p.x + 0.95, full = p.w - 0.95 - 0.8, y0 = p.y + (extra ? 0.62 : 0.44), st = extra ? 0.375 : 0.43, bh = st * 0.78;
    vals.forEach((v, i) => {
      const y = y0 + i * st, w = Number(v) / max * full;
      L.text(s, NET[i].name, p.x, y, 0.9, bh);
      L.rect(s, x0, y, w, bh, { fill: NET[i].color, name: '数据条' });
      L.text(s, fmt(v), p.x + p.w - 0.8, y, 0.8, bh, { align: 'right', fontSize: i === 2 ? 20 : 16, bold: i === 2, color: i === 2 ? C.orange : C.ink });
    });
    L.line(s, x0, y0 - 0.05, x0, y0 + 3 * st, { color: C.ink, w: 1 });
    if (extra) extra(p, x0, full, y0, st);
  };
  scene(rw[0], 'k3', '视频失效3个', '示例回合：失效 3 个电机，自左至右为整机、对称、共享网络', '失效 3 个电机：失效后平均速度', '左前髋、左前小腿、左后小腿', ['0.34', '0.17', '0.87'], (v) => v, 1.02, (p, x0, full, y0, st) => {
    const X = (f) => x0 + f * full;
    [[0.5, C.dark, '达标线：指令的一半'], [1, C.sub, '指令 1.02 m/s']].forEach(([f, c, t]) => {
      L.line(s, X(f), y0 - 0.06, X(f), y0 + 3 * st, { color: c, w: 1.5, dash: true });
      L.text(s, t, f === 1 ? p.x + p.w - 1.4 : X(f) - 1.45, y0 - 0.33, f === 1 ? 1.4 : 1.8, 0.26, { fontSize: F.small, color: c, align: 'right', bold: f < 1 });
    });
  });
  const e = D.k4_example.rate;
  scene(rw[1], 'k4', '视频失效4个', '示例回合：失效 4 个电机，自左至右为整机、对称、共享网络', '失效 4 个电机：该组合行驶成功率', '左前大腿、左前轮、左后轮、右后轮', NET.map((n) => L.pct(e[n.key])), (v) => v + '%', 55);
  L.conclude(s, '两种对照网络失效后速度降到指令的一半以下，共享网络继续行驶');
};
