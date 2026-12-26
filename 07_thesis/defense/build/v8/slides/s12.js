// 第 12 页：4.5 鲁棒性与跨仿真器验证（论文 5.2 节表 5-2，5.6 节表 5-5、表 5-7）
module.exports = function (pres, L) {
  const { C, F, G, P } = L;
  const s = L.slide({ nav: 3, title: '4.5 鲁棒性与跨仿真器验证', claim: '更换评测集、仿真器与标志来源，共享网络行驶成功率仍比对称网络高 7–13 个百分点' });
  const w = 8.3, y0 = G.y0 + 0.02, h = L.pic(s, P.FIG8 + '/b_checks.png', G.x, y0, w, '三种条件下共享网络与对称网络的行驶成功率之差');
  const x = G.x + w + 0.5, W = G.x + G.w - x, vh = W * 612 / 1024, y = 2.9;
  L.video(s, 'mujoco', x, y, W, vh, { name: '视频MuJoCo', descr: 'MuJoCo 示例回合：共享网络，失效 3 个电机的行驶画面', dur: 11000 });
  L.text(s, '更换仿真器：MuJoCo', x, y - 0.46, W, 0.4, { fontSize: 20, bold: true, color: C.dark, align: 'center' });
  L.text(s, '示例回合：共享网络，失效 3 个电机', x, y + vh + 0.08, W, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
  L.text(s, '训练 1 万次迭代；独立训练次数：前两组两种网络各 4 次，标志来源一组各 2 次；后两组为开发集', G.x, 6.5, G.w, 0.3, { fontSize: F.small, color: C.sub, align: 'center' });
};
