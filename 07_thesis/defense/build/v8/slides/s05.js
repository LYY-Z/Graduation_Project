// 第 5 页：3.1 三种策略网络（论文 4.3、4.4、5.1 节，图 4-1）
module.exports = function (pres, L) {
  const { C, G } = L;
  const s = L.slide({ nav: 2, title: '3.1 策略网络结构', claim: '两种对照网络沿用已有文献的结构；共享网络令四条腿共用同一腿网络' });
  const gap = 0.6, w = (G.w - 2 * gap) / 3, y0 = 2.0, yi = 2.84, ih = 0.44, yn = 3.6, nh = 1.55, yo = 5.46, d = 0.17;
  const go = (x, y1, y2) => L.line(s, x, y1, x, y2, { color: C.dark, w: 2.25, head: true });
  [{ n: '整机网络', k: '对照', c: C.gray, t: C.ink, f: C.rest, inp: ['整机输入'], net: '整机网络 × 1', dims: [61, 512, 256, 128, 16], par: '204696', src: '采用 GRAM 的策略网络' },
    { n: '对称网络', k: '对照', c: C.main, t: C.main, f: C.light, inp: ['原输入', '镜像输入'], net: '同一整机网络 × 2', dims: [61, 512, 256, 128, 16], par: '204696', src: '加左右镜像约束，方法同 ReLimb' },
    { n: '共享网络', k: '本文', c: C.orange, t: C.orange, f: C.orangePale, inp: ['左前', '右前', '左后', '右后'], net: '同一腿网络 × 4', dims: [84, 512, 256, 128, 4], par: '208260', src: '腿间参数共享，同步重排失效标志' }].forEach((q, i) => {
    const x = G.x + i * (w + gap), k = q.inp.length, g = 0.12, u = (w - g * (k - 1)) / k;
    L.text(s, [{ text: q.n, options: { bold: true, color: q.t } }, { text: '（' + q.k + '）', options: { color: q.t } }], x, y0, w, 0.44, { fontSize: 24, align: 'center' });
    L.text(s, q.src, x - 0.2, y0 + 0.44, w + 0.4, 0.32, { fontSize: 18, color: C.sub, align: 'center' });
    q.inp.forEach((t, j) => {
      const cx = x + j * (u + g);
      L.rect(s, cx, yi, u, ih, { fill: C.white, line: q.c, lw: 1.75, text: t, fontSize: 20, name: '输入' });
      go(cx + u / 2, yi + ih + 0.03, yn - 0.03); if (k !== 2) go(cx + u / 2, yn + nh + 0.03, yo - 0.03);
    });
    if (k === 2) { go(x + w / 2, yn + nh + 0.03, yo - 0.03); L.text(s, '逆镜像后取平均', x + w / 2 + 0.12, yn + nh + 0.0, 1.75, 0.3, { fontSize: 18 }); }
    L.rect(s, x, yn, w, nh, { fill: q.f, name: '网络' });
    L.text(s, q.net, x, yn + 0.06, w, 0.38, { fontSize: 22, bold: true, color: q.t, align: 'center' });
    // 层宽条（高度按层宽的对数）
    L.text(s, q.dims.join('-'), x, yn + nh - 0.36, w, 0.32, { fontSize: 18, align: 'center' });
    const m = yn + 0.81, v = 0.62, x1 = x + w / 2 - 2 * v, bh = (z) => 0.1 + 0.58 * Math.log2(z / 4) / 7;
    L.line(s, x1, m, x1 + 4 * v, m, { color: q.c, w: 1.75 });
    q.dims.forEach((z, j) => L.rect(s, x1 + j * v - 0.11, m - bh(z) / 2, 0.22, bh(z), { fill: q.c, name: '层' }));
    // 16 个电机动作：每条腿 4 个
    const cw = w / 4;
    for (let a = 0; a < 4; a++) for (let b = 0; b < 4; b++) L.oval(s, x + a * cw + cw / 2 + (b - 1.5) * 0.2 - d / 2, yo + 0.04, d, d, { fill: q.c, name: '电机动作' });
    L.text(s, '参数量 ' + q.par + (i < 2 ? '（含 8 维编码器）' : ''), x, yo + 0.25, w, 0.36, { fontSize: 18, align: 'center' });
  });
  L.text(s, '输入：观测 53 维、条件向量 30 维，共享网络每条腿另加 1 位前后腿标志位；输出：动作 16 维', G.x, 6.22, G.w, 0.34, { fontSize: 18, color: C.sub, align: 'center' });
  L.text(s, '三种网络均用 PPO 强化学习训练，奖励函数与失效采样相同', G.x, 6.58, G.w, 0.38, { fontSize: 20, bold: true, color: C.dark, align: 'center' });
};
