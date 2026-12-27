// 第 13 页：4.4 鲁棒性验证（论文 5.2 节测试集，5.6 节检测器与跨仿真器，表 5-2、5-5、5-7）。三种条件用同一张图比较
module.exports = function (pres, L) {
  const { C, F, G, D } = L, T = D.test_set.compare, U = D.mujoco.diff;
  const s = L.slide({ nav: 3, title: '4.5 鲁棒性验证' });
  // 检测器：论文表 5-5，共享 0.807、0.514，对称 0.728、0.408
  const V = [[T.k2.diff, T.k3.diff], [U.k2, U.k3], [0.807 - 0.728, 0.514 - 0.408]].map((r) => r.map((v) => Number(v)));
  if (V.flat().map((v) => L.pp(v)).join() !== '+8,+13,+7,+9,+8,+11') throw new Error('第 13 页差值不符 ' + V);
  const wA = 7.5, a = { x: G.x, y: G.y0, w: wA, h: G.y1 - G.y0 }, b = { x: G.x + wA + G.gap, y: G.y0, w: G.w - wA - G.gap, h: a.h };
  const p = L.panel(s, { ...a, title: '共享网络相对对称网络的成功率提升 / 百分点' }), base = p.y + 3.12, H = 2.3, u = p.w / 3, bw = 0.78;
  [['失效 2 个电机', '#'], ['失效 3 个电机', '']].forEach(([t], i) => { const x = p.x + 1.5 + i * 2.2; L.rect(s, x, p.y + 0.06, 0.22, 0.22, { fill: i ? C.orange : C.main2, name: '图例' }); L.text(s, t, x + 0.3, p.y, 1.8, 0.34, { wrap: false }); });
  L.line(s, p.x, base, p.x + p.w, base, { color: C.dark });
  [['更换失效组合', '未参与方法选择的测试集'], ['更换仿真器', 'MuJoCo 物理仿真器'], ['在线检测失效', '由检测器给出失效标志']].forEach(([t, d], i) => {
    const x0 = p.x + i * u; V[i].forEach((v, j) => { const h = H * v / 0.135, x = x0 + u / 2 - bw - 0.05 + j * (bw + 0.1); L.rect(s, x, base - h, bw, h, { fill: j ? C.orange : C.main2, name: '提升柱' }); L.text(s, L.pp(v), x - 0.1, base - h - 0.42, bw + 0.2, 0.4, { fontSize: 24, bold: true, color: j ? C.orange : C.main, align: 'center', wrap: false }); });
    L.text(s, [{ text: t, options: { bold: true, color: C.dark, fontSize: 20, breakLine: true } }, { text: d, options: { fontSize: F.small } }], x0, base + 0.1, u, 0.9, { align: 'center', wrap: false });
  });
  const q = L.panel(s, { ...b, title: 'MuJoCo 仿真验证' }), vh = q.w * 612 / 1024;
  L.video(s, 'mujoco', q.x, q.y, q.w, vh, { name: '视频MuJoCo', descr: 'MuJoCo 示例回合：共享网络，失效 3 个电机的行驶画面', dur: 11000 });
  const y = q.y + vh + 0.14; L.rect(s, q.x, y, q.w, q.y + q.h - y, { fill: C.pale, name: '说明底', wrap: false, text: [{ text: '失效 3 个电机', options: { bold: true, color: C.red, breakLine: true } }, { text: '共享网络仍保持直立并继续行驶', options: {} }] });
  L.conclude(s, ['更换评测条件后，共享网络仍比对称网络高 ', L.num('7–13'), ' 个百分点']);
};
