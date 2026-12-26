// 第 3 页：2 研究思路。左：失效组合数（论文 3.4 节、表 3-2）；右：四条腿共用一个腿网络（论文 4.1 节）
module.exports = function (pres, L) {
  const { C, G, D } = L;
  const s = L.slide({ nav: 1, title: '2 研究思路', claim: '四条腿结构相同，共用同一腿网络可使失效应对经验在各腿之间复用' });
  const N = [16, 120, 560, 1820];
  if (N.reduce((a, b) => a + b) !== 2516 || D.combos.total !== 2516) throw new Error('第 3 页组合数不符');
  const w = 5.2, xR = G.x + G.w - w, y0 = G.y0 + 0.08;
  const head = (t, x) => L.text(s, t, x, y0, w, 0.5, { fontSize: 24, bold: true, color: C.dark, align: 'center' });

  // ── 难点 ──
  head('问题难点：失效组合数多', G.x);
  const base = 5.75, H = 2.65, u = w / 4, bw = 0.86;
  N.forEach((n, i) => {
    const h = Math.max(H * n / 1820, 0.03), x = G.x + i * u;
    L.rect(s, x + (u - bw) / 2, base - h, bw, h, { fill: C.main, name: '组合数柱' });
    L.text(s, String(n), x, base - h - 0.42, u, 0.38, { fontSize: 20, bold: true, color: C.main, align: 'center' });
    L.text(s, i + 1 + ' 个', x, base + 0.06, u, 0.36, { fontSize: 20, align: 'center' });
  });
  L.line(s, G.x, base, G.x + w, base, { color: C.dark, w: 1.5 });
  L.text(s, '同时失效的电机数', G.x, base + 0.42, w, 0.34, { fontSize: 18, align: 'center' });
  L.text(s, '组合数 / 种', G.x, y0 + 0.5, 1.6, 0.34, { fontSize: 18 });
  L.text(s, '组合数越多，每种组合的训练回合数越少', G.x, 6.58, w, 0.36, { fontSize: 20, bold: true, color: C.dark, align: 'center' });   // 论文 3.2 节：k=1 每组合约 16000 回合，k=4 约 56 回合
  L.text(s, [{ text: '合计 ', options: { fontSize: 24, bold: true } }, { text: '2516', options: { fontSize: 54, bold: true } }, { text: ' 种', options: { fontSize: 28, bold: true } }], G.x + 0.1, 3.1, 3.6, 0.95, { color: C.dark });

  // ── 难点 → 思路 ──
  L.block(s, G.x + G.w / 2, 4.55, { len: 0.9, th: 0.62 });

  // ── 思路：四条相同的腿 → 一个腿网络 ──
  head('研究思路：腿间参数共享', xR);
  const ly = y0 + 0.78, lh = 1.85, lw = 1.13, g = (w - 4 * lw) / 3, ny = 5.45, nh = 1.05;
  ['左前', '右前', '左后', '右后'].forEach((t, i) => {
    const x = xR + i * (lw + g), c = x + lw / 2;
    L.rect(s, x, ly, lw, lh, { fill: C.white, line: C.main, lw: 1.5, name: '腿' });
    const a = [c - 0.16, ly + 0.24], k = [c + 0.2, ly + 0.62], e = [c - 0.12, ly + 1.02];                 // 髋、膝、轮心
    L.line(s, ...a, ...k, { color: C.dark, w: 5, name: '大腿' }); L.line(s, ...k, ...e, { color: C.dark, w: 5, name: '小腿' });
    [a, k].forEach((p) => L.oval(s, p[0] - 0.085, p[1] - 0.085, 0.17, 0.17, { fill: C.white, line: C.dark, lw: 2, name: '关节' }));
    L.oval(s, e[0] - 0.19, e[1] - 0.19, 0.38, 0.38, { fill: C.dark, name: '轮' }); L.oval(s, e[0] - 0.07, e[1] - 0.07, 0.14, 0.14, { fill: C.white, name: '轮毂' });
    L.text(s, t, x, ly + lh - 0.46, lw, 0.4, { fontSize: 20, bold: true, color: C.dark, align: 'center' });
    L.line(s, c, ly + lh + 0.06, c, ny - 0.05, { color: C.dark, w: 3, head: true });
  });
  L.rect(s, xR, ny, w, nh, { fill: C.orange, text: '同一腿网络', fontSize: 28, bold: true, color: C.white, name: '腿网络' });
};
