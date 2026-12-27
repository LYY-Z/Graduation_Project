// 第 15 页：5.1 研究工作总结。上：总体规模；下：六项工作（论文 1.3、3–5 章）
// 规模核算（17 次有效训练：共享 4、对称 4、整机 3、统一输入 3、无前后换位 3；读点见 readout_2026-12-23d/T00_manifest.csv）：
//   迭代合计 286992 次 × 4096 环境 × 24 步 = 282 亿步；每步 0.02 s，合 17.9 年。
//   评测回合：Isaac Lab 主比较 2644800 + MuJoCo 581350 = 3226150（不含变体与鲁棒性评测）。
//   变化条件 11 种：标志延迟 3、误报 1、检测器 1（论文 5.6.1）；失效时刻 2、力矩 2、被动阻力 2（论文 5.6.2）。
module.exports = function (pres, L) {
  const { C, F, G, P, D } = L, n = (t, o) => ({ text: t, options: { ...o } }), W = D.workload, B = (t) => n(t, { bold: true, color: C.dark });
  const steps = 286992 * 4096 * 24, years = steps * 0.02 / 86400 / 365;
  if (W.episodes_total + 581350 !== 3226150 || W.main_runs_valid + W.other_runs.A1 + W.other_runs.FIX !== 17 || Math.floor(steps / 1e9) !== 28 || !(years > 17.5 && years < 18)) throw new Error('工作量数字不符');
  const s = L.slide({ nav: 4, title: '5.1 研究工作总结' }), hh = 1.72, iw = hh * 893 / 460, g = 0.16;
  L.rect(s, G.x, G.y0, G.w, hh, { fill: C.dark, name: '规模底' });
  L.pic(s, P.DIR + '/figs/v19/parallel.jpg', G.x, G.y0, iw, '多台机器人并行仿真，红色为电机失效的机器人');
  const x0 = G.x + iw + 0.1, u = (G.x + G.w - x0 - 0.05) / 4;
  [['2516', '种', '失效组合', '全部纳入训练'], ['17', '次', '有效训练', '5 种网络配置'], ['280', '亿步', '仿真交互', '约合单机运行 18 年'], ['320', '万回合', '仿真评测', '覆盖两个仿真器']].forEach(([k, e, t, d], i) => {
    const x = x0 + i * u;
    L.text(s, [n(k, { bold: true, fontSize: 40, color: C.white }), n(' ' + e, { bold: true, fontSize: 18, color: C.white })], x, G.y0 + 0.12, u, 0.72, { align: 'center', wrap: false });
    L.text(s, t, x, G.y0 + 0.84, u, 0.36, { align: 'center', bold: true, fontSize: 20, color: C.numOnBand, wrap: false });
    L.text(s, d, x, G.y0 + 1.22, u, 0.34, { align: 'center', fontSize: F.small, color: C.white, wrap: false });
    if (i) L.line(s, x, G.y0 + 0.3, x, G.y0 + hh - 0.3, { color: C.gray, w: 1 });
  });
  const y0 = G.y0 + hh + g, w = (G.w - 2 * g) / 3, h = (G.y1 - y0 - g) / 2, th = 0.4;
  [['平台适配', [n('将 GRAM 由 '), B('12'), n(' 个电机扩展到 '), B('16'), n(' 个')], [n('调整观测、动作与 '), B('4'), n(' 项奖励')], C.main],
    ['失效建模', [n('实现 '), B('1–4'), n(' 个电机随机时刻失效')], [n('建立失效标志与被动阻力模型')], C.main],
    ['策略网络', [n('移植整机网络，实现对称网络')], [n('设计共享网络', { bold: true, color: C.orange }), n('与'), n('观测对齐方法', { bold: true, color: C.orange })], C.orange],
    ['评测体系', [n('组合归并为 '), B('1276'), n(' 类，抽取 '), B('817'), n(' 类')], [n('建立存活率与行驶成功率指标')], C.main],
    ['对比与消融实验', [B('3'), n(' 种网络对比，'), B('2'), n(' 组消融实验')], [n('分析成功率、效率与提升来源')], C.main],
    ['检测与鲁棒性验证', [n('实现在线检测器，检出率 '), B('>99.9%')], [B('11'), n(' 种变化条件，并部署到 MuJoCo')], C.main]].forEach(([t, a, b, c], i) => {
    const x = G.x + (i % 3) * (w + g), y = y0 + Math.floor(i / 3) * (h + g), me = c === C.orange;
    L.rect(s, x, y, w, h, { fill: me ? C.orangePale : C.pale, line: c, lw: me ? 2.25 : 1.25, name: '工作框' }); L.tag(s, (i + 1) + '  ' + t, x, y, w, th, { fill: c, fontSize: 20 });
    const q = a.slice(); q[q.length - 1] = n(q[q.length - 1].text, { ...q[q.length - 1].options, breakLine: true });
    L.text(s, [...q, ...b], x + 0.05, y + th, w - 0.1, h - th, { fontSize: 17, align: 'center', wrap: false, lineSpacingMultiple: 1.25 });
  });
  L.conclude(s, '完成从平台适配、失效建模、网络设计到实验验证的完整研究工作');
};
