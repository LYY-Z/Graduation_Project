// 第 12 页：5 创新点与总结（论文 1.2 节，第 3、4、6 章）
module.exports = function (pres, L) {
  const { C, F, G, D } = L;
  const s = L.slide({ nav: 4, title: '5 创新点与总结', purpose: '归纳本文的创新点、实现方法与实验效果，并提出后续研究方向' });
  const n = (t) => ({ text: t, options: { bold: true, color: C.orange } }), d = (t) => ({ text: t, options: { bold: true, color: C.dark } });
  const lines = (v) => v.flatMap((r, m) => { const q = (Array.isArray(r) ? r : [r]).map((e) => (typeof e === 'string' ? { text: e, options: {} } : e)); q[q.length - 1] = { ...q[q.length - 1], options: { ...q[q.length - 1].options, breakLine: m < v.length - 1 } }; return q; });
  const X = [G.x, 4.06, 8.66], W = [3.46, 4.3, G.x + G.w - 8.66], y0 = G.y0, hh = 0.36;
  ['创新点', '研究方法', '效果'].forEach((t, i) => L.tag(s, t, X[i], y0, W[i], hh, { fontSize: 18 }));
  const rows = [
    [1.08, ['多电机失效建模与', '分层评测方法'], ['建立突发零力矩失效与被动阻力模型', '按失效电机数分层抽取评测类', '以行驶成功率为主要指标评测'], [['训练覆盖 ', d(String(D.combos.total)), ' 种失效组合'], ['评测 ', d('817'), ' 个镜像类']]],
    [1.3, ['观测对齐的腿间', '参数共享策略网络'], ['失效标志与观测同步重排到各腿视角', '以前后换位和标志位处理前后不对称', '四条腿共用同一腿网络'], ['失效 2、3 个电机时，行驶成功率', ['比对称网络高 ', n('8、10'), ' 个百分点'], '达到共享网络 5000 次的水平，', ['对称网络约需 ', n('3.4–3.9'), ' 倍迭代']]],
    [0.82, ['训练评测系统与', '跨仿真器、在线检测验证'], ['Isaac Lab 训练评测，MuJoCo 验证', '由序贯检测器在线给出失效标志'], [['两仿真器相差 ≤ ', d('1.3'), ' 个百分点'], ['检测器闭环仍高 ', d('8、11'), ' 个百分点']]],
  ];
  let y = y0 + hh + 0.08;
  rows.forEach(([h, name, how, eff], i) => {
    [0, 1, 2].forEach((j) => L.rect(s, X[j], y, W[j], h, { fill: j ? C.pale : C.light, name: '条目底' }));
    L.text(s, String(i + 1), X[0] + 0.14, y, 0.4, h, { fontSize: 28, bold: true, color: C.main });
    L.text(s, lines(name), X[0] + 0.6, y, W[0] - 0.62, h, { bold: true, color: C.dark });
    L.text(s, lines(how), X[1] + 0.12, y, W[1] - 0.13, h); L.text(s, lines(eff), X[2] + 0.14, y, W[2] - 0.15, h);
    L.block(s, (X[1] + W[1] + X[2]) / 2, y + h / 2, { len: 0.27, th: 0.32 });
    y += h + 0.1;
  });
  // 不足与展望（论文第 6 章）
  y += 0.06; const h = G.y1 - y, w = 4.7, x0 = G.x + 1.6;
  L.tag(s, '不足与展望', G.x, y, 1.5, h, { fill: C.gray, fontSize: 18 });
  [['仿真平地场景', '实机验证'], ['主要实验中标志直接给定', '检测与控制的结合']].forEach(([a, b], i) => {
    const x = x0 + i * (w + 0.193), wa = i ? 2.95 : 2.35, ww = i ? G.x + G.w - x : w;
    L.rect(s, x, y, ww, h, { line: C.gray, name: '不足与展望' }); L.text(s, a, x, y, wa, h, { align: 'center' }); L.block(s, x + wa + 0.17, y + h / 2, { len: 0.3, th: 0.28, color: C.gray }); L.text(s, b, x + wa + 0.36, y, ww - wa - 0.36, h, { align: 'center', bold: true, color: C.dark });
  });
  L.conclude(s, '训练 1 万次迭代，共享网络在多电机失效下的行驶成功率高于对照网络，训练效率更高');
};
