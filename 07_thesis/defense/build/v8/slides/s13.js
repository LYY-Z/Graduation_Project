// 第 13 页：5 总结与展望（论文第 6 章）
module.exports = function (pres, L) {
  const { C, G, D } = L;
  const s = L.slide({ nav: 4, title: '5 总结与展望', claim: '多电机失效下，共享网络训练 1 万次迭代的行驶成功率高于对照网络，训练效率更高' });
  const vs = D.relative.vs_sym, H = [0.92, 1.34, 0.92], Y = [0, 1.1, 2.62], y0 = G.y0 + 0.05, nw = 0.98, xv = 8.2;
  [['多电机失效建模与分层评测方法', '', String(D.combos.total), ' 种失效组合'],
    ['观测对齐的腿间参数共享网络', '行驶成功率 ', L.pp(vs.k2.diff) + '、' + L.pp(vs.k3.diff), ' 个百分点', '（失效 2、3 个，较对称网络）', '对称网络约需 ', '3.4–3.9', ' 倍迭代'],
    ['训练评测系统与跨仿真器、在线检测验证', '', '2', ' 个仿真器结论一致']].forEach(([t, a, n, u, q, a2, n2, u2], i) => {
    const y = y0 + Y[i], h = H[i], c = i === 1 ? C.orange : C.dark;
    L.rect(s, G.x, y, G.w, h, { fill: C.pale, name: '行底' });
    L.rect(s, G.x, y, nw, h, { fill: C.main, color: C.white, bold: true, fontSize: 32, text: String(i + 1), name: '序号' });
    L.text(s, t, G.x + nw + 0.35, y, xv - G.x - nw - 0.45, h, { fontSize: 24, bold: true, color: C.dark });
    L.text(s, [...(a ? [{ text: a, options: { fontSize: 20, color: C.ink } }] : []), { text: n, options: { fontSize: i === 1 ? 24 : 28, bold: true, color: c } }, { text: u, options: { fontSize: 20, color: C.ink, breakLine: !!q } }, ...(q ? [{ text: q, options: { fontSize: 20, color: C.ink, breakLine: true } }, { text: a2, options: { fontSize: 20, color: C.ink } }, { text: n2, options: { fontSize: 24, bold: true, color: c } }, { text: u2, options: { fontSize: 20, color: C.ink } }] : [])], xv, y, G.x + G.w - xv - 0.2, h);
  });
  const y = y0 + 3.86, tx = G.x + nw + 0.35;
  L.rect(s, G.x, y, nw, 0.62, { fill: C.gray, color: C.white, bold: true, fontSize: 20, text: '展望', name: '展望' });
  L.text(s, '仿真', tx, y, 0.8, 0.62, { fontSize: 24, color: C.sub });
  L.block(s, tx + 1.2, y + 0.31, { len: 0.6, th: 0.4, color: C.gray });
  L.text(s, '实机验证', tx + 1.75, y, 2.4, 0.62, { fontSize: 24, bold: true, color: C.dark });
};
