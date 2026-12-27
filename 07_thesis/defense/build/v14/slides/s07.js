// 第 7 页：3.2 Go2-W 平台适配与失效建模（论文 3.1、3.2 节，式 3-1、3-2；4.6 节奖励函数，4.7 节移植说明）
module.exports = function (pres, L) {
  const { C, F, G, M } = L, v = M.v, m = M.t;
  const s = L.slide({ nav: 2, title: '3.2 Go2-W 平台适配与失效建模' });
  const hB = 1.5, hA = G.y1 - G.y0 - hB - G.vgap, wA = 7.3, xb = G.x + wA + G.gap;
  const mi = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), n = (t, o) => ({ text: t, options: { ...o } });

  // ── 平台适配 ──
  const p = L.panel(s, { x: G.x, y: G.y0, w: wA, h: hA, title: '平台适配：GRAM 框架移植到 Go2-W' }), left = (t) => ({ text: t, options: { align: 'left' } });
  // GRAM 原配置只填论文写明的内容，未写明的填"—"
  const two = (a, b) => ({ text: [{ text: a, options: { breakLine: true } }, { text: b, options: {} }] });
  L.table(s, [['项目', 'GRAM（Go2）', '本文（Go2-W）'], ...[['执行器', '12 个', '16 个（增加 4 个轮电机，速度控制）'], ['上下文向量', '26 维', '30 维（增加 4 个轮电机强度）'], ['观测', '—', '53 维，删去轮关节角，增加轮速度'], ['动作', '—', '12 个腿关节目标角，4 个轮目标转速'],
    ['奖励函数', two('目标高度 0.34 m，', '含足端腾空项'), two('目标高度 0.40 m，删去足端腾空项', '等四项调整，共 11 项')]].map(([a, b, c]) => [{ text: a, options: { bold: true } }, b, typeof c === 'string' ? left(c) : { ...c, options: { align: 'left' } }])],
    { x: p.x, y: p.y, w: p.w, colW: [1.2, 2.0, p.w - 3.2], rowH: [...Array(5).fill((p.h - 0.6) / 5), 0.6], fontSize: F.small });

  // ── 电机失效模型：输出力矩、被动阻力、符号说明、失效标志 ──
  const q = L.panel(s, { x: xb, y: G.y0, w: G.x + G.w - xb, h: hA, title: '电机失效模型' }), lx = q.x + 0.04, lw = 1.1, fx = lx + lw, fw = q.w - lw - 0.04, tj = (e) => M.ss('τ', 'j', m(e)), qd = M.sub(M.dot('q'), 'j'), sb = (t) => mi(t, { subscript: true });
  const lab = (t, y, h) => L.text(s, t, lx, y, lw, h, { bold: true, color: C.dark, wrap: false }), rule = (y) => L.rect(s, q.x, y, q.w, 0.012, { fill: C.rule, name: '分隔线' }), y1 = q.y + 0.84, y2 = y1 + 0.52, y3 = y2 + 0.42;
  lab('输出力矩', q.y, 0.46); L.formula(s, [M.sub('τ', 'j'), m(' = '), M.sub(m('clip'), m('DC')), m('('), M.sub('κ', 'j'), tj('PD'), m('; '), qd, m(')')], fx, q.y, fw, 0.46, { fontSize: 20, align: 'left' });
  L.text(s, [n('失效电机 '), mi('κ'), sb('j'), n(' = 0')], fx, q.y + 0.47, fw, 0.32, { bold: true, color: C.red });
  lab('被动阻力', y1, 0.5); L.formula(s, [tj('pas'), m(' ≈ −'), v('η'), qd, m(' − '), M.sub('τ', 'c'), m('\u2009sgn('), qd, m(')')], fx, y1, fw, 0.5, { fontSize: 20, align: 'left' });
  L.text(s, [mi('κ'), sb('j'), n('：强度系数；'), mi('η'), n('：黏性系数；'), mi('τ'), sb('c'), n('：摩擦力矩')], lx, y2, q.w - 0.04, 0.32, { fontSize: F.small, wrap: false });
  rule(y3); lab('失效标志', y3 + 0.06, q.y + q.h - y3 - 0.06);
  L.text(s, [n('失效时刻 '), mi('m'), sb('j'), n(' 由 0 变为 1，', { breakLine: true }), n('同步写入 '), mi('c\u0302'), n('，'), mi('m'), mi(' ∈ {0, 1}', { italic: false }), mi('16', { italic: false, superscript: true })], fx, y3 + 0.06, fw, q.y + q.h - y3 - 0.06, { fontSize: F.small, wrap: false });

  // ── 训练时的失效采样：横条宽度按概率分段 ──
  const k = L.panel(s, { x: G.x, y: G.y1 - hB, w: G.w, h: hB, title: '训练时的失效采样' }), P = [0.30, 0.25, 0.25, 0.10, 0.10], bx = k.x + 1.3, bw = 6.6, bh = 0.46, by = k.y + 0.06, fill = [C.rest, C.main3, C.main2, C.main, C.dark];
  if (Math.abs(P.reduce((a, b) => a + b) - 1) > 1e-9) throw new Error('失效采样概率之和不为 1');
  L.text(s, '失效电机数', k.x + 0.08, by, 1.2, bh, { fontSize: F.small, bold: true, color: C.dark, wrap: false }); L.text(s, '抽取概率', k.x + 0.08, by + bh + 0.04, 1.2, 0.34, { fontSize: F.small, bold: true, color: C.dark, wrap: false });
  let x = bx;
  P.forEach((q2, i) => { const w = bw * q2; L.rect(s, x, by, w, bh, { fill: fill[i], line: C.white, lw: 1.5, text: i ? i + ' 个' : '无失效', bold: true, color: i > 1 ? C.white : C.ink, wrap: false, name: '概率段' }); L.text(s, q2.toFixed(2), x, by + bh + 0.04, w, 0.34, { align: 'center' }); x += w; });
  L.text(s, [n('同一失效电机数内各组合等概率；', { breakLine: true }), n('另以 5% 概率改为整腿失效')], bx + bw + 0.3, k.y, k.x + k.w - bx - bw - 0.3, k.h, { wrap: false });
  L.conclude(s, '完成 16 电机平台适配，建立含被动阻力的零力矩失效模型');
};
