// 第 5 页：3.2 控制框架与三种策略网络（论文 3.1 节、图 4-1、4.3–4.4 节、5.1 节）
module.exports = function (pres, L) {
  const { C, F, G } = L;
  const s = L.slide({ nav: 2, title: '3.2 控制框架与三种策略网络', purpose: '说明策略网络在控制回路中的位置，以及三种网络利用对称性的不同方式' });
  const go = (x1, y1, x2, y2, o = {}) => L.line(s, x1, y1, x2, y2, { color: C.dark, w: 2, head: true, ...o });

  // ── 控制回路 ──
  const y = G.y0, h = 0.72, m = y + h / 2, A = [G.x + 0.3, 3.3], B = [5.25, 2.75], K = [10.35, 2.2], fy = y + h + 0.24;
  L.rect(s, A[0], y, A[1], h, { fill: C.light, line: C.main, name: '条件向量' });
  L.text(s, [{ text: '条件向量 30 维', options: { bold: true, breakLine: true } }, { text: '含 16 位失效标志', options: { color: C.red } }], A[0], y, A[1], h, { align: 'center' });
  L.rect(s, B[0], y, B[1], h, { fill: C.dark, text: '策略网络（50 Hz）', bold: true, color: C.white, fontSize: 20 });
  L.rect(s, K[0], y, K[1], h, { fill: C.light, line: C.main, text: 'Go2-W 机器人', bold: true });
  go(A[0] + A[1], m, B[0] - 0.02, m); go(B[0] + B[1], m, K[0] - 0.02, m);
  L.text(s, '16 个电机的目标', B[0] + B[1] + 0.05, m - 0.36, K[0] - B[0] - B[1] - 0.15, 0.32, { align: 'center' });
  const kx = K[0] + K[1] / 2, bx = B[0] + B[1] / 2;
  go(kx, y + h, kx, fy, { head: false }); go(kx, fy, bx, fy, { head: false }); go(bx, fy, bx, y + h + 0.02);
  L.text(s, '观测 53 维', B[0] + B[1] + 0.05, fy - 0.33, K[0] - B[0] - B[1] - 0.15, 0.3, { align: 'center' });

  // ── 三种网络：输入 → 层宽条 → 输出 ──
  const ty = 3.12, H = G.y1 - ty, gap = 0.26, w = (G.w - 2 * gap) / 3;
  const col = [
    { n: '整机网络（对照）', c: C.gray, f: C.pale, inp: ['整机输入'], dims: [61, 512, 256, 128, 16], net: '一个整机网络', out: '16 维动作', sym: '无结构约束', par: '204696（含编码器）' },
    { n: '对称网络（对照）', c: C.main, f: C.light, inp: ['原输入', '镜像输入'], dims: [61, 512, 256, 128, 16], net: '同一整机网络 × 2', out: '镜像还原后取平均，16 维动作', sym: '左右镜像', par: '204696（含编码器）' },
    { n: '共享网络（本文）', c: C.orange, f: C.orangePale, inp: ['左前腿', '右前腿', '左后腿', '右后腿'], dims: [84, 512, 256, 128, 4], net: '同一腿网络 × 4', out: '每腿 4 维，合为 16 维动作', sym: '左右镜像 + 前后换位', par: '208260' }];
  col.forEach((q, i) => {
    const x = G.x + i * (w + gap), px = x + 0.15, pw = w - 0.3, me = i === 2;
    L.rect(s, x, ty, w, H, { line: q.c, lw: me ? 3 : 1.25, name: '版块框' }); L.tag(s, q.n, x, ty, w, 0.38, { fill: q.c, fontSize: F.label });
    const y1 = ty + 0.47, ih = 0.32, y2 = y1 + ih + 0.2, nh = 1.0, y3 = y2 + nh + 0.2, k = q.inp.length, u = (pw - 0.1 * (k - 1)) / k;
    q.inp.forEach((t, j) => { const cx = px + j * (u + 0.1); L.rect(s, cx, y1, u, ih, { fill: C.white, line: q.c, lw: 1.25, text: t, fontSize: F.small, wrap: false }); go(cx + u / 2, y1 + ih, cx + u / 2, y2, { w: 1.75 }); go(cx + u / 2, y2 + nh, cx + u / 2, y3, { w: 1.75 }); });
    L.rect(s, px, y2, pw, nh, { fill: q.f, line: q.c, lw: 1.75, name: '网络' });
    L.text(s, q.net, px, y2 + 0.03, pw, 0.3, { bold: true, color: i ? q.c : C.ink, align: 'center' });
    const v = pw / 5, base = y2 + nh - 0.3, bh = (d) => 0.07 + 0.27 * Math.log2(d / 4) / 7;
    q.dims.forEach((d, j) => { const cx = px + (j + 0.5) * v; if (j) L.line(s, cx - v + 0.14, base - 0.035, cx - 0.14, base - 0.035, { color: C.gray, w: 1 }); L.rect(s, cx - 0.14, base - bh(d), 0.28, bh(d), { fill: q.c, name: '层' }); L.text(s, String(d), cx - v / 2, base + 0.01, v, 0.28, { fontSize: F.small, align: 'center' }); });
    L.rect(s, px, y3, pw, ih, { fill: C.white, line: q.c, lw: 1.25, text: q.out, fontSize: F.small });
    const ly = y3 + ih + 0.06, lh = (ty + H - ly - 0.04) / 2;
    [['对称性', q.sym], ['参数量', q.par]].forEach(([a, b], j) => L.text(s, [{ text: a + '：', options: { color: C.sub } }, { text: b, options: { bold: true, color: me && !j ? C.orange : C.ink } }], px, ly + j * lh, pw, lh, { align: 'center' }));
  });
  L.conclude(s, '三种网络参数量相近，训练算法、奖励函数与失效采样相同');
};
