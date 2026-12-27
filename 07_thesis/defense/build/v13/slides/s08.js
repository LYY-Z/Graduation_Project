// 第 8 页：3.3 策略网络结构（论文 4.3、4.4、4.6 节，图 4-1）
module.exports = function (pres, L) {
  const { C, G } = L;
  const s = L.slide({ nav: 2, title: '3.3 策略网络结构', tag: '创新点 1' });
  const go = (x, y1, y2) => L.line(s, x, y1 + 0.03, x, y2 - 0.03, { color: C.dark, w: 2, head: true });
  const ty = G.y0, H = G.y1 - ty, w = (G.w - 2 * G.gap) / 3;
  const col = [
    { n: '整机网络（对照）', c: C.gray, f: C.pale, inp: ['整机输入'], dims: '61–512–256–128–16', net: '整机网络 × 1', out: '16 维动作', src: '全连接网络', par: '204696' },
    { n: '对称网络（对照）', c: C.main, f: C.light, inp: ['原输入', '镜像输入'], dims: '61–512–256–128–16', net: '同一整机网络 × 2', out: '取平均，16 维动作', src: '左右镜像约束', par: '204696' },
    { n: '共享网络（本文）', c: C.orange, f: C.orangePale, inp: ['左前腿', '右前腿', '左后腿', '右后腿'], dims: '84–512–256–128–4', net: '同一腿网络 × 4', out: '合为 16 维动作', src: '四条腿共用参数', par: '208260' }];
  col.forEach((q, i) => {
    const x = G.x + i * (w + G.gap), px = x + 0.13, pw = w - 0.26, me = i === 2;
    L.rect(s, x, ty, w, H, { line: q.c, lw: me ? 2.25 : 1, name: '版块框' }); L.tag(s, q.n, x, ty, w, 0.44, { fill: q.c, fontSize: 20 });
    const y1 = ty + 0.64, ih = 0.46, ag = 0.36, y2 = y1 + ih + ag, nh = 1.1, y3 = y2 + nh + ag, k = q.inp.length, u = (pw - 0.07 * (k - 1)) / k;
    q.inp.forEach((t, j) => { const cx = px + j * (u + 0.07); L.rect(s, cx, y1, u, ih, { fill: C.white, line: q.c, lw: 1.25, text: t, wrap: false }); go(cx + u / 2, y1 + ih, y2); go(cx + u / 2, y2 + nh, y3); });
    L.rect(s, px, y2, pw, nh, { fill: q.f, line: q.c, lw: 1.5, name: '网络' });
    L.text(s, q.net, px, y2 + 0.12, pw, 0.42, { fontSize: 22, bold: true, color: i ? q.c : C.ink, align: 'center' });
    L.text(s, q.dims, px, y2 + 0.58, pw, 0.36, { align: 'center', wrap: false });
    L.rect(s, px, y3, pw, ih, { fill: C.white, line: q.c, lw: 1.25, text: q.out, wrap: false });
    const ly = y3 + ih + 0.2, lh = (ty + H - 0.12 - ly) / 2;
    L.text(s, q.src, x, ly, w, lh, { align: 'center', bold: true, color: i ? q.c : C.ink, wrap: false });
    L.text(s, [{ text: '参数量：', options: {} }, { text: q.par, options: { bold: true } }], x, ly + lh, w, lh, { align: 'center', wrap: false });
  });
  L.conclude(s, '三种网络参数量相近，奖励函数与失效采样相同，差别在网络结构与输入');
};
