// 第 6 页：3.2 控制系统总体框架（论文图 4-3，表 3-1、4-2）
module.exports = function (pres, L) {
  const { C, F, G } = L;
  const s = L.slide({ nav: 2, title: '3.2 控制系统总体框架' });
  const [a, b] = L.cols([8.55, 3.603], undefined, 0.28);
  L.panel(s, { ...a, title: '系统框图' });
  const it = (t) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math' } }), tx = (t, e, o) => ({ text: t, options: { breakLine: !!e, ...o } });
  const lab = (t, x, y, w, o = {}) => L.text(s, t, x, y, w, 0.26, { fontSize: F.small, align: 'center', ...o });
  const box = (t, x, y, w, h, o = {}) => { L.rect(s, x, y, w, h, { fill: C.white, line: C.dark, lw: 1.25, name: '框', ...o }); L.text(s, t, x, y, w, h, { fontSize: F.small, align: 'center', color: o.color || C.ink }); };
  const go = (p, o = {}) => p.slice(1).forEach((q, i) => L.line(s, p[i][0], p[i][1], q[0], q[1], { color: C.dark, w: 1.75, head: i === p.length - 2, ...o }));
  const D1 = { dash: true, color: C.sub }, RD = { color: C.red, w: 2 };

  // 图例
  L.line(s, 6.25, 1.74, 6.65, 1.74, { color: C.dark, w: 1.75, head: true }); lab('在线控制', 6.7, 1.61, 0.8, { align: 'left' });
  L.line(s, 7.6, 1.74, 8.0, 1.74, { ...D1, w: 1.75, head: true }); lab('仅训练', 8.05, 1.61, 0.62, { align: 'left' });

  // 三个区
  const zx = a.x + 0.12, zw = a.w - 0.24, Z = [[2.02, 1.1, ['仿', '真']], [3.56, 1.4, ['策', '略']], [5.27, 1.03, ['训', '练']]];
  Z.forEach(([y, h, t], i) => { L.rect(s, zx, y, zw, h, { fill: C.pale, line: i === 2 ? C.gray : undefined, dash: true, name: '分区' }); L.rect(s, zx, y, 0.34, h, { fill: i === 2 ? C.gray : C.main2, name: '区名底' }); L.text(s, t.map((q, j) => ({ text: q, options: { breakLine: !j } })), zx, y, 0.34, h, { bold: true, color: C.white, align: 'center' }); });

  // 仿真区
  const y1 = 2.14, h1 = 0.86, m1 = y1 + h1, x1 = 1.05, w1 = 1.8, xr = 3.55, wr = 2.3, xp = 6.95, wp = 1.72;
  box([tx('失效注入模块', 1, { bold: true, color: C.red }), tx('强度置零，加阻力')], x1, y1, w1, h1, { line: C.red, lw: 2 });
  box([tx('机器人与执行器模型', 1, { bold: true }), tx('腿关节 PD，轮速度控制')], xr, y1, wr, h1);
  box([tx('Isaac Lab 仿真', 1, { bold: true }), tx('5 ms（200 Hz）')], xp, y1, wp, h1);
  go([[x1 + w1, y1 + h1 / 2], [xr, y1 + h1 / 2]], RD);
  go([[xr + wr, y1 + 0.3], [xp, y1 + 0.3]]); lab('力矩', xr + wr, y1 + 0.02, xp - xr - wr);
  go([[xp, y1 + 0.56], [xr + wr, y1 + 0.56]]); lab('状态', xr + wr, y1 + 0.6, xp - xr - wr);

  // 策略区
  const y2 = 3.66, h2 = 1.2, xe = 3.45, we = 1.02, xk = 5.2, wk = 2.95;
  box([tx('部署条件向量 ', 0, { bold: true }), { text: 'c\u0302', options: { italic: true, fontFace: 'Cambria Math', breakLine: true } }, tx('30 维', 1), tx('含 16 位失效标志')], x1, y2, w1, h2);
  L.rect(s, xk, y2, wk, h2, { fill: C.orangePale, line: C.orange, lw: 2.5, name: '策略网络' });
  L.text(s, [tx('策略网络 ', 0, { bold: true }), it('π'), { text: 'θ', options: { italic: true, fontFace: 'Cambria Math', subscript: true } }, tx('（50 Hz）', 0, { bold: true })], xk, y2 + 0.03, wk, 0.32, { align: 'center' });
  const r1 = y2 + 0.38, r2 = y2 + 0.79, rh = 0.33;
  L.rect(s, xk + 0.12, r1, wk - 0.24, rh, { fill: C.orange, text: '共享网络（本文）', fontSize: F.small, bold: true, color: C.white });
  L.rect(s, xk + 0.12, r2, wk - 0.24, rh, { fill: C.white, line: C.gray, text: '整机网络、对称网络（对照）', fontSize: F.small });
  const ye = r2 - 0.12, he = y2 + h2 - ye;
  box([tx('上下文', 1), tx('编码器')], xe, ye, we, he);
  go([[x1 + w1, r1 + rh / 2], [xk + 0.12, r1 + rh / 2]]); lab('直接读取', 3.5, r1 + rh / 2 - 0.29, 1.1);
  go([[x1 + w1, r2 + 0.1], [xe, r2 + 0.1]]);
  go([[xe + we, r2 + rh / 2], [xk + 0.12, r2 + rh / 2]]); lab([it('z'), tx(' 8 维')], xe + we, r2 + rh / 2 - 0.27, xk - xe - we, {});
  go([[x1 + 0.9, m1], [x1 + 0.9, y2]], RD); lab([tx('失效标志 '), it('m')], x1 + 0.97, m1 + 0.27 - 0.13 + 0.06, 1.1, { align: 'left', color: C.red });
  go([[5.55, y2], [5.55, m1]]); lab([tx('动作 '), it('a'), tx(' 16 维')], 4.0, m1 + 0.2, 1.46, { align: 'right', bold: true });
  go([[7.55, m1], [7.55, y2]]); lab([tx('观测 '), it('o'), tx(' 53 维')], 6.0, m1 + 0.2, 1.46, { align: 'right', bold: true });

  // 训练与评测区
  const y3 = 5.37, h3 = 0.83, m3 = y3 + h3 / 2, xv = 3.35, wv = 1.32, xo = 5.3, wo = 1.47, xt = 7.45, wt = 1.33;
  box([tx('真实上下文 '), it('c'), tx('', 1), tx('（30 维）')], x1, y3, w1, h3, { line: C.sub, dash: true });
  box([tx('价值网络 '), it('V'), { text: 'φ', options: { italic: true, fontFace: 'Cambria Math', subscript: true, breakLine: true } }, tx('输入 '), it('o'), tx('、'), it('z')], xv, y3, wv, h3, { line: C.sub, dash: true });
  box([tx('PPO 训练循环', 1, { bold: true }), tx('更新网络参数')], xo, y3, wo, h3, { line: C.sub, dash: true });
  box([tx('评测程序', 1, { bold: true }), tx('统计成功率')], xt, y3, wt, h3, { line: C.main, lw: 2 });
  go([[x1 + w1, m3], [3.1, m3], [3.1, ye + he - 0.14], [xe, ye + he - 0.14]], D1);
  go([[3.96, y2 + h2], [3.96, y3]], D1); lab([it('z')], 4.02, 4.98, 0.2);
  go([[xv + wv, m3], [xo, m3]], D1); lab('价值', xv + wv, m3 - 0.29, xo - xv - wv);
  go([[5.75, y3], [5.75, y2 + h2]], D1); lab('更新', 5.22, 4.98, 0.48, { align: 'right' });
  go([[xo + wo, m3], [xt, m3]]); lab('检查点', xo + wo, m3 - 0.29, xt - xo - wo);
  go([[8.4, m1], [8.4, 5.11], [6.5, 5.11], [6.5, y3]], D1);
  L.text(s, ['观', '测', ' ', '奖', '励'].map((t, i) => ({ text: t, options: { breakLine: i < 4, fontSize: i === 2 ? 6 : 14 } })), 8.46, 3.66, 0.26, 1.2, { fontSize: F.small, align: 'center', color: C.sub });

  // ── 关键参数 ──
  const p = L.panel(s, { ...b, title: '关键参数' });
  const R = [['项目', '取值'], ['仿真平台', 'Isaac Lab'], ['物理频率', '200 Hz'], ['控制频率', '50 Hz'], ['回合长度', '20 s（1000 步）'], ['观测维数', '53'], ['条件向量维数', '30'], ['动作维数', '16'], ['训练算法', 'PPO'], ['并行环境数', '4096'], ['每次迭代样本', '98304'], ['训练迭代次数', '10000']];
  L.table(s, R, { x: p.x, y: p.y, w: p.w, colW: [p.w * 0.5, p.w * 0.5], rowH: R.map(() => p.h / R.length) });
  L.conclude(s, '同一策略依据失效标志在线调整动作，无需切换控制器或重新训练');
};
