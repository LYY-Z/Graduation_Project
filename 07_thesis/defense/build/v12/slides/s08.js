// 第 8 页：3.3 策略网络结构（论文 4.3、4.4、4.6 节，图 4-1）
module.exports = function (pres, L) {
  const { C, G } = L;
  const s = L.slide({ nav: 2, title: '3.3 策略网络结构', tag: '创新点 1', purpose: '设计腿间参数共享的策略网络，并以整机网络、对称网络作为对照' });
  const go = (x1, y1, x2, y2) => L.line(s, x1, y1, x2, y2, { color: C.dark, w: 2, head: true });
  const ty = G.y0, H = G.y1 - ty, gap = G.gap, w = (G.w - 2 * gap) / 3;
  const br = (t) => t.map((q, i) => ({ text: q, options: { breakLine: i < t.length - 1 } }));
  const col = [
    { n: '整机网络（对照）', c: C.gray, f: C.pale, inp: ['整机输入'], dims: '61–512–256–128–16', net: '整机网络 × 1', comp: ['输入 61 = 观测 53', '+ 条件向量编码 8'], out: '16 维动作', calc: ['全连接网络，每步计算 1 次'], src: '采用 GRAM 的策略网络', par: '204696（含编码器）' },
    { n: '对称网络（对照）', c: C.main, f: C.light, inp: ['原输入', '镜像输入'], dims: '61–512–256–128–16', net: '同一整机网络 × 2', comp: ['输入 61 = 观测 53', '+ 条件向量编码 8'], out: '逆镜像后取平均，16 维动作', calc: ['同一网络对原输入和镜像', '输入各计算 1 次'], src: '左右镜像约束，方法同 ReLimb', par: '204696（含编码器）' },
    { n: '共享网络（本文）', c: C.orange, f: C.orangePale, inp: ['左前腿', '右前腿', '左后腿', '右后腿'], dims: '84–512–256–128–4', net: '同一腿网络 × 4', comp: ['输入 84 = 观测 53 + 条件向量 30', '+ 前后腿标志位 1'], out: '每条腿 4 维，合为 16 维动作', calc: ['同一腿网络对四条腿', '各计算 1 次'], src: '观测与失效标志同步重排', par: '208260' }];
  col.forEach((q, i) => {
    const x = G.x + i * (w + gap), px = x + 0.15, pw = w - 0.3, me = i === 2;
    L.rect(s, x, ty, w, H, { line: q.c, lw: me ? 2.25 : 1, name: '版块框' }); L.tag(s, q.n, x, ty, w, 0.42, { fill: q.c, fontSize: 20 });
    const y1 = ty + 0.52, ih = 0.38, ag = 0.24, y2 = y1 + ih + ag, nh = 1.32, y3 = y2 + nh + ag, k = q.inp.length, u = (pw - 0.1 * (k - 1)) / k;
    q.inp.forEach((t, j) => { const cx = px + j * (u + 0.1); L.rect(s, cx, y1, u, ih, { fill: C.white, line: q.c, lw: 1.25, text: t, wrap: false }); go(cx + u / 2, y1 + ih, cx + u / 2, y2); go(cx + u / 2, y2 + nh, cx + u / 2, y3); });
    L.rect(s, px, y2, pw, nh, { fill: q.f, line: q.c, lw: 1.5, name: '网络' });
    L.text(s, q.net, px, y2 + 0.05, pw, 0.36, { fontSize: 20, bold: true, color: i ? q.c : C.ink, align: 'center' });
    L.text(s, q.dims, px, y2 + 0.4, pw, 0.32, { bold: true, align: 'center', wrap: false });
    L.text(s, br(q.comp), px, y2 + 0.72, pw, 0.56, { fontSize: 16, align: 'center', wrap: false });
    L.rect(s, px, y3, pw, ih, { fill: C.white, line: q.c, lw: 1.25, text: q.out, wrap: false });
    const ly = y3 + ih + 0.08;
    L.text(s, br(q.calc), x, ly, w, 0.58, { align: 'center', wrap: false }); L.rect(s, px, ly + 0.61, pw, 0.01, { fill: C.rule, name: '分隔线' });
    L.text(s, q.src, x, ly + 0.64, w, 0.3, { align: 'center', wrap: false }); L.text(s, [{ text: '参数量：', options: {} }, { text: q.par, options: { bold: true } }], x, ly + 0.95, w, 0.3, { align: 'center', wrap: false });
  });
  L.conclude(s, '三种网络参数量相近，奖励函数与失效采样相同，差别在网络结构与输入方式');
};
