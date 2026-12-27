// 第 11 页：4.4 消融实验与验证（论文 5.2、5.5、5.6 节，表 5-2 至 5-5、表 5-7）。只写论文给出的差值
module.exports = function (pres, L) {
  const { C, F, G, D, P } = L;
  const s = L.slide({ nav: 3, title: '4.4 消融实验与验证', purpose: '分析性能提升来源，检验结论在不同评测集、仿真器与在线检测下是否成立' });
  if (Number(D.detector.delay_median_s[0]) !== 0.06) throw new Error('检出延迟不符');
  const [a, b, c] = L.cols([1, 1, 1], { x: G.x, y: G.y0, w: G.w, h: G.y1 - G.y0 });

  // ── 消融实验 ──
  const p = L.panel(s, { ...a, title: '消融实验（百分点）' });
  L.pic(s, P.FIG9 + '/b_ablation.png', p.x, p.y + 0.02, p.w, '左：共享网络减去统一输入对称网络；右：取消前后换位后行驶成功率的变化');
  const fh = 0.74;
  L.rect(s, p.x, p.y + p.h - fh, p.w, fh, { fill: C.pale, name: '结论底' });
  L.text(s, [{ text: '输入统一后的差距来自', options: { breakLine: true } }, { text: '参数共享与观测对齐', options: {} }], p.x, p.y + p.h - fh, p.w, fh, { bold: true, color: C.dark, align: 'center' });

  // ── 更换评测集与仿真器 ──
  const q = L.panel(s, { ...b, title: '更换评测集与仿真器' }), vw = q.w, vh = vw * 612 / 1024;
  L.video(s, 'mujoco', q.x, q.y, vw, vh, { name: '视频MuJoCo', descr: 'MuJoCo 示例回合：共享网络，失效 3 个电机的行驶画面', dur: 11000 });
  L.tag(s, 'MuJoCo', q.x, q.y, 1.1, 0.32, { fill: C.dark, fontSize: F.body });
  const T = D.test_set.compare, U = D.mujoco.diff, big = (t) => ({ text: t, options: { bold: true, color: C.orange, fontSize: 20 } }), c0 = 1.9, y = q.y + vh + 0.14, rh = (q.y + q.h - y) / 3;
  L.table(s, [['与对称网络之差', '失效 2 个', '失效 3 个'].map((t, i) => (i ? t.replace('失效 ', '') : t)), ['测试集', big(L.pp(T.k2.diff)), big(L.pp(T.k3.diff))], ['MuJoCo', big(L.pp(U.k2)), big(L.pp(U.k3))]], { x: q.x, y, w: q.w, colW: [c0, (q.w - c0) / 2, (q.w - c0) / 2], rowH: Array(3).fill(rh), fontSize: 16 });

  // ── 在线失效检测 ──
  const r = L.panel(s, { ...c, title: '检测器在线给出失效标志' });
  L.text(s, '累积和（CUSUM）检测器', r.x, r.y, r.w, 0.34, { align: 'center', bold: true, color: C.dark });
  const ph = L.pic(s, P.FIG9 + '/b_detector.png', r.x, r.y + 0.44, r.w, '检测器闭环下共享网络与对称网络的行驶成功率之差');
  const y2 = r.y + 0.44 + ph + 0.14, H = r.y + r.h - y2, bw = (r.w - 0.14) / 2;
  [['检出率', '> 99.9%'], ['检出延迟中位数', '0.06 s']].forEach(([t, v], i) => {
    const x = r.x + i * (bw + 0.14);
    L.rect(s, x, y2, bw, H, { fill: C.pale, name: '数据底' });
    L.text(s, [{ text: t, options: { fontSize: 16, breakLine: true } }, { text: v, options: { fontSize: 22, bold: true, color: C.main } }], x, y2, bw, H, { align: 'center' });
  });
  L.conclude(s, ['更换评测集、仿真器与标志来源，共享网络仍比对称网络高 ', L.num('7–13'), ' 个百分点']);
};
