// 第 13 页：4.4 消融实验与跨仿真器验证（论文 5.2、5.5、5.6 节，表 5-2 至 5-4、表 5-7）。只写论文给出的差值
module.exports = function (pres, L) {
  const { C, G, D, P } = L;
  const s = L.slide({ nav: 3, title: '4.4 消融实验与跨仿真器验证', tag: '创新点 2', purpose: '分析性能提升来源，检验结论在不同评测集与仿真器上是否成立' });
  const h = G.y1 - G.y0, a = { x: G.x, y: G.y0, w: 5.9, h }, b = { x: G.x + 5.9 + G.gap, y: G.y0, w: G.w - 5.9 - G.gap, h };
  const p = L.panel(s, { ...a, title: '消融实验：行驶成功率之差（百分点）' });
  L.pic(s, P.FIG10 + '/b_ablation.png', p.x, p.y + 0.02, p.w, '左：共享网络减去统一输入对称网络；右：取消前后换位后行驶成功率的变化');
  L.rect(s, p.x, p.y + p.h - 0.44, p.w, 0.44, { fill: C.pale, color: C.dark, bold: true, name: '结论底', text: '输入统一后的差距来自参数共享与观测对齐' });

  const q = L.panel(s, { ...b, title: '更换评测集与仿真器' }), vw = 4.0, vh = vw * 612 / 1024, tx = q.x + vw + 0.15;
  L.video(s, 'mujoco', q.x, q.y, vw, vh, { name: '视频MuJoCo', descr: 'MuJoCo 示例回合：共享网络，失效 3 个电机的行驶画面', dur: 11000 });
  L.rect(s, tx, q.y, q.x + q.w - tx, vh, { fill: C.pale, name: '说明底' });
  L.text(s, [{ text: 'MuJoCo', options: { bold: true, fontSize: 20, color: C.main, breakLine: true } }, { text: '共享网络', options: { bold: true, color: C.orange, breakLine: true } }, { text: '失效 3 个电机', options: {} }], tx, q.y, q.x + q.w - tx, vh, { align: 'center', lineSpacingMultiple: 1.25 });
  const T = D.test_set.compare, U = D.mujoco.diff, big = (t) => ({ text: t, options: { bold: true, color: C.orange, fontSize: 20 } }), c0 = 3.1, y = q.y + vh + 0.14, rh = (q.y + q.h - y) / 3;
  L.table(s, [['与对称网络之差（百分点）', '失效 2 个', '失效 3 个'], ['测试集', big(L.pp(T.k2.diff)), big(L.pp(T.k3.diff))], ['MuJoCo', big(L.pp(U.k2)), big(L.pp(U.k3))]], { x: q.x, y, w: q.w, colW: [c0, (q.w - c0) / 2, (q.w - c0) / 2], rowH: Array(3).fill(rh), fontSize: 18 });
  L.conclude(s, ['更换评测集与仿真器，共享网络仍比对称网络高 ', L.num('7–13'), ' 个百分点']);
};
