// 第 3 页：1 研究背景与意义
module.exports = function (pres, L) {
  const { C, F, G, D } = L;
  const s = L.slide({ nav: 0, title: '1 研究背景与意义' });
  const [a, b, c] = L.cols([3.193, 4.4, 4.12], undefined, 0.36);

  // ── 应用背景 ──（论文 1.1.1 节）
  const p = L.panel(s, { ...a, title: '应用背景' });
  const ih = L.pic(s, 'a_stand.jpg', p.x, p.y, p.w, 'Go2-W 轮足机器人'), X = (u) => p.x + u / 1000 * p.w, Y = (v) => p.y + v / 1000 * p.w;
  const mark = (t, tx, ty, w, x1, y1, x2, y2) => { L.line(s, X(x1), Y(y1), X(x2), Y(y2), { color: C.main, w: 1.5 }); L.oval(s, X(x2) - 0.04, Y(y2) - 0.04, 0.08, 0.08, { fill: C.main }); L.text(s, t, X(tx), Y(ty) - 0.14, w, 0.28, { fontSize: F.small, bold: true, color: C.dark }); };
  mark('髋', 395, 55, 0.3, 425, 95, 435, 215);
  mark('大腿', 600, 385, 0.45, 590, 385, 520, 345);
  mark('小腿', 600, 490, 0.45, 590, 490, 460, 485);
  mark('轮', 600, 600, 0.3, 590, 600, 430, 600);
  L.text(s, 'Go2-W', p.x + p.w - 1.25, p.y + 0.05, 1.17, 0.28, { fontSize: F.small, bold: true, color: C.dark, align: 'right' });
  const by = p.y + ih + 0.14, bs = [0.5, 0.5, p.y + p.h - by - 1.2];
  [['应用', '巡检、物流、应急救援'], ['电机', '16 个，每条腿 4 个'], ['风险', '磨损、过热可能使电机突然失去输出力矩']].forEach(([k, t], i) => {
    const y = by + i * 0.6, bh = bs[i];
    L.rect(s, p.x, y, p.w, bh, { fill: C.pale, name: '标注底' });
    L.rect(s, p.x, y, 0.56, bh, { fill: C.light, text: k, bold: true, color: C.dark, name: '标注名' });
    L.text(s, t, p.x + 0.63, y, p.w - 0.62, bh);
  });

  // ── 研究问题 ──（论文图 3-1、表 3-2）
  const q = L.panel(s, { ...b, title: '研究问题' }), cx = b.x + b.w / 2, cy = q.y + 1.34, d = 0.36, BAD = D.fault_example.motors;
  L.text(s, [{ text: '任意 1–4 个电机突然失效', options: { bold: true, color: C.red } }, { text: '：输出力矩为零' }], q.x, q.y - 0.03, q.w, 0.32, { align: 'center' });
  const node = (g, t) => [cx + (g % 2 ? 1 : -1) * (0.72 + 0.38 * t), cy + (g > 1 ? 1 : -1) * (0.34 + 0.175 * t)];
  for (let g = 0; g < 4; g++) {
    const h = node(g, 0), e = node(g, 3); L.line(s, cx + (g % 2 ? 0.4 : -0.4), h[1] + (g > 1 ? -0.14 : 0.14), e[0], e[1], { color: C.gray, w: 4, name: '腿' });
    for (let t = 0; t < 4; t++) { const [x, y] = node(g, t), n = t * 4 + g, f = BAD.includes(n); L.oval(s, x - d / 2, y - d / 2, d, d, { fill: f ? C.red : t === 3 ? C.dark : C.white, line: f ? C.red : C.dark, lw: 1.5, text: String(n), fontSize: F.small, bold: true, color: f || t === 3 ? C.white : C.dark, name: '电机' + n }); }
    L.text(s, ['左前腿', '右前腿', '左后腿', '右后腿'][g], cx + (g % 2 ? 1 : -1) * 1.72 - 0.35, cy + (g > 1 ? 1 : -1) * 0.3 - 0.14, 0.7, 0.28, { fontSize: F.small, bold: true, color: C.main, align: 'center' });
  }
  L.rect(s, cx - 0.42, cy - 0.5, 0.84, 1.0, { fill: C.light, line: C.dark, lw: 1.5, text: '机身', name: '机身' });
  L.line(s, cx, cy - 0.56, cx, cy - 0.86, { color: C.main, w: 2.25, head: true }); L.text(s, '前进', cx + 0.08, cy - 0.86, 0.45, 0.28, { fontSize: F.small, color: C.main });
  const ly = cy + 1.09, lg = (x, f, l, t, w) => { L.oval(s, x, ly + 0.05, 0.2, 0.2, { fill: f, line: l, lw: 1.25 }); L.text(s, t, x + 0.27, ly, w, 0.3, { fontSize: F.small }); };
  lg(q.x + 0.08, C.white, C.dark, '关节电机', 0.8); lg(q.x + 1.36, C.dark, C.dark, '轮电机', 0.62); lg(q.x + 2.45, C.red, C.red, '失效 {' + BAD.join(', ') + '}', 1.35);
  const T = D.combos, ty = ly + 0.4;
  L.table(s, [['失效电机数', '1', '2', '3', '4', '合计'], ['组合数', ...T.per_k.map(String), { text: String(T.total), options: { bold: true, color: C.dark, fill: { color: C.pale } } }]],
    { x: q.x, y: ty, w: q.w, colW: [1.2, 0.5, 0.55, 0.55, 0.62, 0.68].map((v) => v * q.w / 4.1), rowH: [0.4, 0.44], fontSize: 16 });
  const my = ty + 0.98;
  L.rect(s, q.x, my, q.w, q.y + q.h - my, { fill: C.pale, text: '本文用单一策略覆盖全部组合', bold: true, color: C.dark, name: '要点' });

  // ── 研究现状 ──（论文表 1-1；年份见 refs.md）
  const r = L.panel(s, { ...c, title: '研究现状' });
  const rowsT = [['文献', '机器人', '最多同时故障数'], ['Kim 等，2024', '四足', '1'], ['Zhang 等，2025', '四足', '3（单腿内）'], ['Xu 等，2025', '四足', '4'], ['Zhang 等，2026', 'Go2', '8（出力退化）'], ['Chen 等，2026', '轮足', '4 条腿（按肢体）'], ['本文', 'Go2-W', '4（跨腿、突发）']];
  L.table(s, rowsT, { x: r.x, y: r.y, w: r.w, colW: [1.47, 0.68, 1.67].map((v) => v * r.w / 3.82), rowH: [0.42, 0.42, 0.42, 0.42, 0.42, 0.42, 0.44], hlRow: [6] });
  const ny = r.y + 3.1;
  L.rect(s, r.x, ny, r.w, r.y + r.h - ny, { fill: C.pale, name: '小结底' });
  L.text(s, [{ text: '现有不足', options: { bold: true, color: C.dark, breakLine: true } }, { text: '多条腿上多个电机同时失去', options: { breakLine: true } }, { text: '力矩的评测工作较少' }], r.x + 0.14, ny, r.w - 0.2, r.y + r.h - ny, { lineSpacingMultiple: 1.1 });

  L.arrow(s, a, b); L.arrow(s, b, c);
  L.conclude(s, ['研究目标：同一个控制策略，使机器人在任意 ', L.num('1–4'), ' 个电机突然失效后仍保持直立并按指令行驶']);
};
