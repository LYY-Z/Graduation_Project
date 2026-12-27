// 第 7 页：3.2 多电机失效建模（论文 3.1、3.2 节，式 3-1、3-2）。失效怎么表示 → 策略怎么得知 → 训练中怎么出现
module.exports = function (pres, L) {
  const { C, F, G, M } = L, v = M.v, m = M.t;
  const s = L.slide({ nav: 2, title: '3.2 多电机失效建模', tag: '工作 2' });
  const mi = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), n = (t, o) => ({ text: t, options: { ...o } }), B = (t, o) => n(t, { bold: true, color: C.dark, ...o });
  const hB = 1.2, h = G.y1 - G.y0 - hB - G.vgap, [a, b] = L.cols([7, 5], { x: G.x, y: G.y0, w: G.w, h });

  // ── 失效模型：力矩时间曲线 + 公式 ──
  const p = L.panel(s, { ...a, title: '失效模型：力矩突变为零' }), gx = p.x + 0.1, gw = 2.75, tf = gx + 1.35, yT = p.y + 0.42, y0 = p.y + p.h - 0.55, sub = (t) => mi(t, { subscript: true });
  L.line(s, gx, y0, gx + gw, y0, { color: C.ink, w: 1.5, head: true }); L.line(s, gx, y0, gx, p.y + 0.12, { color: C.ink, w: 1.5, head: true });
  L.text(s, '力矩', gx + 0.1, p.y - 0.02, 0.8, 0.3, { fontSize: F.small }); L.text(s, '时间', gx + gw - 0.5, y0 + 0.06, 0.6, 0.3, { fontSize: F.small, wrap: false });
  const pts = [0.2, -0.1, 0.25, -0.05, 0.18, 0.02, 0.2]; const px = (i) => gx + (tf - gx) * i / 6, py = (i) => yT + 0.55 - pts[i] * 1.6;
  for (let i = 0; i < 6; i++) L.line(s, px(i), py(i), px(i + 1), py(i + 1), { color: C.main, w: 3, name: '正常力矩' });
  L.line(s, tf, py(6), tf, y0, { color: C.red, w: 3, name: '突变' }); L.line(s, tf, y0, gx + gw - 0.25, y0, { color: C.red, w: 5, name: '零力矩' });
  L.text(s, '失效时刻', tf - 0.5, y0 + 0.06, 1, 0.3, { fontSize: F.small, bold: true, color: C.red, align: 'center', wrap: false }); L.text(s, '力矩为零', tf + 0.1, y0 - 0.42, 1.1, 0.3, { fontSize: F.small, bold: true, color: C.red, wrap: false });
  const fx = p.x + 3.15, fw = p.x + p.w - fx, qd = M.sub(M.dot('q'), 'j'), tj = (e) => M.ss('τ', 'j', m(e)), u = p.h / 2 - 0.05;
  L.rect(s, fx, p.y, fw, u, { fill: C.pale, name: '公式底' }); L.rect(s, fx, p.y + u + 0.1, fw, u, { fill: C.pale, name: '公式底' });
  L.text(s, [B('输出力矩')], fx + 0.14, p.y + 0.06, 2, 0.32); L.formula(s, [M.sub('τ', 'j'), m(' = '), M.sub(m('clip'), m('DC')), m('('), M.sub('κ', 'j'), tj('PD'), m('; '), qd, m(')')], fx + 0.1, p.y + 0.38, fw - 0.2, 0.44, { fontSize: 20 });
  L.text(s, [n('强度系数 '), mi('κ'), sub('j'), n('：失效时取 0', { bold: true, color: C.red })], fx + 0.14, p.y + 0.86, fw - 0.2, u - 0.9, { fontSize: F.small, wrap: false, align: 'center' });
  const y2 = p.y + u + 0.1; L.text(s, [B('被动阻力（失效后施加）')], fx + 0.14, y2 + 0.06, fw - 0.2, 0.32, { wrap: false }); L.formula(s, [tj('pas'), m(' ≈ −'), v('η'), qd, m(' − '), M.sub('τ', 'c'), m('\u2009sgn('), qd, m(')')], fx + 0.1, y2 + 0.38, fw - 0.2, 0.44, { fontSize: 20 });
  L.text(s, [mi('η'), n('：黏性系数；'), mi('τ'), sub('c'), n('：摩擦力矩')], fx + 0.14, y2 + 0.86, fw - 0.2, u - 0.9, { fontSize: F.small, wrap: false, align: 'center' });

  // ── 训练中随机注入 ──
  const q = L.panel(s, { ...b, title: '训练中随机注入失效' }), P = [0.30, 0.25, 0.25, 0.10, 0.10], base = q.y + q.h - 0.92, cu = q.w / 5, H = base - q.y - 0.62;
  if (Math.abs(P.reduce((x, y) => x + y) - 1) > 1e-9) throw new Error('概率之和不为 1');
  L.text(s, '每回合失效电机数的抽取概率', q.x, q.y - 0.04, q.w, 0.3, { fontSize: F.small, align: 'center' });
  P.forEach((k, i) => { const bh = H * k / 0.3, x = q.x + i * cu; L.rect(s, x + 0.17, base - bh, cu - 0.34, bh, { fill: i ? C.main : C.gray, name: '概率柱' }); L.text(s, k.toFixed(2), x, base - bh - 0.3, cu, 0.28, { fontSize: F.small, bold: true, color: C.dark, align: 'center' }); L.text(s, i ? i + ' 个' : '无失效', x, base + 0.04, cu, 0.3, { fontSize: F.small, align: 'center', wrap: false }); });
  L.line(s, q.x, base, q.x + q.w, base, { color: C.dark, w: 1.5 });
  L.text(s, '失效组合与失效时刻随机抽取', q.x, q.y + q.h - 0.46, q.w, 0.42, { bold: true, color: C.main, align: 'center', wrap: false });

  // ── 策略如何得知失效 ──
  const y = G.y1 - hB, r = L.panel(s, { x: G.x, y, w: G.w, h: hB, title: '失效信息的输入方式' }), bh = 0.54, by = r.y + (r.h - bh) / 2 + 0.02, g = 0.62, w = [2.55, 4.55, 0]; w[2] = r.w - w[0] - w[1] - 2 * g; let x = r.x;
  [[[n('失效标志 '), mi('m'), sub('j'), n('：0 → 1')], C.red, C.white, C.red], [[n('GRAM 环境参数中对应电机的强度置零')], C.main, C.light, C.dark], [[n('策略据此调整其余电机的动作')], C.main, C.main, C.white]].forEach(([t, c, f, tc], i) => { L.rect(s, x, by, w[i], bh, { fill: f, line: c, lw: 1.5, wrap: false, name: '步骤', bold: true, color: tc, text: t }); x += w[i]; if (i < 2) L.block(s, x + g / 2, by + bh / 2, { len: 0.36, th: 0.34 }); x += g; });
  L.conclude(s, '利用 GRAM 的电机强度输入表示失效，使策略能在失效条件下训练');
};
