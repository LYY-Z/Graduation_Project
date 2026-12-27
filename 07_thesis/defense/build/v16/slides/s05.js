// 第 5 页：2.2 研究思路。三行：GRAM 的现状 → 用于本课题的问题 → 本文的改进（论文 2.4、3.1、4.1、4.7 节）
module.exports = function (pres, L) {
  const { C, F, G } = L, n = (t, o) => ({ text: t, options: { ...o } });
  const s = L.slide({ nav: 1, title: '2.2 研究思路：从 GRAM 到本文方法' });
  const hw = 1.35, gp = 0.5, w = (G.w - hw - 0.2 - 2 * gp) / 3, X = [0, 1, 2].map((i) => G.x + hw + 0.2 + i * (w + gp)), hh = 0.46, g = 0.26, y0 = G.y0 + hh + 0.14, h = (G.y1 - y0 - 2 * g) / 3;
  ['GRAM 的做法', '用于本课题的问题', '本文的改进'].forEach((t, i) => L.tag(s, t, X[i], G.y0, w, hh, { fill: [C.gray, C.red, C.main][i], fontSize: 20 }));
  [['机器人', ['面向四足 Go2', '12 个腿关节电机'], ['Go2-W 为轮足', '共 16 个电机'], ['平台适配', '扩展动作、观测与环境参数'], C.main],
    ['失效', ['电机强度仅作', '0.8–1.2 倍的变化'], ['未包含', '电机力矩完全丧失'], ['多电机失效建模', '失效标志直接输入策略'], C.main],
    ['网络', ['一个整机网络', '控制全部电机'], ['失效组合多达 2516 种', '每种组合的样本少'], ['腿间参数共享 + 观测对齐', '四条腿共用一个网络'], C.orange]].forEach(([k, a, b, c, col], i) => {
    const y = y0 + i * (h + g), two = (t, o1, o2) => [n(t[0], { breakLine: true, ...o1 }), n(t[1], o2)];
    L.tag(s, k, G.x, y, hw, h, { fill: C.dark, fontSize: 20 });
    L.rect(s, X[0], y, w, h, { fill: C.rest, line: C.gray, lw: 1.25, wrap: false, name: '现状', text: two(a) }); L.rect(s, X[1], y, w, h, { fill: C.white, line: C.red, lw: 1.5, wrap: false, name: '问题', text: two(b) });
    L.rect(s, X[2], y, w, h, { fill: col, wrap: false, color: C.white, name: '改进', text: two(c, { bold: true, fontSize: 20 }) });
    if (i === 2) L.tag(s, '创新点', X[2] + w - 1.0, y - 0.2, 1.0, 0.32, { fill: C.dark, fontSize: F.small });
    [0, 1].forEach((j) => L.block(s, X[j] + w + gp / 2, y + h / 2, { len: 0.36, th: 0.36, color: j ? col : C.gray }));
    if (i < 2) L.block(s, G.x + hw / 2, y + h + g / 2, { dir: 'down', len: 0.22, th: 0.4, color: C.dark });
  });
  L.conclude(s, '保留 GRAM 的条件输入方式，改进失效表示与策略网络结构');
};
