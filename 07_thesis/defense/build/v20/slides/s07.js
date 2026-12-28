// 第 7 页：3.2 平台适配与失效建模（论文 3.1、3.2、4.6.2、4.7 节，式 3-1）。左：框架怎样改到 Go2-W；中：失效怎样发生；右：策略怎样得知
module.exports = function (pres, L) {
  const { C, F, G, M } = L, m = M.t;
  const s = L.slide({ nav: 2, title: '3.2 平台适配与失效建模', tag: '研究内容 1、2' });
  const mi = (t, o) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math', ...o } }), n = (t, o) => ({ text: t, options: { ...o } }), sb = (t) => mi(t, { subscript: true });
  const [a, b, c] = L.cols([1.06, 1, 1], undefined, 0.34);
  // ── 平台适配 ──
  const r = L.panel(s, { ...a, title: '平台适配：Go2 → Go2-W' }), le = (t) => ({ text: t, options: { align: 'left' } }), b1 = (t) => ({ text: t, options: { bold: true, color: C.dark } });
  L.table(s, [['组成', '调整内容'], [b1('电机'), le('12 个增至 16 个')], [b1('动作'), le('增加 4 个轮目标转速')], [b1('观测'), le('增加轮速，去除轮转角')], [b1('环境参数'), le('26 维增至 30 维')], [b1('奖励函数'), le('按轮足特点调整 4 项')]],
    { x: r.x, y: r.y, w: r.w, colW: [1.2, r.w - 1.2], rowH: [0.5, ...Array(5).fill((r.h - 0.5) / 5)], fontSize: F.body });
  // ── 失效模型 ──
  const p = L.panel(s, { ...b, title: '失效模型：力矩突变为零' }), gx = p.x + 0.08, gw = p.w - 0.16, tf = gx + gw * 0.5, yb = p.y + 1.75, yT = p.y + 0.5;
  L.line(s, gx, yb, gx + gw, yb, { head: true }); L.line(s, gx, yb, gx, p.y + 0.06, { head: true }); L.text(s, '力矩', gx + 0.12, p.y - 0.02, 0.8, 0.3, { fontSize: F.small }); L.text(s, '时间', gx + gw - 0.5, yb + 0.05, 0.5, 0.3, { fontSize: F.small, align: 'right', wrap: false });
  const pts = [0.2, -0.1, 0.25, -0.05, 0.18, 0.02, 0.2], px = (i) => gx + (tf - gx) * i / 6, py = (i) => yT + 0.35 - pts[i] * 1.4;
  for (let i = 0; i < 6; i++) L.line(s, px(i), py(i), px(i + 1), py(i + 1), { color: C.main, w: 3, name: '正常力矩' });
  L.line(s, tf, py(6), tf, yb, { color: C.red, w: 3, name: '突变' }); L.line(s, tf, yb, gx + gw - 0.2, yb, { color: C.red, w: 5, name: '零力矩' });
  L.text(s, '失效时刻', tf - 0.5, yb + 0.05, 1, 0.3, { fontSize: F.small, bold: true, color: C.red, align: 'center', wrap: false }); L.text(s, '不再输出力矩', tf + 0.14, yb - 0.42, 1.5, 0.3, { fontSize: F.small, bold: true, color: C.red, wrap: false });
  const fy = p.y + 2.2, fh = 1.22; L.rect(s, p.x, fy, p.w, fh, { fill: C.pale, name: '公式底' });
  L.formula(s, [M.sub('τ', 'j'), m(' = '), M.sub('κ', 'j'), M.ss('τ', 'j', m('PD'))], p.x, fy + 0.06, p.w, 0.5, { fontSize: 24 });
  L.text(s, [n('强度 '), mi('κ'), sb('j'), n('：正常约为 1，'), n('失效为 0', { bold: true, color: C.red })], p.x, fy + 0.62, p.w, 0.46, { fontSize: F.small, align: 'center', wrap: false });
  const ry = fy + fh + 0.12; L.rect(s, p.x, ry, p.w, p.y + p.h - ry, { fill: C.pale, name: '注入底', wrap: false, text: [n('训练时随机注入', { bold: true, color: C.main, breakLine: true }), n('失效个数、电机与时刻')] });
  // ── 失效标志 ──
  const q = L.panel(s, { ...c, title: '失效标志：指示失效电机' }), LEG = ['左前', '右前', '左后', '右后'], TY = ['髋', '大腿', '小腿', '轮'], u = 0.68, hc = 0.5, lab = q.w - 4 * u, x1 = q.x + lab, gy = q.y + 0.32, bad = [[2, 0], [3, 3]];
  LEG.forEach((g, j) => L.text(s, g, x1 + j * u, gy - 0.34, u, 0.3, { fontSize: F.small, align: 'center', wrap: false }));
  TY.forEach((g, i) => { L.text(s, g, q.x, gy + i * hc, lab - 0.1, hc, { fontSize: F.small, align: 'right', wrap: false }); LEG.forEach((_, j) => { const on = bad.some(([k, l]) => k === i && l === j); L.rect(s, x1 + j * u, gy + i * hc, u, hc, { fill: on ? C.red : C.white, line: C.gray, lw: 1, text: on ? '1' : '0', bold: on, color: on ? C.white : C.sub, name: '标志' }); }); });
  L.text(s, '示例：左前小腿与右后轮电机失效', q.x, gy + 4 * hc + 0.06, q.w, 0.32, { fontSize: F.small, align: 'center', wrap: false });
  const cy = gy + 4 * hc + 0.48, ch = q.y + q.h - cy, g = 0.12, hh = (ch - g) / 2;
  [['来源', '直接给定或在线检测', C.light], ['作用', '作为环境参数输入策略', C.light]].forEach(([t, d], i) => { const y = cy + i * (hh + g); L.tag(s, t, q.x, y, 0.8, hh, { fill: C.main }); L.rect(s, q.x + 0.8, y, q.w - 0.8, hh, { fill: C.pale, name: '说明', wrap: false, text: d }); });
  L.conclude(s, ['在 16 电机平台上模拟突然失效，并使策略', L.num('及时获知失效位置')]);
};
