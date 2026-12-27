// 第 16 页：4.x 鲁棒性验证（论文 5.2 节测试集与留出集，5.6 节检测器与跨仿真器，表 5-2、5-5、5-7）
module.exports = function (pres, L) {
  const { C, F, G, D, P } = L;
  const s = L.slide({ nav: 3, title: '4.6 鲁棒性验证', tag: '工作 4' });
  const [a, b, c] = L.cols([4.65, 3.85, 3.333]), T = D.test_set.compare, U = D.mujoco.diff;
  // 测试集三个差值、留出集两个差值（论文 5.2 节正文），取整到个位
  const HO = { k3: 0.579 - 0.497, k4: 0.275 - 0.186 }, tk4 = 0.243 - 0.164;
  if ([L.pp(T.k2.diff), L.pp(T.k3.diff), L.pp(tk4), L.pp(HO.k3), L.pp(HO.k4), L.pp(U.k2), L.pp(U.k3)].join() !== '+8,+13,+8,+8,+9,+7,+9') throw new Error('第 15 页差值不符');
  const data = (x, y, w, h, v, u, t, col) => { L.rect(s, x, y, w, h, { fill: C.pale, name: '数据底' }); L.rect(s, x, y, 0.07, h, { fill: col, name: '数据边' }); L.text(s, [{ text: v, options: { fontSize: 24, bold: true, color: col } }, { text: u, options: { bold: true, color: col, breakLine: true } }, { text: t, options: { fontSize: F.small } }], x + 0.09, y, w - 0.1, h, { align: 'center', wrap: false }); };

  // ── 更换评测集 ──
  const p = L.panel(s, { ...a, title: '更换评测集' }), big = (t) => ({ text: t, options: { bold: true, color: C.orange, fontSize: 28 } }), RH = [0.56, 1.3, 1.3], th = RH.reduce((q, r) => q + r), t0 = p.y + (p.h - th - 0.9) / 2;
  L.text(s, '共享网络相对对称网络的提升 / 百分点', p.x, t0, p.w, 0.34, { bold: true, color: C.dark, align: 'center', wrap: false });
  const set = (t, n) => ({ text: [{ text: t, options: { bold: true, breakLine: true } }, { text: '（' + n + ' 类）', options: { fontSize: F.small } }] }), c0 = 1.2, cw = (p.w - c0) / 3;
  L.table(s, [['评测集', ...[2, 3, 4].map((k) => ({ text: '失效 ' + k + ' 个', options: { fontSize: F.small } }))], [set('测试集', 244), big('+8'), big('+13'), big('+8')], [set('留出集', 216), '—', big('+8'), big('+9')]],
    { x: p.x, y: t0 + 0.5, w: p.w, colW: [c0, cw, cw, cw], rowH: RH, fontSize: F.body });
  L.text(s, '留出集仅含失效 3、4 个电机的类', p.x, t0 + 0.5 + th + 0.1, p.w, 0.3, { fontSize: F.small, align: 'center' });

  // ── 更换仿真器 ──
  const q = L.panel(s, { ...b, title: '更换仿真器：MuJoCo' }), vw = q.w, vh = vw * 612 / 1024, g = 0.14;
  L.video(s, 'mujoco', q.x, q.y, vw, vh, { name: '视频MuJoCo', descr: 'MuJoCo 示例回合：共享网络，失效 3 个电机的行驶画面', dur: 11000 });
  const y1 = q.y + vh + g, h1 = (q.y + q.h - y1 - g) / 2;
  data(q.x, y1, q.w, h1, '+7、+9', ' 个百分点', '失效 2、3 个电机时高于对称网络', C.orange);
  data(q.x, y1 + h1 + g, q.w, h1, '≤ 1.3', ' 个百分点', '两仿真器的行驶成功率均值相差', C.main);

  // ── 检测器在线给出失效标志 ──
  const r = L.panel(s, { ...c, labelSize: 16, title: '失效标志由检测器在线给出' }), gw = 3.0;
  L.text(s, '累积和（CUSUM）检测器', r.x - 0.05, r.y - 0.02, r.w + 0.1, 0.32, { bold: true, color: C.dark, align: 'center', wrap: false });
  L.pic(s, P.FIG13 + '/b_detector.png', r.x + (r.w - gw) / 2, y1 - g - 1.8 + 0.02, gw, '检测器在线给出失效标志时，共享网络与对称网络的行驶成功率之差：失效 2 个电机 +8，失效 3 个电机 +11 个百分点');
  data(r.x, y1, r.w, h1, '> 99.9%', '', '检出率', C.main); data(r.x, y1 + h1 + g, r.w, h1, '0.06 s', '', '检出延迟中位数', C.main);
  L.conclude(s, ['失效 2、3 个电机时，更换条件后仍比对称网络高 ', L.num('7–13'), ' 个百分点']);
};
