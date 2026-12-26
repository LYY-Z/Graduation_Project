// 第 10 页：4.4 消融与泛化验证（论文 5.2、5.5、5.6 节）。只写论文给出的差值，不并列绝对值
module.exports = function (pres, L) {
  const { C, F, G, D, P } = L;
  const s = L.slide({ nav: 3, title: '4.4 消融与泛化验证', tag: '创新点 3', purpose: '检验提升来自哪里，换条件后是否保持（数字为行驶成功率之差，单位：百分点）' });
  const [a, b, c] = L.cols([3.86, 4.1, 3.86], undefined, 0.3065);
  const say = (p, t) => L.text(s, t, p.x - 0.08, p.y + p.h - 0.4, p.w + 0.16, 0.42, { bold: true, color: C.dark, align: 'center' });

  const p = L.panel(s, { ...a, title: '消融：失效 2、3 个电机' });
  L.pic(s, P.FIG7 + '/b_ablation.png', p.x, p.y + 0.02, p.w, '统一输入后的差值与取消前后换位后的差值');
  say(p, '参数共享与观测对齐带来提升');

  const q = L.panel(s, { ...b, title: '换失效组合、换仿真器' }), vh = q.w * 612 / 1024;
  L.video(s, 'mujoco', q.x, q.y, q.w, vh, { name: '视频MuJoCo', descr: 'MuJoCo 示例回合：共享网络，失效 3 个电机的行驶画面', dur: 11000 });
  L.text(s, 'MuJoCo 示例：共享网络，失效 3 个', q.x, q.y + vh + 0.02, q.w, 0.28, { fontSize: F.small, color: C.sub, align: 'center' });
  const T = D.test_set.compare, M = D.mujoco.diff, big = (t) => ({ text: t, options: { bold: true, color: C.orange, fontSize: 20 } });
  L.table(s, [['较对称网络', '2 个', '3 个'], ['测试集', big(L.pp(T.k2.diff)), big(L.pp(T.k3.diff))], ['MuJoCo', big(L.pp(M.k2)), big(L.pp(M.k3))]], { x: q.x, y: q.y + vh + 0.36, w: q.w, colW: [1.8, 1.0, 1.0], rowH: [0.38, 0.4, 0.4], fontSize: 18 });

  const r = L.panel(s, { ...c, title: '检测器在线给出标志' }), bs = [0.95, 0.75, 1.15], g = (r.w - 2.85) / 2;
  [['检测器', C.light, C.ink], ['标志', C.light, C.ink], ['策略网络', C.orange, C.white]].forEach(([t, f, k], i) => { const bw = bs[i], X = r.x + bs.slice(0, i).reduce((m, v) => m + v + g, 0); L.rect(s, X, r.y + 0.06, bw, 0.46, { fill: f, line: i < 2 ? C.main : undefined, text: t, color: k, bold: i === 2, name: '流程' }); if (i) L.line(s, X - g + 0.02, r.y + 0.29, X - 0.02, r.y + 0.29, { color: C.dark, w: 2, head: true }); });
  L.text(s, '较对称网络的提升', r.x, r.y + 0.66, r.w, 0.3, { align: 'center' });
  L.pic(s, P.FIG7 + '/b_detector.png', r.x, r.y + 0.96, r.w, '检测器闭环下较对称网络的提升');
  L.text(s, [{ text: '检出率 > 99.9%', options: { breakLine: true } }, { text: '检出延迟中位数 ' + D.detector.delay_median_s[0] + ' s' }], r.x, r.y + r.h - 0.7, r.w, 0.72, { bold: true, color: C.dark, align: 'center' });
  L.conclude(s, ['更换失效组合、仿真器和标志来源后，共享网络仍比对称网络高 ', L.num('7–13'), ' 个百分点']);
};
