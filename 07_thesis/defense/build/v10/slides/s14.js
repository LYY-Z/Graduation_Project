// 第 14 页：5 总结（论文 1.2 节，第 3–6 章）
module.exports = function (pres, L) {
  const { C, G } = L;
  const s = L.slide({ nav: 4, title: '5 总结', purpose: '归纳本文的创新点、研究方法、实验效果与不足' });
  const n = (t) => ({ text: t, options: { bold: true, color: C.orange } });
  const lines = (v) => v.flatMap((r, m) => { const q = (Array.isArray(r) ? r : [r]).map((e) => (typeof e === 'string' ? { text: e, options: {} } : e)); q[q.length - 1] = { ...q[q.length - 1], options: { ...q[q.length - 1].options, breakLine: m < v.length - 1 } }; return q; });
  const gp = 0.36, W = [3.85, 3.65, G.w - 7.5 - 2 * gp], X = [G.x, G.x + W[0] + gp, G.x + W[0] + W[1] + 2 * gp], hh = 0.44, vg = 0.14, LH = 0.5, h = (G.y1 - G.y0 - hh - 4 * vg - LH) / 3;
  ['创新点', '研究方法', '效果'].forEach((t, i) => L.tag(s, t, X[i], G.y0, W[i], hh, { fontSize: 20, fill: i === 2 ? C.orange : C.main }));
  [
    [['多电机失效建模与', '分层评测方法'], ['突发零力矩失效模型', '以行驶成功率为指标'], [['评测 ', n('817'), ' 个失效组合镜像类']]],
    [['观测对齐的腿间', '参数共享策略网络'], ['失效标志与观测同步重排', '四条腿共用同一腿网络'], [['行驶成功率高 ', n('8、10'), ' 个百分点'], ['对称网络需 ', n('3.4–3.9'), ' 倍迭代']]],
    [['训练评测系统与', '跨仿真器、在线检测验证'], ['Isaac Lab 训练', 'MuJoCo 与检测器验证'], [['两仿真器相差 ≤ ', n('1.3'), ' 个百分点'], ['检测闭环仍高 ', n('8、11'), ' 个百分点']]],
  ].forEach(([name, how, eff], i) => {
    const y = G.y0 + hh + vg + i * (h + vg), o = { fontSize: 20, lineSpacingMultiple: 1.15 };
    [0, 1, 2].forEach((j) => L.rect(s, X[j], y, W[j], h, { fill: j ? C.pale : C.light, name: '条目底' }));
    L.text(s, String(i + 1), X[0] + 0.12, y, 0.4, h, { fontSize: 30, bold: true, color: C.main });
    L.text(s, lines(name), X[0] + 0.58, y, W[0] - 0.6, h, { ...o, bold: true, color: C.dark });
    L.text(s, lines(how), X[1] + 0.2, y, W[1] - 0.22, h, o); L.text(s, lines(eff), X[2] + 0.2, y, W[2] - 0.22, h, o);
    [1, 2].forEach((j) => L.block(s, X[j] - gp / 2, y + h / 2, { len: 0.28, th: 0.34 }));
  });
  const ly = G.y1 - LH;
  L.tag(s, '研究不足', X[0], ly, 1.5, LH, { fill: C.gray, fontSize: 20 });
  L.rect(s, X[0] + 1.5, ly, G.w - 1.5, LH, { line: C.gray, name: '不足框' });
  L.text(s, '实验均在仿真环境中完成，未进行实机验证', X[0] + 1.7, ly, G.w - 1.8, LH, { fontSize: 20 });
  L.conclude(s, '训练 1 万次，共享网络在多电机失效下成功率高于对照网络，训练效率更高');
};
