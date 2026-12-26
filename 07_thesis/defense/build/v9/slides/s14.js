// 第 14 页（备用）：系统框图、视角重排表与公式（论文图 4-3、图 4-2(a)、式 3-1、3-2、4-3）
module.exports = function (pres, L) {
  const { C, F, M } = L, G = L.GB;
  const s = L.slide({ nav: null, title: '系统总体框图与视角重排变换' });
  const y0 = 1.55, yE = G.y1, a = { x: G.x, y: y0, w: 7.3, h: yE - y0 }, bx = a.x + a.w + 0.2, bw = G.x + G.w - bx, b = { x: bx, y: y0, w: bw, h: 3.3 }, c = { x: bx, y: y0 + 3.45, w: bw, h: yE - y0 - 3.45 };
  L.panel(s, { ...a, title: '系统框图' });
  const it = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), tx = (t, e, o) => ({ text: t, options: { breakLine: !!e, ...o } });
  const lab = (t, x, y, w, o = {}) => L.text(s, t, x, y, w, 0.3, { fontSize: F.small, align: 'center', ...o });
  const box = (t, x, y, w, h, o = {}) => { L.rect(s, x, y, w, h, { fill: C.white, line: C.dark, lw: 1.25, name: '框', ...o }); L.text(s, t, x, y, w, h, { fontSize: F.small, align: 'center' }); };
  const go = (p, o = {}) => p.slice(1).forEach((q, i) => L.line(s, p[i][0], p[i][1], q[0], q[1], { color: C.dark, w: 1.75, head: i === p.length - 2, ...o }));
  const D1 = { dash: true, color: C.sub }, RD = { color: C.red, w: 2 };
  const ly = y0 + 0.62; go([[3.55, ly], [3.95, ly]], { color: C.main2, w: 2.5 }); lab('评测', 4.01, ly - 0.15, 0.5, { align: 'left' }); go([[4.9, ly], [5.3, ly]]); lab('在线控制', 5.36, ly - 0.15, 0.95, { align: 'left' }); go([[6.4, ly], [6.8, ly]], D1); lab('仅训练', 6.86, ly - 0.15, 0.8, { align: 'left' });

  // 仿真
  const x1 = a.x + 0.15, w1 = 1.75, y1 = 2.42, h1 = 0.84, m1 = y1 + h1, xr = 2.75, wr = 2.2, xp = 5.95, wp = 1.62;
  box([tx('失效注入', 1, { bold: true, color: C.red }), tx('置零并加阻力')], x1, y1, w1, h1, { line: C.red, lw: 2 });
  box([tx('机器人与执行器', 1, { bold: true }), tx('腿 PD，轮速度控制')], xr, y1, wr, h1); box([tx('Isaac Lab', 1, { bold: true }), tx('200 Hz')], xp, y1, wp, h1);
  go([[x1 + w1, y1 + h1 / 2], [xr, y1 + h1 / 2]], RD);
  go([[xr + wr, y1 + 0.32], [xp, y1 + 0.32]]); lab('力矩', xr + wr, y1 + 0.01, xp - xr - wr); go([[xp, y1 + 0.54], [xr + wr, y1 + 0.54]]); lab('状态', xr + wr, y1 + 0.55, xp - xr - wr);
  // 策略
  const y2 = 3.84, h2 = 1.36, xe = 2.75, we = 0.96, xk = 4.6, wk = 2.5;
  box([tx('部署条件向量', 1, { bold: true }), it('c\u0302'), tx('，30 维', 1), tx('16 位失效标志')], x1, y2, w1, h2);
  L.rect(s, xk, y2, wk, h2, { fill: C.orangePale, line: C.orange, lw: 2.5, name: '策略网络' });
  L.text(s, [tx('策略网络（50 Hz）', 0, { bold: true })], xk, y2 + 0.03, wk, 0.34, { align: 'center' });
  const r1 = y2 + 0.42, rh = 0.38, r2 = y2 + 0.9;
  L.rect(s, xk + 0.1, r1, wk - 0.2, rh, { fill: C.orange, text: '共享网络（本文）', fontSize: F.small, bold: true, color: C.white }); L.rect(s, xk + 0.1, r2, wk - 0.2, rh, { fill: C.white, line: C.gray, text: '整机、对称网络', fontSize: F.small });
  const ye = r2 - 0.16, he = y2 + h2 - ye; box('编码器', xe, ye, we, he);
  go([[x1 + w1, r1 + rh / 2 - 0.06], [xk + 0.1, r1 + rh / 2 - 0.06]]); lab('直接读取', 2.9, r1 - 0.2, 1.2);
  go([[x1 + w1, r2 + rh / 2], [xe, r2 + rh / 2]]); go([[xe + we, r2 + rh / 2], [xk + 0.1, r2 + rh / 2]]); lab([it('z'), tx(' 8 维')], xe + we, r2 - 0.12, xk - xe - we);
  go([[x1 + 0.5, m1], [x1 + 0.5, y2]], RD); lab([tx('失效标志 '), it('m')], x1 + 0.57, m1 + 0.14, 1.3, { align: 'left', color: C.red });
  go([[4.8, y2], [4.8, m1]]); lab([tx('动作 '), it('a'), tx(' 16 维')], 3.1, m1 + 0.14, 1.62, { align: 'right' });
  go([[6.6, m1], [6.6, y2]]); lab([tx('观测 '), it('o'), tx(' 53 维')], 4.9, m1 + 0.14, 1.62, { align: 'right' });
  // 训练与评测
  const y3 = 5.98, h3 = 0.84, m3 = y3 + h3 / 2, xv = 2.75, wv = 1.3, xo = 4.62, wo = 1.3, xt = 6.4, wt = 1.27;
  box([tx('真实上下文 '), it('c'), tx('', 1), tx('30 维')], x1, y3, w1 - 0.1, h3, { line: C.sub, dash: true }); box([tx('价值网络', 1), tx('输入 '), it('o'), tx('、'), it('z')], xv, y3, wv, h3, { line: C.sub, dash: true });
  box([tx('PPO', 1, { bold: true }), tx('训练循环')], xo, y3, wo, h3, { line: C.sub, dash: true }); box([tx('评测', 1, { bold: true }), tx('行驶成功率')], xt, y3, wt, h3, { line: C.main2, lw: 2.5 });
  go([[x1 + 0.85, y3], [x1 + 0.85, 5.62], [xe + 0.25, 5.62], [xe + 0.25, ye + he]], D1);
  go([[xe + 0.7, y2 + h2], [xe + 0.7, y3]], D1); lab([it('z')], xe + 0.76, 5.44, 0.25);
  go([[xv + wv, m3], [xo, m3]], D1); lab('价值', xv + wv - 0.05, m3 - 0.31, xo - xv - wv + 0.1); go([[xo + 0.35, y3], [xo + 0.35, y2 + h2]], D1); lab('更新', xo - 0.28, 5.44, 0.58, { align: 'right' });
  go([[xo + wo, m3], [xt, m3]], { color: C.main2, w: 2.5 }); lab('模型', xo + wo - 0.05, m3 - 0.31, xt - xo - wo + 0.1);
  go([[7.35, m1], [7.35, 5.6], [xo + 1.0, 5.6], [xo + 1.0, y3]], D1); lab('观测、奖励', 6.15, 5.27, 1.15, { align: 'right' });

  // ── 视角重排表 ──
  const q = L.panel(s, { ...b, title: '四条腿的视角重排' }), LEG = ['左前', '右前', '左后', '右后'], red = (t) => ({ text: t, options: { color: C.white, bold: true, fill: { color: C.red } } });
  const ord = [[0, 1, 2, 3], [1, 0, 3, 2], [2, 3, 0, 1], [3, 2, 1, 0]], tr = [['恒等 ', 'I'], ['左右镜像 ', 'M'], ['前后换位 ', 'P'], ['复合 ', 'PM']];
  L.text(s, [{ text: '左前腿失效标志在各腿视角中的位置（', options: {} }, { text: '红色', options: { color: C.red, bold: true } }, { text: '）', options: {} }], q.x, q.y - 0.04, q.w, 0.32, { fontSize: F.small, align: 'center' });
  L.table(s, [['本腿', '变换', '1', '2', '3', '4', { text: [{ text: 'b', options: { italic: true } }] }], ...ord.map((o, i) => [{ text: LEG[i], options: { bold: true } }, { text: [{ text: tr[i][0], options: {} }, { text: tr[i][1], options: { italic: true, fontFace: 'Cambria Math' } }] }, ...o.map((g) => (g === 0 ? red(LEG[g]) : LEG[g])), i < 2 ? '0' : '1'])],
    { x: b.x + 0.08, y: q.y + 0.32, w: b.w - 0.16, colW: [0.62, 1.42, 0.62, 0.62, 0.62, 0.62, 0.3].map((v) => v * (b.w - 0.16) / 4.82), rowH: [0.4, 0.42, 0.42, 0.42, 0.42], fontSize: F.body });

  L.text(s, [{ text: 'b', options: { italic: true, fontFace: 'Cambria Math' } }, { text: '：前后腿标志位，前腿 0，后腿 1', options: {} }], q.x, q.y + 2.44, q.w, 0.28, { fontSize: F.small, align: 'center' });

  // ── 公式 ──
  const z = L.panel(s, { ...c, title: '公式' }), T = M.sub('T', 'i'), tj = M.sub('τ', 'j'), qd = M.sub(M.dot('q'), 'j'), fh = z.h / 3;
  const f = (i, t, p) => { L.text(s, t, z.x, z.y + i * fh, 1.1, fh, { bold: true, color: C.dark }); L.formula(s, p, z.x + 1.0, z.y + i * fh, z.w - 1.0, fh, { fontSize: 18 }); };
  f(0, '腿网络', [M.ss('μ', 't', [M.t('('), M.v('i'), M.t(')')]), M.t(' = '), M.ss('R', 'i', M.t('−1')), M.t(' '), M.sub('ℓ', 'θ'), M.t('('), T, M.sub('o', 't'), M.t(', '), T, M.hat('c'), M.t(', '), M.sub('b', 'i'), M.t(')')]);
  f(1, '失效力矩', [tj, M.t(' = '), M.sub(M.t('clip'), M.t('DC')), M.t('('), M.sub('κ', 'j'), M.t(' '), M.ss('τ', 'j', M.t('PD')), M.t('; '), qd, M.t('),  '), M.sub('κ', 'j'), M.t(' = 0')]);
  f(2, '被动阻力', [M.ss('τ', 'j', M.t('pas')), M.t(' ≈ −'), M.v('η'), M.t(' '), qd, M.t(' − '), M.sub('τ', 'c'), M.t('\u2009sgn('), qd, M.t(')')]);
};
