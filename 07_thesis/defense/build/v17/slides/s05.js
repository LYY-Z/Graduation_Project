// 第 5 页：2.2 研究思路与内容。三个递进的关键问题 → 解决思路 → 研究内容，与 3.2、3.3、3.4 节一一对应；底部为实验验证
module.exports = function (pres, L) {
  const { C, F, G } = L, n = (t, o) => ({ text: t, options: { ...o } });
  const s = L.slide({ nav: 1, title: '2.2 研究思路与内容' });
  const hw = 0.62, gp = 0.5, w = (G.w - hw - 0.16 - 2 * gp) / 3, X = [0, 1, 2].map((i) => G.x + hw + 0.16 + i * (w + gp)), hh = 0.46, g = 0.24, fh = 0.54, y0 = G.y0 + hh + 0.14, h = (G.y1 - fh - g - y0 - 2 * g) / 3;
  ['关键问题', '解决思路', '研究内容'].forEach((t, i) => L.tag(s, t, X[i], G.y0, w, hh, { fill: [C.red, C.gray, C.main][i], fontSize: 20 }));
  [[['电机突然失效时，', '策略如何及时调整动作？'], ['将电机失效视为环境变化，', '把失效信息输入策略'], ['多电机失效建模', '失效模型与失效标志'], C.main],
    [['失效组合共有 2516 种，', '一个策略如何高效学习？'], ['四条腿结构相同，', '同类失效的经验可以共用'], ['腿间参数共享', '用于多电机失效的容错控制'], C.orange],
    [['四条腿位置不同，', '如何共用同一个网络？'], ['将各腿的输入', '统一到自身视角'], ['观测对齐', '失效标志与观测同步重排'], C.orange]].forEach(([a, b, c, col], i) => {
    const y = y0 + i * (h + g), two = (t, o1, o2) => [n(t[0], { breakLine: true, ...o1 }), n(t[1], o2)];
    L.tag(s, String(i + 1), G.x, y, hw, h, { fill: C.dark, fontSize: 28 });
    L.rect(s, X[0], y, w, h, { fill: C.white, line: C.red, lw: 1.5, wrap: false, name: '问题', text: two(a) }); L.rect(s, X[1], y, w, h, { fill: C.rest, line: C.gray, lw: 1.25, wrap: false, name: '思路', text: two(b) });
    L.rect(s, X[2], y, w, h, { fill: col, wrap: false, color: C.white, name: '内容', text: two(c, { bold: true, fontSize: 22 }) });
    if (i) L.tag(s, '创新点 ' + i, X[2] + w - 1.05, y - 0.17, 1.05, 0.32, { fill: C.dark, fontSize: F.small, wrap: false });
    [0, 1].forEach((j) => L.block(s, X[j] + w + gp / 2, y + h / 2, { len: 0.36, th: 0.36, color: j ? col : C.gray }));
    L.block(s, G.x + hw / 2, y + h + g / 2, { dir: 'down', len: 0.2, th: 0.36, color: C.dark });
  });
  const y = G.y1 - fh; L.tag(s, '仿真验证', G.x, y, 1.5, fh, { fill: C.dark, fontSize: 20 }); L.rect(s, G.x + 1.5, y, G.w - 1.5, fh, { fill: C.pale, name: '验证底', wrap: false, text: [n('行驶成功率对比　→　训练效率与消融实验　→　鲁棒性验证', { bold: true, color: C.dark })] });
  L.conclude(s, '在 GRAM 基础上，依次解决失效适应、高效学习与网络共用三个问题');
};
