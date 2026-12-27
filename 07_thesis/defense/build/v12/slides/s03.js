// 第 3 页：1.2 研究现状与研究目标（论文 1.2 节"故障容错运动控制""对称性与参数共享""现有工作的不足"，表 1-1）
module.exports = function (pres, L) {
  const { C, F, G } = L;
  const s = L.slide({ nav: 0, title: '1.2 研究现状与研究目标', purpose: '对比已有容错控制与参数共享研究，指出不足，确定本文的研究目标' });
  const hB = 1.18, a = { x: G.x, y: G.y0, w: G.w, h: G.y1 - G.y0 - hB - 0.14 }, b = { x: G.x, y: G.y1 - hB, w: G.w, h: hB };
  const p = L.panel(s, { ...a, title: '研究现状' }), cw = [3.3, 1.95, 2.85, 2.1, 1.933];
  L.table(s, [['文献', '机器人', '故障形式', '最多同时故障数', '腿间参数共享'],
    ['Zhang 等，2025', '四足', '零力矩/锁死', '3（单腿内）', '未见'],
    ['Xu 等，2025', '四足', '零力矩', '4', '未见'],
    ['Zhang 等，2026', '四足（Go2）', '出力退化（含完全失效）', '8', '未见'],
    ['ReLimb（Chen 等，2026）', '轮足', '肢体截断/零力矩', '4 条腿（按肢体）', '左右镜像平均'],
    ['MASA（Yan 等，2024）', '对称机器人', '无故障', '—', '按部件共享'],
    ['本文', '轮足（Go2-W）', '零力矩', '4（跨腿、突发）', '四条腿共享']],
  { x: p.x, y: p.y - 0.04, w: p.w, colW: cw, rowH: Array(7).fill((p.h + 0.08) / 7), hlRow: [6], fontSize: F.body });
  const q = L.panel(s, { ...b, title: '现有研究的不足（在已检索的文献范围内）' }), B = (t) => ({ text: t, options: { bold: true, color: C.dark } });
  L.text(s, [B('不足一：'), { text: '行驶中跨腿多电机突发失效的评测较少', options: { breakLine: true } }, B('不足二：'), { text: '腿间参数共享未见用于行驶中多电机突发失效', options: {} }], q.x + 0.1, q.y - 0.05, q.w - 0.2, q.h + 0.12, { lineSpacingMultiple: 1.05 });
  L.conclude(s, '研究目标：电机突然失效后，由同一控制策略使机器人尽可能保持直立并继续行驶');
};
