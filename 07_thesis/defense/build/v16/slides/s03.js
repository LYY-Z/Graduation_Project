// 第 3 页：1.2 研究现状与目标（论文 1.2 节，表 1-1）。每篇文献写明方法名、出处、研究内容和与本文的差别
module.exports = function (pres, L) {
  const { C, F, G } = L;
  const s = L.slide({ nav: 0, title: '1.2 研究现状与研究目标' });
  const hB = 0.72, p = L.panel(s, { x: G.x, y: G.y0, w: G.w, h: G.y1 - G.y0 - hB - G.vgap, title: '相关研究' }), le = (t) => ({ text: t, options: { align: 'left' } });
  const me = (a, b) => ({ text: [{ text: a, options: { bold: true, color: C.dark } }, { text: '（' + b + '）', options: {} }], options: { align: 'left' } });
  L.table(s, [['方法（出处）', '研究内容', '故障情形', '与本文的差别'],
    [me('FT-CPG', 'RA-L 2025'), le('学习中枢模式发生器，实现容错行走'), '单腿内至多 3 个关节', '故障限于单条腿'],
    [me('AcL', 'arXiv 2025'), le('用动作学习器实现四足容错运动控制'), '至多 4 个关节零力矩', '不含轮电机'],
    [me('关节健康感知 RL', 'arXiv 2026'), le('估计关节健康状态，应对执行器退化'), '至多 8 个关节退化', '不含轮电机'],
    [me('ReLimb', 'arXiv 2026'), le('恢复轮足机器人肢体损伤后的运动'), '肢体截断、零力矩', '按肢体划分故障'],
    [me('MASA', 'ICRA 2024'), le('利用对称性，各部件共用一套策略'), '无故障', '未考虑电机失效'],
    [{ text: '本文', options: { align: 'left' } }, le('四条腿共用网络，实现容错行驶'), '1–4 个电机突发失效', '—']],
  { x: p.x, y: p.y - 0.02, w: p.w, colW: [3.6, 4.0, 2.45, p.w - 10.05], rowH: Array(7).fill((p.h + 0.06) / 7), hlRow: [6], fontSize: F.small });
  const y = G.y1 - hB; L.tag(s, '尚待研究', G.x, y, 1.5, hB, { fill: C.dark, fontSize: 20 }); L.rect(s, G.x + 1.5, y, G.w - 1.5, hB, { fill: C.pale, name: '不足底' });
  L.text(s, '跨腿多电机突发失效的评测较少，且未见将腿间参数共享用于此类失效（已检索范围内）', G.x + 1.7, y, G.w - 1.8, hB, { wrap: false });
  L.conclude(s, '研究目标：1–4 个电机突然失效后，同一策略使机器人尽可能保持直立并继续行驶');
};
