// 第 17 页（备查页）：在线失效检测验证（论文 3.3 节"失效标志的序贯检测"、5.6 节"失效标志的影响"，图 5-5）
module.exports = function (pres, L) {
  const { C, F, G, D, P } = L;
  const s = L.slide({ nav: null, title: '备查：在线失效检测验证' });
  if (Number(D.detector.delay_median_s[0]) !== 0.06) throw new Error('检出延迟不符');
  const h = G.y1 - G.y0, wA = 4.633, wB = 2.9, wC = 4.3, a = { x: G.x, y: G.y0, w: wA, h }, b = { x: a.x + wA + G.gap, y: G.y0, w: wB, h }, c = { x: a.x + wA + wB + 2 * G.gap, y: G.y0, w: wC, h };
  const p = L.panel(s, { ...a, title: '检测与控制闭环' });
  const go = (x1, y1, x2, y2, o = {}) => L.line(s, x1, y1, x2, y2, { color: C.dark, w: 2.25, head: true, ...o });
  const wl = 2.3, wr = 1.35, bh = 0.74, g = 0.34, xr = p.x + p.w - wr, Y = [0, 1, 2].map((i) => p.y + 0.02 + i * (bh + g));
  const box = (t, x, y, w, o = {}) => { L.rect(s, x, y, w, bh, { fill: C.white, line: C.dark, lw: 1.5, name: '框', ...o }); L.text(s, t.map((q, i) => ({ text: q, options: { breakLine: i < t.length - 1 } })), x, y, w, bh, { align: 'center', bold: true, color: o.tc || C.ink }); };
  box(['电机预测力矩', '与测量力矩'], p.x, Y[0], wl, { fill: C.light, line: C.main }); box(['累积和（CUSUM）', '检测器'], p.x, Y[1], wl, { fill: C.main, line: C.main, tc: C.white }); box(['失效标志'], p.x, Y[2], wl, { line: C.red, tc: C.red });
  box(['机器人'], xr, Y[0], wr); box(['策略网络'], xr, Y[2], wr, { fill: C.orange, line: C.orange, tc: C.white });
  const cl = p.x + wl / 2, cr = xr + wr / 2;
  go(cl, Y[0] + bh, cl, Y[1]); go(cl, Y[1] + bh, cl, Y[2]); go(p.x + wl, Y[2] + bh / 2, xr, Y[2] + bh / 2); go(cr, Y[2], cr, Y[0] + bh); go(xr, Y[0] + bh / 2, p.x + wl, Y[0] + bh / 2);
  L.text(s, '动作', cr + 0.08, Y[1] + bh / 2 - 0.16, 0.55, 0.32);
  const y = Y[2] + bh + 0.28, H = p.y + p.h - y, bw = (p.w - 0.16) / 2;
  [['检出率', '> 99.9%', C.main], ['检出延迟中位数', '0.06 s', C.main]].forEach(([t, v, k], i) => { const x = p.x + i * (bw + 0.16); L.rect(s, x, y, bw, H, { fill: C.pale, name: '数据底' }); L.rect(s, x, y, 0.07, H, { fill: k, name: '数据边' }); L.text(s, [{ text: t, options: { breakLine: true } }, { text: v, options: { fontSize: 24, bold: true, color: k } }], x + 0.07, y, bw - 0.07, H, { align: 'center' }); });

  const q = L.panel(s, { ...b, title: '闭环行驶成功率之差' }); L.pic(s, P.FIG10 + '/b_detector.png', q.x, q.y + (q.h - q.w * 1140 / 780) / 2, q.w, '检测器闭环下共享网络与对称网络的行驶成功率之差');
  const r = L.panel(s, { ...c, title: '失效标志延迟（失效 3 个电机）' }); L.pic(s, P.FIG10 + '/b_delay.png', r.x, r.y + (r.h - r.w * 1140 / 1200) / 2, r.w, '失效 3 个电机时，失效标志延迟下三种网络的行驶成功率');
  L.conclude(s, ['检测器在线给出失效标志，失效 2、3 个电机时共享网络仍比对称网络高 ', L.num('8、11'), ' 个百分点']);
};
