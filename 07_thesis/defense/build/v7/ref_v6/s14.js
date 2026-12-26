// 第 14 页：5.2 总结与展望（论文第 6 章）
module.exports = function (pres, L) {
  const { C, F, G, D, NET } = L;
  const s = L.slide({ nav: 4, title: '5.2 总结与展望' });
  const [up, dn] = L.rows([2.95, 2.2], { ...L.area(), h: 6.95 - G.y0 }, 0.25);
  const p = L.panel(s, { ...up, title: '主要结论' }), g = 0.4, w = (p.w - 2 * g) / 3, X = (i) => p.x + i * (w + g);
  [1, 2].forEach((i) => L.line(s, X(i) - g / 2, p.y + 0.02, X(i) - g / 2, p.y + p.h - 0.02, { color: C.rule, w: 1 }));
  const bars = (i, title, rows, note, lw, tail, max) => {
    const x = X(i), x0 = x + lw, full = w - lw - tail, y0 = p.y + 0.42, ch = p.h - 0.88, st = ch / rows.length, bh = Math.min(0.36, st * 0.86);
    L.text(s, title, x, p.y - 0.06, w, 0.36, { fontSize: 18, bold: true, color: C.dark });
    rows.forEach(([t, v, c, lab, inn], j) => { const y = y0 + j * st + (st - bh) / 2; if (t) L.text(s, t, x, inn ? y0 + j * st : y, lw, inn ? 2 * st : bh); L.rect(s, x0, y, v / max * full, bh, { fill: c, name: '数据条', ...(inn ? { text: inn, fontSize: 14, color: C.white } : {}) }); L.text(s, lab, x0 + v / max * full + 0.07, y, tail, bh, { bold: c === C.orange, fontSize: 16 }); });
    L.line(s, x0, y0, x0, y0 + ch, { color: C.ink, w: 1 });
    L.text(s, note, x, p.y + p.h - 0.34, w, 0.34);
  };
  const m = D.main.mean, k = (n, q) => [Number(L.pct(m[n][q])), L.pct(m[n][q])], o = (t) => ({ text: t, options: { bold: true, color: C.orange } });
  bars(0, '多电机失效下成功率更高', [2, 3].flatMap((q) => [['sym', C.main], ['leg', C.orange]].map(([n, c]) => [n === 'sym' ? `失效 ${q} 个` : '', k(n, q)[0], c, k(n, q)[1] + '%', n === 'sym' ? '对称网络' : '共享网络'])), [{ text: '较对称网络 ' }, o('+8、+10'), { text: ' 个百分点' }], 1.05, 0.75, 85);
  bars(1, '训练效率更高', [['共享网络', 1, C.orange, '1 万次'], ['对称网络', 2.35, C.main, '2.35 万次']], [{ text: '同等成功率，对称网络需 ' }, o('3.4–3.9'), { text: ' 倍' }], 1.0, 1.05, 2.35);
  bars(2, '更换验证条件后仍领先', [['测试集', 13, C.orange, '+13'], ['MuJoCo', 9, C.orange, '+9'], ['检测器闭环', 11, C.orange, '+11']], '失效 3 个电机时的提升（百分点）', 1.2, 0.6, 13);

  const [a, b] = L.cols([4.6, 7.413], dn);
  const q = L.panel(s, { ...a, title: '研究不足' }), r = L.panel(s, { ...b, title: '研究展望' });
  const h = (q.h - 0.12) / 2, y = (i) => q.y + i * (h + 0.12), hw = (r.w - 0.14) / 2;
  const box = (x, i, wd, t, sub) => { L.rect(s, x, y(i), wd, h, { fill: C.pale, name: '条目底' }); L.rect(s, x, y(i), 0.06, h, { fill: C.main, name: '条目边' }); L.text(s, [{ text: t, options: { bold: true, color: C.dark, breakLine: true } }, { text: sub }], x + 0.18, y(i), wd - 0.2, h); };
  box(q.x, 0, q.w, '仿真平地场景', '实机验证有待开展'); box(q.x, 1, q.w, '失效 4 个电机', '行驶成功率仍有提升空间');
  box(r.x, 0, hw, '实机验证', '标定阻力，典型组合实测'); box(r.x + hw + 0.14, 0, hw, '检测与控制结合', '检测器输出参与训练');
  box(r.x, 1, hw, '训练方法改进', '借鉴多任务强化学习'); box(r.x + hw + 0.14, 1, hw, '故障类型扩展', '关节锁死、出力下降');
  [0, 1].forEach((i) => L.block(s, (a.x + a.w + b.x) / 2, y(i) + h / 2));
};
