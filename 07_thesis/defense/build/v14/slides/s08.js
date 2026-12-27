// 第 8 页：3.3 策略网络结构（论文 4.3、4.4 节，图 4-1，式 4-1 至 4-3；参数量见 5.1 节）
module.exports = function (pres, L) {
  const { C, G, M } = L, v = M.v, m = M.t, ch = M.hat('c'), fth = M.sub('f', 'θ'), Ti = M.sub('T', 'i');
  const s = L.slide({ nav: 2, title: '3.3 腿间参数共享策略网络', tag: '创新点 1' });
  const go = (x, y1, y2) => L.line(s, x, y1 + 0.03, x, y2 - 0.03, { color: C.dark, w: 2, head: true });
  const ty = G.y0, H = G.y1 - ty, w = (G.w - 2 * G.gap) / 3;
  const mi = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), sb = (t) => mi(t, { subscript: true }), n = (t) => ({ text: t, options: {} });
  const col = [
    { n: '整机网络（对照）', c: C.gray, f: C.pale, inp: ['整机输入'], dims: '61–512–256–128–16', net: '整机网络 × 1', out: '16 维动作', src: '全连接网络（GRAM 原结构）', rd: '条件向量经编码器读取', sym: [[n('enc：上下文编码器')]], pl: '参数量（含编码器）：', eq: [[v('μ'), m(' = '), fth, m('('), v('o'), m(', enc('), ch, m('))')]], par: '204696' },
    { n: '对称网络（对照）', c: C.main, f: C.light, inp: ['原输入', '镜像输入'], dims: '61–512–256–128–16', net: '同一整机网络 × 2', out: '取平均，16 维动作', src: '左右镜像平均（同 ReLimb）', rd: '条件向量经编码器读取', sym: [[mi('M'), n('：左右镜像变换')]], pl: '参数量（含编码器）：', eq: [[v('μ'), m(' = '), M.frac(m('1'), m('2')), m('['), fth, m('('), v('o'), m(', enc('), ch, m('))')], [m('+ '), M.sub('M', 'a'), fth, m('('), M.sub('M', 'o'), v('o'), m(', enc('), M.sub('M', 'c'), ch, m('))]')]], par: '204696' },
    { n: '共享网络（本文）', c: C.orange, f: C.orangePale, inp: ['左前腿', '右前腿', '左后腿', '右后腿'], dims: '84–512–256–128–4', net: '同一腿网络 × 4', out: '合为 16 维动作', src: '四条腿共用参数', rd: '直接读取条件向量', sym: [[mi('T'), sb('i'), n('：视角变换；'), mi('b'), sb('i'), n('：前后腿标志位；')], [mi('R'), sb('i'), n('：各腿动作的符号变换')]], pl: '参数量：', eq: [[M.sup('μ', [m('('), v('i'), m(')')]), m(' = '), M.ss('R', 'i', m('−1')), M.sub('ℓ', 'θ'), m('('), Ti, v('o'), m(', '), Ti, ch, m(', '), M.sub('b', 'i'), m(')')]], par: '208260' }];
  col.forEach((q, i) => {
    const x = G.x + i * (w + G.gap), px = x + 0.13, pw = w - 0.26, me = i === 2;
    L.rect(s, x, ty, w, H, { line: q.c, lw: me ? 2.25 : 1, name: '版块框' }); L.tag(s, q.n, x, ty, w, 0.44, { fill: q.c, fontSize: 20 });
    const y1 = ty + 0.52, ih = 0.36, ag = 0.21, y2 = y1 + ih + ag, nh = 1.08, y3 = y2 + nh + ag, k = q.inp.length, u = (pw - 0.07 * (k - 1)) / k;
    q.inp.forEach((t, j) => { const cx = px + j * (u + 0.07); L.rect(s, cx, y1, u, ih, { fill: C.white, line: q.c, lw: 1.25, text: t, wrap: false }); go(cx + u / 2, y1 + ih, y2); go(cx + u / 2, y2 + nh, y3); });
    L.rect(s, px, y2, pw, nh, { fill: q.f, line: q.c, lw: 1.5, name: '网络' });
    L.text(s, q.net, px, y2 + 0.06, pw, 0.4, { fontSize: 22, bold: true, color: i ? q.c : C.ink, align: 'center' });
    L.text(s, q.dims, px, y2 + 0.44, pw, 0.3, { align: 'center', wrap: false }); L.text(s, q.rd, px, y2 + 0.74, pw, 0.3, { fontSize: 16, align: 'center', wrap: false });
    L.rect(s, px, y3, pw, ih, { fill: C.white, line: q.c, lw: 1.25, text: q.out, wrap: false });
    const ly = y3 + ih + 0.06, lh = 0.3, py = ty + H - 0.38, sh = q.sym.length * 0.29, fy = ly + lh + 0.02, fh = py - 0.02 - sh - fy, k2 = q.eq.length;   // 特点、公式、符号说明、参数量
    L.text(s, q.src, x, ly, w, lh, { align: 'center', bold: true, color: i ? q.c : C.ink, wrap: false });
    q.eq.forEach((e, j) => L.formula(s, e, x + 0.1, k2 > 1 ? fy + j * 0.5 : fy, w - 0.2, k2 > 1 ? (j ? 0.36 : 0.52) : fh, { fontSize: i === 1 ? 18 : 20 }));
    L.text(s, [{ text: q.pl, options: {} }, { text: q.par, options: { bold: true } }], x, py, w, lh, { align: 'center', wrap: false });
    L.text(s, q.sym.flatMap((r, j) => r.map((e, z) => ({ text: e.text, options: { ...e.options, breakLine: j < q.sym.length - 1 && z === r.length - 1 } }))), x, py - 0.02 - sh, w, sh, { fontSize: 16, lineSpacingMultiple: 1.08, align: 'center', wrap: false });
  });
  L.conclude(s, '三种网络参数量相近，奖励与失效采样相同，差别在结构、输入与探索噪声');
};
