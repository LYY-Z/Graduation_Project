// 第 16 页：5 总结（论文第 6 章）。自上而下：主要工作与结论、创新点、研究不足；不放结论带
module.exports = function (pres, L) {
  const { C, G } = L;
  const s = L.slide({ nav: 4, title: '5 总结' });
  const y0 = G.y0, y1 = G.bandY + G.bandH, lw = 1.6, tx = G.x + lw + 0.3, tr = G.x + G.w - 0.2, u = (y1 - y0 - 2 * G.vgap) / 7.6, W0 = [1.4, 1.9, 0.8];
  const hh = [4 * u, 1.8 * u, 1.8 * u], Y = [y0, y0 + hh[0] + G.vgap, y1 - hh[2]];
  const n = (t) => ({ text: t, options: { bold: true, color: C.orange } }), k = (t) => ({ text: t, options: {} }), k2 = (t, b) => ({ text: t, options: { breakLine: !!b } });
  [[['主要工作', '与结论'], C.main], [['创新点'], C.orange], [['研究不足'], C.gray]].forEach(([t, c], i) => { L.rect(s, G.x, Y[i], G.w, hh[i], { fill: C.white, line: c, lw: 1.25, name: '区块框' }); L.rect(s, G.x, Y[i], lw, hh[i], { fill: c, name: '区块页签' }); L.text(s, t.map((q, j) => ({ text: q, options: { breakLine: j < t.length - 1 } })), G.x, Y[i], lw, hh[i], { fontSize: 20, bold: true, color: C.white, align: 'center', lineSpacingMultiple: 1.1 }); });
  // 第一区块首行两行文字，行高较大；行间以细线分隔
  const list = (i, kw, items) => { const m = 0.1, wt = i ? [1, 1] : W0, U = (hh[i] - 2 * m) / wt.reduce((a, b) => a + b); let y0 = Y[i] + m; items.forEach(([t, v], j) => { const y = y0, rh = wt[j] * U; y0 += rh; if (j) L.rect(s, tx - 0.1, y, tr - tx + 0.1, 0.01, { fill: C.rule, name: '分隔线' }); L.text(s, t, tx, y, kw, rh, { bold: true, fontSize: 20, color: [C.main, C.orange, C.sub][i], wrap: false }); L.text(s, v, tx + kw, y, tr - tx - kw, rh, { wrap: false }); }); };
  list(0, 1.7, [[[k2('平台适配与', true), k2('失效建模')], [k2('将 GRAM 框架移植到 Go2-W，建立多电机失效模型与行驶成功率评测方法，', true), k('评测 '), n('817'), k(' 个失效组合镜像类')]],
    ['策略网络', [k2('观测对齐的腿间参数共享网络：', true), k('失效 2、3 个电机时，行驶成功率比对称网络高 '), n('8、10'), k2(' 个百分点；', true), k('达到其 5000 次迭代水平，对称网络约需 '), n('3.4–3.9'), k(' 倍迭代')]],
    ['鲁棒性验证', [k('更换评测集、仿真器与失效标志来源，结论一致')]]]);
  list(1, 0.5, [['①', [k('将腿间参数共享用于轮足机器人多电机突发失效的容错控制')]], ['②', [k('失效标志与观测同步重排，并以前后换位和前后腿标志位处理前后腿差异')]]]);
  list(2, 0.5, [['①', [k('实验在仿真平地场景中完成，尚未进行实机验证')]], ['②', [k('失效模型仅考虑完全零力矩失效，未涵盖关节锁死和出力下降')]]]);
};
