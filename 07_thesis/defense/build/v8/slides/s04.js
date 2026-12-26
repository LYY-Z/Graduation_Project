// 第 4 页：2 研究内容与技术路线（论文 1.3 节）。四步示意：失效标志矩阵 → 腿网络 → 对照与变体 → 两个仿真器
module.exports = function (pres, L) {
  const { C, G, D } = L;
  const s = L.slide({ nav: 1, title: '2 研究内容与技术路线', claim: '围绕腿间参数共享的思路开展四项研究内容，其中共享网络设计为核心' });
  if (D.combos.total !== 2516) throw new Error('第 4 页组合数不符');
  const gap = 0.55, w = (G.w - 3 * gap) / 4, y = 2.85, h = 3.1, vy = y + 0.25, X = (i) => G.x + i * (w + gap);
  const names = ['失效建模与评测', '共享网络设计', '对照与消融实验', '系统实现与验证'], res = ['2516 种失效组合', '四条腿共用同一腿网络', '3 种网络、2 个变体', '两个仿真器结论一致'];
  names.forEach((t, i) => {
    const o = i === 1, x = X(i), c = o ? C.orange : C.main;
    L.text(s, [{ text: String(i + 1), options: { fontSize: 28 } }], x, y - 0.62, w, 0.52, { bold: true, color: c, align: 'center', name: '步骤序号' });
    L.rect(s, x, y, w, h, { fill: o ? C.orangePale : C.white, line: c, lw: o ? 3 : 1.5, name: '研究内容框' });
    L.text(s, t, x, y + h - 0.68, w, 0.5, { fontSize: 24, bold: true, color: o ? C.orange : C.dark, align: 'center' });
    L.text(s, res[i], x - 0.2, y + h + 0.2, w + 0.4, 0.42, { fontSize: 20, align: 'center' });
    if (i) L.block(s, x - gap / 2, y + h / 2, { len: 0.36, th: 0.34 });
  });
  // 1 16 位失效标志：行为髋、大腿、小腿、轮，列为四条腿，1 为失效
  { const u = 0.44, uh = 0.4, x0 = X(0) + (w - 4 * u) / 2, bad = ['0,2', '1,0', '3,3'];
    for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) { const f = bad.includes(r + ',' + c); L.rect(s, x0 + c * u, vy + r * uh, u, uh, { fill: f ? C.red : C.white, line: C.gray, lw: 1, text: f ? '1' : '0', fontSize: 18, bold: f, color: f ? C.white : C.sub, name: '标志位' }); }
    L.text(s, '4 类 × 4 腿失效标志', X(0), vy + 4 * uh + 0.08, w, 0.32, { fontSize: 18, align: 'center' }); }
  // 2 四条腿 → 同一腿网络
  { const x = X(1) + 0.12, W = w - 0.24, u = 0.52, g = (W - 4 * u) / 3; ['左前', '右前', '左后', '右后'].forEach((t, i) => { const q = x + i * (u + g); L.text(s, t, q - 0.05, vy + 0.08, u + 0.1, 0.4, { fontSize: 18, bold: true, color: C.dark, align: 'center' }); L.line(s, q + u / 2, vy + 0.53, q + u / 2, vy + 1.05, { color: C.dark, w: 2, head: true }); }); L.rect(s, x, vy + 1.1, W, 0.72, { fill: C.orange, text: '同一腿网络', fontSize: 22, bold: true, color: C.white, name: '腿网络' }); }
  // 3 三种网络与两个变体
  { const x = X(2) + 0.17, W = w - 0.34; [['整机网络', C.gray], ['对称网络', C.main], ['共享网络', C.orange], ['统一输入变体', null], ['无前后换位变体', null]].forEach(([t, c], i) => L.rect(s, x, vy + i * 0.41, W, 0.34, { fill: c || C.white, line: c || C.sub, lw: 1.25, dash: !c, text: t, fontSize: 18, bold: !!c, color: c ? C.white : C.ink, name: '比较对象' })); }
  // 4 两个仿真器
  { const vw = (w - 0.32) / 2; [['a_after.jpg', 'Isaac Lab'], ['a_mujoco.jpg', 'MuJoCo']].forEach(([f, t], i) => { const x = X(3) + 0.12 + i * (vw + 0.08), q = L.pic(s, f, x, vy + 0.3, vw, t + ' 仿真画面'); L.text(s, t, x - 0.05, vy + 0.3 + q + 0.08, vw + 0.1, 0.34, { fontSize: 18, align: 'center' }); }); }
};
