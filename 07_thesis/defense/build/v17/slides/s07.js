// 第 7 页：3.2 多电机失效建模（论文 3.1、3.2 节，式 3-1）。左：失效怎样发生；右：策略怎样得知
module.exports = function (pres, L) {
  const { C, F, G, M } = L, m = M.t;
  const s = L.slide({ nav: 2, title: '3.2 多电机失效建模', tag: '研究内容 1' });
  const mi = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), n = (t, o) => ({ text: t, options: { ...o } }), sb = (t) => mi(t, { subscript: true });
  const [a, b] = L.cols([1, 1], undefined, 0.7);
  const p = L.panel(s, { ...a, title: '失效模型：电机力矩突变为零' }), gx = p.x + 0.1, gw = p.w - 0.3, tf = gx + gw * 0.5, yb = p.y + 1.95, yT = p.y + 0.55;
  L.line(s, gx, yb, gx + gw, yb, { head: true }); L.line(s, gx, yb, gx, p.y + 0.08, { head: true }); L.text(s, '力矩', gx + 0.12, p.y, 0.8, 0.3, { fontSize: F.small }); L.text(s, '时间', gx + gw - 0.45, yb + 0.06, 0.6, 0.3, { fontSize: F.small, wrap: false });
  const pts = [0.2, -0.1, 0.25, -0.05, 0.18, 0.02, 0.2], px = (i) => gx + (tf - gx) * i / 6, py = (i) => yT + 0.35 - pts[i] * 1.5;
  for (let i = 0; i < 6; i++) L.line(s, px(i), py(i), px(i + 1), py(i + 1), { color: C.main, w: 3, name: '正常力矩' });
  L.line(s, tf, py(6), tf, yb, { color: C.red, w: 3, name: '突变' }); L.line(s, tf, yb, gx + gw - 0.25, yb, { color: C.red, w: 5, name: '零力矩' });
  L.text(s, '失效时刻', tf - 0.5, yb + 0.06, 1, 0.3, { fontSize: F.small, bold: true, color: C.red, align: 'center', wrap: false }); L.text(s, '不再输出力矩', tf + 0.35, yb - 0.45, 1.6, 0.3, { fontSize: F.small, bold: true, color: C.red, wrap: false });
  const fy = p.y + 2.45, fh = 1.0; L.rect(s, p.x, fy, p.w, fh, { fill: C.pale, name: '公式底' });
  L.formula(s, [M.sub('τ', 'j'), m(' = '), M.sub('κ', 'j'), M.ss('τ', 'j', m('PD'))], p.x + 0.05, fy, 2.0, fh, { fontSize: 24 });
  L.text(s, [mi('κ'), sb('j'), n('：第 '), mi('j'), n(' 个电机的强度系数', { breakLine: true }), n('正常约为 1，'), n('失效为 0', { bold: true, color: C.red })], p.x + 2.2, fy, p.w - 2.2, fh, { wrap: false });
  const ry = fy + fh + 0.12; L.rect(s, p.x, ry, p.w, p.y + p.h - ry, { fill: C.pale, name: '注入底', wrap: false, text: [n('训练时随机设置', { bold: true, color: C.main }), n('失效个数、电机与时刻')] });
  L.arrow(s, a, b);

  const q = L.panel(s, { ...b, title: '失效标志：告知策略哪个电机失效' }), LEG = ['左前', '右前', '左后', '右后'], TY = ['髋', '大腿', '小腿', '轮'], c = 0.5, lab = 0.62, gW = 4 * c, gy = q.y + 0.72, x1 = q.x + lab, x2 = q.x + q.w - gW, bad = [[2, 0], [3, 3]];
  [[x1, '失效前：全部为 0', C.dark, []], [x2, '失效后：对应位置为 1', C.red, bad]].forEach(([x, t, col, f], k) => {
    L.text(s, t, x - 0.35, q.y - 0.02, gW + (k ? 0.35 : 0.7), 0.32, { bold: true, color: col, fontSize: F.small, align: k ? 'right' : 'center', wrap: false });
    LEG.forEach((g, j) => L.text(s, g, x + j * c, gy - 0.34, c, 0.3, { fontSize: F.small, align: 'center', wrap: false }));
    TY.forEach((g, i) => { if (!k) L.text(s, g, q.x, gy + i * c, lab - 0.08, c, { fontSize: F.small, align: 'right', wrap: false }); LEG.forEach((_, j) => { const on = f.some(([r, l]) => r === i && l === j); L.rect(s, x + j * c, gy + i * c, c, c, { fill: on ? C.red : C.white, line: C.gray, lw: 1, text: on ? '1' : '0', bold: on, color: on ? C.white : C.sub, name: '标志' }); }); });
  });
  L.block(s, (x1 + gW + x2) / 2, gy + 2 * c, { len: Math.min(0.5, x2 - x1 - gW - 0.12), th: 0.44, color: C.red });
  L.text(s, '示例：左前小腿电机与右后轮电机失效', q.x, gy + 4 * c + 0.08, q.w, 0.32, { fontSize: F.small, align: 'center', wrap: false });
  const cy = gy + 4 * c + 0.54, chh = q.y + q.h - cy, g = 0.34, u = (q.w - 2 * g) / 3;
  [['失效标志', '给定或在线检测'], ['环境参数', '随之变化'], ['策略网络', '调整动作']].forEach(([t, d], i) => { const x = q.x + i * (u + g), last = i === 2; L.rect(s, x, cy, u, chh, { fill: last ? C.main : C.light, line: C.main, lw: 1.5, wrap: false, name: '流程', color: last ? C.white : C.ink, text: [n(t, { bold: true, breakLine: true }), n(d, { fontSize: F.small })] }); if (i < 2) L.block(s, x + u + g / 2, cy + chh / 2, { len: 0.26, th: 0.32 }); });
  L.conclude(s, '以失效标志作为环境参数，使策略在电机失效后及时调整动作');
};
