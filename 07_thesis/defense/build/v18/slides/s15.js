// 第 15 页：5.1 研究工作总结（论文 1.3、3、4、5 章；数量见 figs/defense_fig_data.json workload 与论文 5.1、5.5 节）
module.exports = function (pres, L) {
  const { C, F, G, D } = L, n = (t, o) => ({ text: t, options: { ...o } }), W = D.workload;
  if (W.episodes_total !== 2644800 || W.main_runs_valid + W.other_runs.A1 + W.other_runs.FIX !== 17) throw new Error('工作量数字不符');
  const s = L.slide({ nav: 4, title: '5.1 研究工作总结' }), gx = 0.3, gy = 0.2, w = (G.w - 2 * gx) / 3, h = (G.y1 - G.y0 - gy) / 2, th = 0.44;
  [['平台适配', '16', ' 个电机', ['将 GRAM 移植到轮足机器人 Go2-W', '调整观测、动作与奖励函数'], C.main],
    ['失效建模', '2516', ' 种失效组合', ['实现行驶中多电机失效的随机注入', '以失效标志告知策略失效位置'], C.main],
    ['策略网络', '3', ' 种策略网络', ['移植整机网络，实现对称网络', '设计参数共享与观测对齐的共享网络'], C.orange],
    ['评测方法', '817', ' 类评测组合', ['归并失效组合，划分评测集', '以存活率和行驶成功率分层评价'], C.main],
    ['对比与消融实验', '264', ' 万个评测回合', ['完成 17 次有效训练', '分析成功率、效率与设计作用'], C.main],
    ['鲁棒性验证', '2', ' 个仿真器', ['将策略部署到 MuJoCo 仿真器', '实现失效检测器，在线给出失效标志'], C.main]].forEach(([t, k, u, d, c], i) => {
    const x = G.x + (i % 3) * (w + gx), y = G.y0 + Math.floor(i / 3) * (h + gy);
    L.rect(s, x, y, w, h, { fill: c === C.orange ? C.orangePale : C.pale, line: c, lw: c === C.orange ? 2.25 : 1.25, name: '工作框' }); L.tag(s, (i + 1) + '  ' + t, x, y, w, th, { fill: c, fontSize: 20 });
    L.text(s, [n(k, { bold: true, fontSize: 36, color: c }), n(u, { bold: true, fontSize: 20, color: c })], x, y + th + 0.1, w, 0.7, { align: 'center', wrap: false });
    L.text(s, [n(d[0], { breakLine: true }), n(d[1])], x + 0.05, y + th + 0.84, w - 0.1, h - th - 0.96, { fontSize: F.small, align: 'center', wrap: false, lineSpacingMultiple: 1.3 });
  });
  L.conclude(s, '完成从平台适配、失效建模、网络设计到实验验证的完整研究工作');
};
