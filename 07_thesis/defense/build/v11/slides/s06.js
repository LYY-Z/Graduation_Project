// 第 6 页：3.3 策略网络结构（论文 4.3、4.4 节，图 4-1）
module.exports = function (pres, L) {
  const { C, F, G } = L;
  const s = L.slide({ nav: 2, title: '3.3 策略网络结构', purpose: '设计共享网络，并以两种已有结构作为对照' });
  const go = (x1, y1, x2, y2) => L.line(s, x1, y1, x2, y2, { color: C.dark, w: 2, head: true });
  const ty = G.y0, H = G.y1 - ty, gap = G.gap, w = (G.w - 2 * gap) / 3;
  const col = [
    { n: '整机网络（对照）', c: C.gray, f: C.pale, inp: ['整机输入'], dims: [61, 512, 256, 128, 16], net: '整机网络 × 1', out: '16 维动作', src: '采用 GRAM 的策略网络', par: '204696（含编码器）' },
    { n: '对称网络（对照）', c: C.main, f: C.light, inp: ['原输入', '镜像输入'], dims: [61, 512, 256, 128, 16], net: '同一整机网络 × 2', out: '逆镜像后取平均，16 维动作', src: '左右镜像约束，方法同 ReLimb', par: '204696（含编码器）' },
    { n: '共享网络（本文）', c: C.orange, f: C.orangePale, inp: ['左前腿', '右前腿', '左后腿', '右后腿'], dims: [84, 512, 256, 128, 4], net: '同一腿网络 × 4', out: '每条腿 4 维，合为 16 维动作', src: '腿间参数共享，重排失效标志', par: '208260' }];
  col.forEach((q, i) => {
    const x = G.x + i * (w + gap), px = x + 0.15, pw = w - 0.3, me = i === 2;
    L.rect(s, x, ty, w, H, { line: q.c, lw: me ? 2.25 : 1, name: '版块框' }); L.tag(s, q.n, x, ty, w, 0.42, { fill: q.c, fontSize: 20 });
    const y1 = ty + 0.56, ih = 0.42, ag = 0.26, y2 = y1 + ih + ag, nh = 1.44, y3 = y2 + nh + ag, k = q.inp.length, u = (pw - 0.1 * (k - 1)) / k;
    q.inp.forEach((t, j) => { const cx = px + j * (u + 0.1); L.rect(s, cx, y1, u, ih, { fill: C.white, line: q.c, lw: 1.25, text: t, wrap: false }); go(cx + u / 2, y1 + ih, cx + u / 2, y2); go(cx + u / 2, y2 + nh, cx + u / 2, y3); });
    L.rect(s, px, y2, pw, nh, { fill: q.f, line: q.c, lw: 1.5, name: '网络' });
    L.text(s, q.net, px, y2 + 0.05, pw, 0.36, { fontSize: 20, bold: true, color: i ? q.c : C.ink, align: 'center' });
    // 各层维数：柱高按维数的平方根
    const u2 = (pw - 0.2) / 5, base = y2 + nh - 0.37;
    L.line(s, px + 0.25, base, px + pw - 0.25, base, { color: q.c, w: 1.5 });
    q.dims.forEach((d, j) => { const bh = Math.sqrt(d / 512) * 0.56, cx = px + 0.1 + (j + 0.5) * u2; L.rect(s, cx - 0.17, base - bh, 0.34, bh, { fill: q.c, name: '层' }); L.text(s, String(d), cx - u2 / 2, base + 0.03, u2, 0.3, { align: 'center' }); });
    L.rect(s, px, y3, pw, ih, { fill: C.white, line: q.c, lw: 1.25, text: q.out, wrap: false });
    const ly = y3 + ih + 0.08, lh = (ty + H - ly - 0.06) / 2;
    L.text(s, q.src, x, ly, w, lh, { align: 'center', wrap: false }); L.text(s, [{ text: '参数量：', options: {} }, { text: q.par, options: { bold: true } }], x, ly + lh, w, lh, { align: 'center', wrap: false });
  });
  L.conclude(s, '三种网络参数量相近，观测、动作与训练条件相同');
};
