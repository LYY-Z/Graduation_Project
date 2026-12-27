// 第 15 页：5 总结（论文第 6 章）。自上而下：主要工作与结论、创新点、研究不足；不放研究目的行和结论带
module.exports = function (pres, L) {
  const { C, G } = L;
  const s = L.slide({ nav: 4, title: '5 总结' });
  const y0 = 1.56, y1 = G.bandY + G.bandH, gap = 0.18, lw = 1.5, hh = [2.44, 1.62, 1.08], tx = G.x + lw;
  const n = (t) => ({ text: t, options: { bold: true, color: C.orange } }), k = (t, e) => ({ text: t, options: { breakLine: !!e } });
  const Y = [y0, y0 + hh[0] + gap, y1 - hh[2]]; hh[1] = Y[2] - gap - Y[1];
  const block = (i, t, c, f) => { L.rect(s, G.x, Y[i], G.w, hh[i], { fill: f, line: c, lw: 1.25, name: '区块框' }); L.rect(s, G.x, Y[i], lw, hh[i], { fill: c, name: '区块页签' }); L.text(s, t.map((q, j) => ({ text: q, options: { breakLine: j < t.length - 1 } })), G.x, Y[i], lw, hh[i], { fontSize: 20, bold: true, color: C.white, align: 'center', lineSpacingMultiple: 1.1 }); };
  block(0, ['主要工作', '与结论'], C.main, C.white); block(1, ['创新点'], C.orange, C.white); block(2, ['研究不足'], C.gray, C.white);

  const rh = hh[0] / 3, nw = 1.6;
  [['评测方法', [k('建立多电机失效模型与分层评测方法，以行驶成功率评价失效后继续行驶的能力，', 1), k('评测 '), n('817'), k(' 个失效组合镜像类')]],
    ['策略网络', [k('设计观测对齐的腿间参数共享网络；失效 2、3 个电机时行驶成功率比对称网络高', 1), n('8、10'), k(' 个百分点；达到相同行驶成功率，对称网络约需 '), n('3.4–3.9'), k(' 倍训练迭代')]],
    ['系统与验证', [k('实现训练评测系统；更换评测集、仿真器与失效标志来源后，结论保持一致')]]].forEach(([t, v], i) => {
    const y = Y[0] + i * rh;
    if (i) L.rect(s, tx + 0.15, y, G.w - lw - 0.3, 0.01, { fill: C.rule, name: '分隔线' });
    L.text(s, t, tx + 0.22, y, nw, rh, { bold: true, color: C.main, fontSize: 20, wrap: false });
    L.text(s, v, tx + 0.22 + nw, y, G.w - lw - nw - 0.3, rh, { wrap: false, lineSpacingMultiple: 1.1 });
  });
  const LHT = 0.36, item = (i, list, gp) => { const u = list.reduce((a, q) => a + q.length, 0); let y = Y[i] + (hh[i] - u * LHT - (list.length - 1) * gp) / 2; list.forEach((q, j) => { L.text(s, ['①', '②'][j], tx + 0.22, y, 0.4, LHT, { bold: true, fontSize: 20, color: i === 1 ? C.orange : C.sub }); q.forEach((t, m) => L.text(s, t, tx + 0.66, y + m * LHT, G.w - lw - 0.75, LHT, { wrap: false })); y += q.length * LHT + gp; }); };
  item(1, [['将腿间参数共享用于轮足机器人多电机突发失效的容错控制，', '由同一腿网络应对 1–4 个电机的任意失效组合'], ['将失效标志与观测同步重排到各腿视角，并以前后换位和前后腿标志位处理前后腿差异']], 0.16);
  item(2, [['实验在 Isaac Lab 与 MuJoCo 的平地场景中完成，尚未进行实机验证'], ['失效模型仅考虑瞬时、完全的零力矩失效，未涵盖关节锁死和出力下降']], 0.12);
};
