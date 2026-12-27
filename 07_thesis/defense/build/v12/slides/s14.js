// 第 14 页：4.5 鲁棒性验证（论文 5.2 节测试集与留出集，5.6 节检测器与跨仿真器，表 5-2、5-5、5-7）
module.exports = function (pres, L) {
  const { C, F, G, D, P } = L;
  const s = L.slide({ nav: 3, title: '4.5 鲁棒性验证', purpose: '更换评测集、仿真器与失效标志来源，检验上述结论是否仍然成立' });
  const [a, b, c] = L.cols([4.55, 3.8, 3.48]), T = D.test_set.compare, U = D.mujoco.diff;
  // 测试集三个差值、留出集两个差值（论文 5.2 节正文），取整到个位
  const HO = { k3: 0.579 - 0.497, k4: 0.275 - 0.186 }, tk4 = 0.243 - 0.164;
  if ([L.pp(T.k2.diff), L.pp(T.k3.diff), L.pp(tk4), L.pp(HO.k3), L.pp(HO.k4), L.pp(U.k2), L.pp(U.k3)].join() !== '+8,+13,+8,+8,+9,+7,+9') throw new Error('第 14 页差值不符');
  const data = (x, y, w, h, v, u, t, col) => { L.rect(s, x, y, w, h, { fill: C.pale, name: '数据底' }); L.rect(s, x, y, 0.07, h, { fill: col, name: '数据边' }); L.text(s, [{ text: v, options: { fontSize: 24, bold: true, color: col } }, { text: u, options: { bold: true, color: col, breakLine: true } }, ...t.map((q, i) => ({ text: q, options: { fontSize: F.small, breakLine: i < t.length - 1 } }))], x + 0.09, y, w - 0.1, h, { align: 'center', wrap: false }); };

  // ── 更换评测集 ──
  const p = L.panel(s, { ...a, title: '更换评测集' }), big = (t) => ({ text: t, options: { bold: true, color: C.orange, fontSize: 24 } });
  L.text(s, [{ text: '共享网络相对对称网络的提升', options: { bold: true, color: C.dark, breakLine: true } }, { text: '（百分点）', options: { bold: true, color: C.dark } }], p.x, p.y - 0.02, p.w, 0.62, { align: 'center' });
  const set = (t, n) => ({ text: [{ text: t, options: { bold: true, breakLine: true } }, { text: '（' + n + ' 类）', options: {} }] });
  L.table(s, [['评测集', '失效 2 个', '失效 3 个', '失效 4 个'], [set('测试集', 244), big('+8'), big('+13'), big('+8')], [set('留出集', 216), '—', big('+8'), big('+9')]],
    { x: p.x, y: p.y + 0.68, w: p.w, colW: [1.12, (p.w - 1.12) / 3, (p.w - 1.12) / 3, (p.w - 1.12) / 3], rowH: [0.42, 0.78, 0.78], fontSize: F.small });
  const y = p.y + 2.8, H = p.y + p.h + 0.02 - y;
  L.rect(s, p.x, y, p.w, H, { fill: C.pale, name: '说明底' });
  L.text(s, [{ text: '两个评测集均未用于方法选择；', options: { breakLine: true } }, { text: '留出集不含失效 2 个电机的类', options: {} }], p.x + 0.1, y, p.w - 0.2, H, { align: 'center' });

  // ── 更换仿真器 ──
  const q = L.panel(s, { ...b, title: '更换仿真器：MuJoCo' }), vw = 3.1, vh = vw * 612 / 1024;
  L.video(s, 'mujoco', q.x + (q.w - vw) / 2, q.y, vw, vh, { name: '视频MuJoCo', descr: 'MuJoCo 示例回合：共享网络，失效 3 个电机的行驶画面', dur: 11000 });
  L.text(s, '共享网络，失效 3 个电机的示例', q.x, q.y + vh + 0.03, q.w, 0.28, { fontSize: F.small, align: 'center', wrap: false });
  const y1 = q.y + vh + 0.38, h1 = (q.y + q.h + 0.02 - y1 - 0.1) / 2;
  data(q.x, y1, q.w, h1, '+7、+9', ' 个百分点', ['失效 2、3 个电机时高于对称网络'], C.orange);
  data(q.x, y1 + h1 + 0.1, q.w, h1, '≤ 1.3', ' 个百分点', ['两仿真器的行驶成功率均值相差'], C.main);

  // ── 检测器在线给出失效标志 ──
  const r = L.panel(s, { ...c, labelSize: 16, title: '失效标志由检测器在线给出' }), gw = 3.1;
  L.text(s, '累积和（CUSUM）检测器', r.x, r.y - 0.02, r.w, 0.32, { bold: true, color: C.dark, align: 'center', wrap: false });
  L.text(s, '与对称网络之差（百分点）', r.x - 0.05, r.y + 0.32, r.w + 0.1, 0.28, { fontSize: F.small, align: 'center', wrap: false });
  L.pic(s, P.FIG12 + '/b_detector.png', r.x + (r.w - gw) / 2, r.y + 0.61, gw, '检测器在线给出失效标志时，共享网络与对称网络的行驶成功率之差：失效 2 个电机 +8，失效 3 个电机 +11 个百分点');
  data(r.x, y1, r.w, h1, '> 99.9%', '', ['检出率'], C.main); data(r.x, y1 + h1 + 0.1, r.w, h1, '0.06 s', '', ['检出延迟中位数'], C.main);
  L.conclude(s, ['更换评测集、仿真器与失效标志来源，失效 2、3 个电机时共享网络仍高 ', L.num('7–13'), ' 个百分点']);
};
