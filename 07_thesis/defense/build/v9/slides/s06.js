// 第 6 页：3.2 控制框架与策略网络结构（论文 3.1、4.3–4.5、5.1 节，图 4-1，表 4-2）
module.exports = function (pres, L) {
  const { C, F, G } = L;
  const s = L.slide({ nav: 2, title: '3.2 控制框架与策略网络结构', purpose: '确定策略网络的输入与输出，设计共享网络，并以两种已有结构作为对照' });
  const go = (x1, y1, x2, y2, o = {}) => L.line(s, x1, y1, x2, y2, { color: C.dark, w: 2, head: true, ...o });

  // ── 控制回路 ──
  const y = G.y0, h = 0.66, m = y + h / 2, A = [G.x, 3.4], B = [5.0, 3.0], K = [G.x + G.w - 2.5, 2.5], fy = y + h + 0.2;
  L.rect(s, A[0], y, A[1], h, { fill: C.light, line: C.main, name: '条件向量' });
  L.text(s, [{ text: '部署条件向量 30 维', options: { bold: true, breakLine: true } }, { text: '含 16 位失效标志', options: { color: C.red } }], A[0], y, A[1], h, { align: 'center' });
  L.rect(s, B[0], y, B[1], h, { fill: C.dark, text: '策略网络（50 Hz）', bold: true, color: C.white, fontSize: 20 });
  L.rect(s, K[0], y, K[1], h, { fill: C.light, line: C.main, name: '机器人' });
  L.text(s, [{ text: 'Go2-W 机器人', options: { bold: true, breakLine: true } }, { text: '仿真频率 200 Hz', options: {} }], K[0], y, K[1], h, { align: 'center' });
  go(A[0] + A[1], m, B[0] - 0.02, m); go(B[0] + B[1], m, K[0] - 0.02, m);
  L.text(s, '动作 16 维', B[0] + B[1], m - 0.34, K[0] - B[0] - B[1], 0.3, { align: 'center' });
  const kx = K[0] + K[1] / 2, bx = B[0] + B[1] / 2;
  go(kx, y + h, kx, fy, { head: false }); go(kx, fy, bx, fy, { head: false }); go(bx, fy, bx, y + h + 0.02);
  L.text(s, '观测 53 维', B[0] + B[1], fy - 0.32, K[0] - B[0] - B[1], 0.3, { align: 'center' });

  // ── 三种网络 ──
  const ty = 2.96, H = 6.08 - ty, gap = G.gap, w = (G.w - 2 * gap) / 3;
  const col = [
    { n: '整机网络（对照）', c: C.gray, f: C.pale, inp: ['整机输入'], dims: '61-512-256-128-16', net: '整机网络 × 1', out: '16 维动作', src: '采用 GRAM 的策略网络', par: '204696（含编码器）' },
    { n: '对称网络（对照）', c: C.main, f: C.light, inp: ['原输入', '镜像输入'], dims: '61-512-256-128-16', net: '同一整机网络 × 2', out: '逆镜像后取平均，16 维动作', src: '左右镜像约束，方法同 ReLimb', par: '204696（含编码器）' },
    { n: '共享网络（本文）', c: C.orange, f: C.orangePale, inp: ['左前腿', '右前腿', '左后腿', '右后腿'], dims: '84-512-256-128-4', net: '同一腿网络 × 4', out: '每条腿 4 维，合为 16 维动作', src: '腿间参数共享，重排失效标志', par: '208260' }];
  col.forEach((q, i) => {
    const x = G.x + i * (w + gap), px = x + 0.15, pw = w - 0.3, me = i === 2;
    L.rect(s, x, ty, w, H, { line: q.c, lw: me ? 2.25 : 1, name: '版块框' }); L.tag(s, q.n, x, ty, w, 0.38, { fill: q.c, fontSize: F.label });
    const y1 = ty + 0.49, ih = 0.34, y2 = y1 + ih + 0.21, nh = 0.7, y3 = y2 + nh + 0.21, k = q.inp.length, u = (pw - 0.1 * (k - 1)) / k;
    q.inp.forEach((t, j) => { const cx = px + j * (u + 0.1); L.rect(s, cx, y1, u, ih, { fill: C.white, line: q.c, lw: 1.25, text: t, fontSize: F.small, wrap: false }); go(cx + u / 2, y1 + ih, cx + u / 2, y2, { w: 1.75 }); go(cx + u / 2, y2 + nh, cx + u / 2, y3, { w: 1.75 }); });
    L.rect(s, px, y2, pw, nh, { fill: q.f, line: q.c, lw: 1.5, name: '网络' });
    L.text(s, [{ text: q.net, options: { bold: true, color: i ? q.c : C.ink, breakLine: true } }, { text: q.dims, options: {} }], px, y2, pw, nh, { align: 'center' });
    L.rect(s, px, y3, pw, ih, { fill: C.white, line: q.c, lw: 1.25, text: q.out, fontSize: F.small });
    const ly = y3 + ih + 0.05, lh = (ty + H - ly - 0.04) / 2;
    [['', q.src], ['参数量：', q.par]].forEach(([a, b], j) => L.text(s, [...(a ? [{ text: a, options: { color: C.sub } }] : []), { text: b, options: { bold: j === 1 } }], x, ly + j * lh, w, lh, { align: 'center', wrap: false }));
  });
  L.note(s, '输入维数：61 = 观测 53 + 条件向量经编码器输出 8；84 = 观测 53 + 条件向量 30 + 前后腿标志位 1', G.x, 6.17, G.w);
  L.conclude(s, '三种网络参数量相近，均采用 PPO 强化学习算法训练，奖励函数与失效采样相同');
};
