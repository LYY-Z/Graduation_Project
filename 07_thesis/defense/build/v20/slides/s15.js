// 第 15 页：5.1 研究工作总结。六项工作，每项一个代表数字（论文 1.3、3–5 章）。排版沿用第 18 版，数字取自第 19 版。
// 核算（17 次有效训练：共享 4、对称 4、整机 3、统一输入 3、无前后换位 3；读点见 readout_2026-12-23d/T00_manifest.csv）：
//   迭代合计 286992 次 × 4096 环境 × 24 步 = 282 亿步；每步 0.02 s，合 17.9 年。
//   评测回合：Isaac Lab 主比较 2644800 + MuJoCo 581350 = 3226150（不含消融与其余鲁棒性评测）。
module.exports = function (pres, L) {
  const { C, F, G, D } = L, n = (t, o) => ({ text: t, options: { ...o } }), W = D.workload, steps = 286992 * 4096 * 24, years = steps * 0.02 / 86400 / 365;
  if (W.episodes_total + 581350 !== 3226150 || W.main_runs_valid + W.other_runs.A1 + W.other_runs.FIX !== 17 || Math.floor(steps / 1e9) !== 28 || !(years > 17.5 && years < 18)) throw new Error('工作量数字不符');
  const s = L.slide({ nav: 4, title: '5.1 研究工作总结' }), gx = 0.3, gy = 0.2, w = (G.w - 2 * gx) / 3, h = (G.y1 - G.y0 - gy) / 2, th = 0.44;
  [['平台适配', '12→16', ' 个电机', ['将 GRAM 移植到 Go2-W 平台', '调整观测、动作与奖励函数'], C.main],
    ['失效建模', '2516', ' 种失效组合', ['实现行驶中 1–4 个电机随机失效', '以失效标志告知策略失效位置'], C.main],
    ['策略网络', '3', ' 种策略网络', ['移植整机网络，实现对称网络', '设计共享网络与观测对齐方法'], C.orange],
    ['模型训练', '280', ' 亿步仿真交互', ['完成 17 次有效训练', '约合单台机器人连续运行 18 年'], C.main],
    ['实验评测', '320', ' 万个评测回合', ['建立 817 类失效组合的评测集', '完成网络对比与消融实验'], C.main],
    ['鲁棒性验证', '>99.9%', ' 失效检出率', ['实现在线失效检测器', '将策略部署到 MuJoCo 仿真器'], C.main]].forEach(([t, k, u, d, c], i) => {
    const x = G.x + (i % 3) * (w + gx), y = G.y0 + Math.floor(i / 3) * (h + gy), me = c === C.orange;
    L.rect(s, x, y, w, h, { fill: me ? C.orangePale : C.pale, line: c, lw: me ? 2.25 : 1.25, name: '工作框' }); L.tag(s, (i + 1) + '  ' + t, x, y, w, th, { fill: c, fontSize: 20 });
    L.text(s, [n(k, { bold: true, fontSize: 44, color: c }), n(u, { bold: true, fontSize: 20, color: c })], x, y + th + 0.08, w, 0.82, { align: 'center', wrap: false });
    L.text(s, [n(d[0], { breakLine: true }), n(d[1])], x + 0.05, y + th + 0.94, w - 0.1, h - th - 1.04, { fontSize: F.body, align: 'center', wrap: false, lineSpacingMultiple: 1.2 });
  });
  L.conclude(s, ['完成从平台适配、方法设计到训练评测与跨仿真器验证的', L.num('全过程研究')]);
};
