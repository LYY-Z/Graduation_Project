// 第 3 页：1.2 研究现状与研究目标（论文 1.2 节）。按三个研究方向归纳，各指出一处不足，合起来引出本文；GRAM 在此先出现
module.exports = function (pres, L) {
  const { C, F, G } = L, n = (t, o) => ({ text: t, options: { ...o } });
  const s = L.slide({ nav: 0, title: '1.2 研究现状与研究目标' });
  const hB = 0.72, p = L.panel(s, { x: G.x, y: G.y0, w: G.w, h: G.y1 - G.y0 - hB - G.vgap, title: '国内外相关研究' });
  const two = (a, b, o) => ({ text: [n(a, { breakLine: true, ...o }), n(b, o)], options: { align: 'left' } }), dir = (t) => n(t, { bold: true, color: C.dark, fontSize: 20 }), lack = (a, b) => ({ text: b ? [n(a, { bold: true, color: C.red, breakLine: true }), n(b, { bold: true, color: C.red })] : [n(a, { bold: true, color: C.red })] });
  const hh = 0.46, rh = (p.h + 0.04 - hh) / 3;
  L.table(s, [['研究方向', '代表性工作', '研究内容', '不足'],
    [dir('自适应控制'), two('快速电机适应（RMA，RSS 2021）', '鲁棒自适应模块（GRAM，RA-L 2026）'), two('根据环境信息调整动作，', '适应负载、摩擦等环境变化'), lack('较少考虑', '多电机突然失效')],
    [dir('容错控制'), two('多关节故障容错步态（FT-CPG，RA-L 2025）', '肢体损伤后的运动恢复（ReLimb，arXiv 2026）'), two('在关节故障或肢体损伤后，', '使机器人保持运动能力'), lack('多限于单条腿', '或特定故障组合')],
    [dir('参数共享'), two('对称部件共用策略（MASA，ICRA 2024）', '四腿共用策略（MASQ，arXiv 2024）'), two('结构相同的部件共用一套策略，', '提高学习效率'), lack('较少用于', '多电机突然失效')]],
  { x: p.x, y: p.y - 0.02, w: p.w, colW: [1.75, 4.95, 3.35, p.w - 10.05], rowH: [hh, rh, rh, rh], fontSize: F.small });
  const y = G.y1 - hB; L.tag(s, '本文思路', G.x, y, 1.5, hB, { fill: C.orange, fontSize: 20 }); L.rect(s, G.x + 1.5, y, G.w - 1.5, hB, { fill: C.orangePale, name: '思路底' });
  L.text(s, [n('以自适应控制为基础，引入腿间参数共享，解决多电机突然失效下的容错行驶问题', { bold: true, color: C.dark })], G.x + 1.7, y, G.w - 1.8, hB, { wrap: false });
  L.conclude(s, ['研究目标：', L.num('1–4 个电机'), '突然失效后，同一策略使机器人', L.num('保持直立并继续行驶')]);
};
