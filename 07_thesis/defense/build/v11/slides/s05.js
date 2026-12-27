// 第 5 页：3.2 系统总体框架（论文图 4-3、表 3-1、3.2 节"观测、动作与部署条件向量"）
module.exports = function (pres, L) {
  const { C, F, G } = L;
  const s = L.slide({ nav: 2, title: '3.2 系统总体框架', tag: '创新点 3', purpose: '给出失效注入、策略网络与训练评测之间的数据流' });
  const h = G.y1 - G.y0, a = { x: G.x, y: G.y0, w: 7.75, h }, b = { x: G.x + 7.75 + G.gap, y: G.y0, w: G.w - 7.75 - G.gap, h };
  L.panel(s, { ...a, title: '系统框图' });
  const it = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), tx = (t, e, o) => ({ text: t, options: { breakLine: !!e, ...o } });
  const lab = (t, x, y, w, o = {}) => L.text(s, t, x, y, w, 0.28, { fontSize: F.small, align: 'center', ...o });
  const box = (t, x, y, w, h, o = {}) => { L.rect(s, x, y, w, h, { fill: C.white, line: C.dark, lw: 1.25, name: '框', ...o }); L.text(s, t, x, y, w, h, { fontSize: F.small, align: 'center' }); };
  const go = (p, o = {}) => p.slice(1).forEach((q, i) => L.line(s, p[i][0], p[i][1], q[0], q[1], { color: C.dark, w: 1.75, head: i === p.length - 2, ...o }));
  const D1 = { dash: true, color: C.sub }, RD = { color: C.red, w: 2.25 };

  // 仿真
  const x1 = a.x + 0.15, w1 = 1.85, y1 = G.y0 + 0.46, h1 = 0.7, m1 = y1 + h1, xr = 3.0, wr = 2.3, xp = 6.3, wp = 1.75;
  box([tx('失效注入', 1, { bold: true, color: C.red }), tx('置零并加阻力')], x1, y1, w1, h1, { line: C.red, lw: 2.25 });
  box([tx('机器人与执行器', 1, { bold: true }), tx('腿 PD，轮速度控制')], xr, y1, wr, h1); box([tx('Isaac Lab', 1, { bold: true }), tx('200 Hz')], xp, y1, wp, h1);
  go([[x1 + w1, y1 + h1 / 2], [xr, y1 + h1 / 2]], RD);
  go([[xr + wr, y1 + 0.28], [xp, y1 + 0.28]]); lab('力矩', xr + wr, y1 - 0.02, xp - xr - wr); go([[xp, y1 + 0.42], [xr + wr, y1 + 0.42]]); lab('状态', xr + wr, y1 + 0.43, xp - xr - wr);
  // 策略
  const y2 = m1 + 0.5, h2 = 1.2, xe = 3.0, we = 1.0, xk = 4.8, wk = 2.65;
  box([tx('部署条件向量', 1, { bold: true }), it('c\u0302'), tx('，30 维', 1), tx('含 16 位失效标志', 0, { color: C.red })], x1, y2, w1, h2);
  L.rect(s, xk, y2, wk, h2, { fill: C.orangePale, line: C.orange, lw: 2.5, name: '策略网络' });
  L.text(s, '策略网络（50 Hz）', xk, y2 + 0.02, wk, 0.32, { align: 'center', bold: true });
  const r1 = y2 + 0.36, rh = 0.36, r2 = y2 + 0.77;
  L.rect(s, xk + 0.1, r1, wk - 0.2, rh, { fill: C.orange, text: '共享网络（本文）', fontSize: F.small, bold: true, color: C.white }); L.rect(s, xk + 0.1, r2, wk - 0.2, rh, { fill: C.white, line: C.gray, text: '整机网络、对称网络', fontSize: F.small });
  const ye = r2 - 0.08, he = y2 + h2 - ye; box('编码器', xe, ye, we, he);
  go([[x1 + w1, r1 + rh / 2], [xk + 0.1, r1 + rh / 2]]); lab('直接读取', 3.2, r1 - 0.12, 1.2);
  go([[x1 + w1, r2 + rh / 2], [xe, r2 + rh / 2]]); go([[xe + we, r2 + rh / 2], [xk + 0.1, r2 + rh / 2]]); lab([it('z'), tx(' 8 维')], xe + we, r2 - 0.12, xk - xe - we);
  go([[x1 + 0.45, m1], [x1 + 0.45, y2]], RD); lab([tx('失效标志 '), it('m')], x1 + 0.53, m1 + 0.09, 1.3, { align: 'left', color: C.red });
  go([[5.05, y2], [5.05, m1]]); lab([tx('动作 '), it('a'), tx(' 16 维')], 3.3, m1 + 0.09, 1.68, { align: 'right' });
  go([[6.9, m1], [6.9, y2]]); lab([tx('观测 '), it('o'), tx(' 53 维')], 5.15, m1 + 0.09, 1.68, { align: 'right' });
  // 训练与评测
  const y3 = y2 + h2 + 0.6, h3 = 0.7, m3 = y3 + h3 / 2, my = y2 + h2 + 0.32, xv = 3.0, wv = 1.35, xo = 4.95, wo = 1.25, xt = 6.8, wt = 1.25;
  box([tx('真实上下文 '), it('c'), tx('', 1), tx('30 维')], x1, y3, w1, h3, { line: C.sub, dash: true }); box([tx('价值网络', 1), tx('输入 '), it('o'), tx('、'), it('z')], xv, y3, wv, h3, { line: C.sub, dash: true });
  box([tx('PPO', 1, { bold: true }), tx('训练循环')], xo, y3, wo, h3, { line: C.sub, dash: true }); box([tx('评测', 1, { bold: true }), tx('行驶成功率')], xt, y3, wt, h3, { line: C.main2, lw: 2.5 });
  go([[x1 + 0.92, y3], [x1 + 0.92, my], [xe + 0.25, my], [xe + 0.25, ye + he]], D1);
  go([[xe + 0.7, y2 + h2], [xe + 0.7, y3]], D1); lab([it('z')], xe + 0.76, y2 + h2 + 0.14, 0.25);
  go([[xv + wv, m3], [xo, m3]], D1); lab('价值', xv + wv, m3 - 0.3, xo - xv - wv); go([[xo + 0.3, y3], [xo + 0.3, y2 + h2]], D1); lab('更新', xo - 0.3, y2 + h2 + 0.14, 0.54, { align: 'right' });
  go([[xo + wo, m3], [xt, m3]], { color: C.main2, w: 2.5 }); lab('模型', xo + wo, m3 - 0.3, xt - xo - wo);
  go([[7.75, m1], [7.75, my], [xo + 0.95, my], [xo + 0.95, y3]], D1); lab('观测、奖励', 6.2, my - 0.29, 1.4, { align: 'right' });
  // 图例
  const ly = (y3 + h3 + G.y1) / 2;
  [['在线控制', 2.3, {}], ['仅训练', 4.05, D1], ['评测', 5.6, { color: C.main2, w: 2.5 }]].forEach(([t, x, o]) => { go([[x, ly], [x + 0.45, ly]], o); lab(t, x + 0.54, ly - 0.14, 1.0, { align: 'left' }); });

  // ── 输入与输出 ──
  const q = L.panel(s, { ...b, title: '策略网络的输入与输出' }), W = b.w - 0.16, br = (v) => ({ text: v.map((t, i) => ({ text: t, options: { breakLine: i < v.length - 1 } })), options: { align: 'left' } });
  const nm = (v, y, e) => ({ text: [{ text: v + ' ', options: { bold: true, breakLine: !!e } }, ...(e ? [{ text: e + ' ', options: { bold: true } }] : []), it(y)] });
  L.table(s, [['变量', '维数', '组成'],
    [nm('观测', 'o'), '53', br(['机身角速度、重力投影', '速度指令、腿关节角', '关节速度、上一步动作'])],
    [nm('部署条件', 'c\u0302', '向量'), '30', br(['16 位失效标志', '质量、摩擦、关节零偏'])],
    [nm('动作', 'a'), '16', br(['12 个腿关节目标角', '4 个轮目标转速'])]],
  { x: b.x + 0.08, y: q.y, w: W, colW: [1.12, 0.7, W - 1.82], rowH: [0.42, 0.98, 0.76, 0.76], fontSize: F.small });
  const y = q.y + 3.08, H = q.y + q.h - y, bw = (q.w - 0.16) / 2;
  [['策略频率', '50 Hz', C.orange], ['仿真频率', '200 Hz', C.main]].forEach(([t, v, c], i) => { const x = q.x + i * (bw + 0.16); L.rect(s, x, y, bw, H, { fill: C.pale, name: '数据底' }); L.rect(s, x, y, 0.07, H, { fill: c, name: '数据边' }); L.text(s, [{ text: t, options: { breakLine: true } }, { text: v, options: { fontSize: 24, bold: true, color: c } }], x + 0.07, y, bw - 0.07, H, { align: 'center' }); });
  L.conclude(s, '失效标志随部署条件向量输入策略网络，策略网络输出 16 个电机的动作');
};
