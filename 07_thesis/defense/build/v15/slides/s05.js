// 第 5 页：2.2 研究思路与内容（论文 1.3 节）。每列自上而下为 问题 → 工作 → 结果，上一列的结果引出下一列的问题
module.exports = function (pres, L) {
  const { C, G } = L;
  const s = L.slide({ nav: 1, title: '2.2 研究思路与内容' });
  const lw = 0.92, x0 = G.x + lw + 0.14, W = G.x + G.w - x0, gap = 0.5, cw = (W - 3 * gap) / 4, dn = 0.34;
  const h = [1.12, 1.5, 0], y = [G.y0 + 0.02]; h[2] = G.y1 - y[0] - h[0] - h[1] - 2 * dn; y.push(y[0] + h[0] + dn); y.push(y[1] + h[1] + dn);
  const br = (t) => t.map((q, i) => ({ text: q, options: { breakLine: i < t.length - 1 } }));
  [['存在的', '问题'], ['本文', '工作'], ['得到的', '结果']].forEach((t, i) => L.rect(s, G.x, y[i], lw, h[i], { fill: C.main, text: br(t), bold: true, color: C.white, name: '行名' }));
  [[['GRAM 面向 12 电机', '的四足机器人'], ['Go2-W', '平台适配'], ['可训练 16 电机', '的轮足机器人']],
    [['框架未考虑', '多个电机同时失效'], ['多电机', '失效建模'], ['可在失效条件下', '训练策略']],
    [['失效组合多，', '每种组合样本少'], ['腿间参数共享', '策略网络'], ['四条腿', '复用训练样本']],
    [['方法是否有效，', '结论是否稳定'], ['对比实验与', '鲁棒性验证'], ['成功率与训练效率', '的定量结论']]].forEach(([a, b, c], i) => {
    const x = x0 + i * (cw + gap), me = i === 2, col = me ? C.orange : C.main, mid = x + cw / 2;
    L.rect(s, x, y[0], cw, h[0], { fill: C.white, line: C.red, lw: 1.5, text: br(a), wrap: false, name: '问题' });
    L.rect(s, x, y[1], cw, h[1], { fill: col, name: '工作', wrap: false, text: [{ text: '工作 ' + (i + 1), options: { fontSize: 16, color: C.white, breakLine: true } }, ...b.map((t, j) => ({ text: t, options: { fontSize: 20, bold: true, color: C.white, breakLine: j < b.length - 1 } }))] });
    L.rect(s, x, y[2], cw, h[2], { fill: me ? C.orangePale : C.light, line: col, lw: 1.5, text: br(c), wrap: false, name: '结果' });
    [0, 1].forEach((k) => L.block(s, mid, y[k] + h[k] + dn / 2, { dir: 'down', len: 0.26, th: 0.36, color: col }));
    if (i < 3) { const xm = x + cw + gap / 2, yb = y[2] + h[2] / 2, yt = y[0] + h[0] / 2, o = { color: C.dark, w: 2.5 }; L.line(s, x + cw, yb, xm, yb, o); L.line(s, xm, yb, xm, yt, o); L.line(s, xm, yt, x + cw + gap - 0.02, yt, { ...o, head: true }); }
  });
  L.tag(s, '创新点', x0 + 2 * (cw + gap) + cw - 0.95, y[1] - 0.02, 0.95, 0.32, { fill: C.dark, fontSize: 16 });
  L.conclude(s, '以 GRAM 为基础，依次解决平台、失效建模与样本不足三个问题');
};
