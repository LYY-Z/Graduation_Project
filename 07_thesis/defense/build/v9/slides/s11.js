// 第 11 页：4.4 消融实验与鲁棒性验证（论文 5.2、5.5、5.6 节，表 5-2 至 5-5、表 5-7）。只写论文给出的差值
module.exports = function (pres, L) {
  const { C, F, G, D, P } = L;
  const s = L.slide({ nav: 3, title: '4.4 消融实验与鲁棒性验证', tag: '创新点 2、3', purpose: '分析性能提升来源，检验结论的鲁棒性（数值为行驶成功率之差，单位：百分点）' });
  const [a, b, c] = L.cols([1, 1, 1], { x: G.x, y: G.y0, w: G.w, h: 4.14 });
  const foot = (p, t) => L.text(s, t.map((q, i) => ({ text: q, options: { breakLine: i < t.length - 1 } })), p.x - 0.1, p.y + p.h - 0.64, p.w + 0.2, 0.64, { bold: true, color: C.dark, align: 'center' });

  const p = L.panel(s, { ...a, title: '消融实验（失效 2、3 个电机）', labelW: 3.72 });
  L.pic(s, P.FIG9 + '/b_ablation.png', p.x, p.y, p.w, '左：共享网络减去统一输入对称网络；右：取消前后换位后行驶成功率的变化');
  foot(p, ['输入统一后的差距来自', '参数共享与观测对齐']);

  const q = L.panel(s, { ...b, title: '更换评测集与仿真器' }), vw = 3.3, vh = vw * 612 / 1024, vx = q.x + (q.w - vw) / 2;
  L.video(s, 'mujoco', vx, q.y, vw, vh, { name: '视频MuJoCo', descr: 'MuJoCo 示例回合：共享网络，失效 3 个电机的行驶画面', dur: 11000 });
  L.note(s, 'MuJoCo 示例：共享网络，失效 3 个电机', q.x, q.y + vh + 0.03, q.w);
  const T = D.test_set.compare, U = D.mujoco.diff, big = (t) => ({ text: t, options: { bold: true, color: C.orange, fontSize: 20 } });
  L.table(s, [['与对称网络之差', '2 个', '3 个'], ['测试集', big(L.pp(T.k2.diff)), big(L.pp(T.k3.diff))], ['MuJoCo', big(L.pp(U.k2)), big(L.pp(U.k3))]], { x: q.x, y: q.y + q.h - 1.14, w: q.w, colW: [1.84, (q.w - 1.84) / 2, (q.w - 1.84) / 2], rowH: [0.38, 0.38, 0.38], fontSize: 18 });

  const r = L.panel(s, { ...c, title: '检测器在线给出失效标志' });
  L.text(s, '累积和（CUSUM）检测器', r.x, r.y, r.w, 0.32, { align: 'center' });
  L.text(s, '与对称网络之差', r.x, r.y + 0.42, r.w, 0.28, { fontSize: F.small, color: C.sub, align: 'center' });
  L.pic(s, P.FIG9 + '/b_detector.png', r.x, r.y + 0.8, r.w, '检测器闭环下共享网络与对称网络的行驶成功率之差');
  foot(r, ['检出率 > 99.9%', '检出延迟中位数 ' + D.detector.delay_median_s[0] + ' s']);
  L.note(s, '训练 1 万次迭代；除测试集外均为开发集。独立训练次数：共享、对称网络各 4 次，两种消融变体各 3 次，检测器一组各 2 次', G.x, G.y0 + 4.18, G.w);
  L.conclude(s, ['失效 2、3 个电机时，更换评测集、仿真器与标志来源，共享网络仍比对称网络高 ', L.num('7–13'), ' 个百分点']);
};
