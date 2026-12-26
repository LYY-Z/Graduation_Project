// 第 5 页：3.1 失效建模与评测方法
module.exports = function (pres, L) {
  const { C, F, G, D, M, R } = L;
  const s = L.slide({ nav: 2, title: '3.1 失效建模与评测方法', tag: '创新点 1' });
  const [a, b, c] = L.cols([3.62, 4.40, 3.573]);

  // ── 失效模型 ──
  const p = L.panel(s, { ...a, title: '失效模型' });
  // 同一回合失效前、后的仿真画面，红色为失效电机所带动的连杆（与论文图 5-9 同一回合）
  const aw = 0.36, vw = (p.w - aw) / 2, vh = vw * 630 / 750, vx = [p.x, p.x + vw + aw], ry = p.y + 0.3;
  ['失效前', '失效后'].forEach((t, i) => { L.text(s, t, vx[i], p.y - 0.05, vw, 0.3, { align: 'center', bold: true, color: i ? C.red : C.dark }); L.pic(s, i ? 'a_after.jpg' : 'a_before.jpg', vx[i], ry, vw, t + '的仿真画面'); L.rect(s, vx[i], ry, vw, vh, { line: i ? C.red : C.dark, lw: 1.5, name: '图框' }); });
  L.block(s, a.x + a.w / 2, ry + vh / 2, { len: 0.28, th: 0.3 });
  const ky = ry + vh + 0.08;
  L.rect(s, p.x + 0.16, ky + 0.05, 0.28, 0.2, { fill: C.red, name: '图例' });
  L.text(s, '失效电机：输出力矩突变为零', p.x + 0.54, ky, 2.7, 0.3, { fontSize: F.small });
  const fx = (y, h, t, rt, r, eq) => { L.rect(s, p.x, y, p.w, h, { fill: C.pale, name: '公式底' }); L.text(s, t, p.x + 0.12, y + 0.08, 1.3, 0.3, { bold: true, color: C.dark }); L.text(s, rt, p.x + 1.5, y + 0.08, 0.95, 0.3, { fontSize: F.small, align: 'right' }); L.formula(s, r, p.x + 2.45, y + 0.08, 0.8, 0.3, { fontSize: 16, align: 'center' }); L.formula(s, eq, p.x, y + 0.42, p.w, h - 0.48, { fontSize: 18 }); };
  const tj = M.sub('τ', 'j'), qd = M.sub(M.dot('q'), 'j'), fy = ky + 0.4, fh = (p.y + p.h - fy - 0.1) / 2;
  fx(fy, fh, '输出力矩', '失效时', [M.sub('κ', 'j'), M.t(' = 0')], [tj, M.t(' = '), M.sub(M.t('clip'), M.t('DC')), M.t('('), M.sub('κ', 'j'), M.t(' '), M.ss('τ', 'j', M.t('PD')), M.t(' ;  '), qd, M.t(')')]);
  fx(fy + fh + 0.1, fh, '被动阻力', '失效电机', [M.v('j'), M.t(' ∈ '), M.v('ℱ')], [M.ss('τ', 'j', M.t('pas')), M.t(' ≈ −'), M.v('η'), M.t(' '), qd, M.t(' − '), M.sub('τ', 'c'), M.t('\u2009sgn('), qd, M.t(')')]);

  // ── 组合空间与评测集 ──（数字：论文表 3-2）
  const q = L.panel(s, { ...b, title: '组合空间与评测集' }), T = D.combos;
  const cls = [8, 64, 280, 924], test = [0, 15, 79, 150], held = [0, 0, 51, 165], sum = (v) => v.reduce((m, n) => m + n, 0);
  if (sum(cls) !== T.classes_total || sum(test) !== T.test_total || sum(T.dev_per_k) !== T.dev_total || sum(held) !== 216) throw new Error('第 5 页表格与数据不符');
  L.table(s, [['失效数', '组合数', '镜像类', '开发集', '测试集', '留出集'], ...[0, 1, 2, 3].map((i) => [i + 1, T.per_k[i], cls[i], T.dev_per_k[i], test[i], held[i]]), ['合计', T.total, T.classes_total, T.dev_total, T.test_total, 216]],
    { x: q.x, y: q.y, w: q.w, colW: [0.7, 0.67, 0.67, 0.67, 0.67, 0.67].map((v) => v * q.w / 4.05), rowH: [0.36, 0.32, 0.32, 0.32, 0.32, 0.34], total: true });
  L.pic(s, 'split.png', q.x, q.y + 2.13, q.w, '镜像类在各评测集中的分布');

  // ── 评测流程与指标 ──
  const r = L.panel(s, { ...c, title: '评测流程与指标' });
  const x0 = r.x + 0.02, u = (r.w - 0.04) / 20, bar = r.y + 0.78, bh = 0.46, X = (t) => x0 + t * u;
  L.rect(s, X(0), bar, 5 * u, bh, { fill: C.light, line: C.dark, text: '健康', fontSize: F.small, wrap: false });
  L.rect(s, X(5), bar, u, bh, { line: C.gray, name: '调整' });
  L.rect(s, X(6), bar, 14 * u, bh, { fill: C.main3, line: C.dark, text: '速度检查窗口', fontSize: F.small });
  L.text(s, '失效发生', X(5) - 0.6, r.y - 0.03, 1.2, 0.28, { fontSize: F.small, bold: true, color: C.red, align: 'center' });
  L.line(s, X(5), r.y + 0.27, X(5), bar - 0.03, { color: C.red, w: 2, head: true });
  L.text(s, '调整 1 s', X(6.1), r.y + 0.36, 0.9, 0.28, { fontSize: F.small });
  L.line(s, X(5.5), bar + 0.2, X(6.0), r.y + 0.56, { color: C.sub, w: 1 });
  L.text(s, '直立检查', X(20) - 0.95, r.y - 0.03, 0.95, 0.28, { fontSize: F.small, bold: true, color: C.main, align: 'right' });
  L.line(s, X(20), r.y + 0.27, X(20), bar - 0.03, { color: C.main, w: 2, head: true });
  L.line(s, X(0), bar + 0.62, X(20), bar + 0.62, { color: C.dark, w: 1.5 });
  [0, 5, 10, 15, 20].forEach((t) => { L.line(s, X(t), bar + 0.56, X(t), bar + 0.68, { color: C.dark, w: 1.5 }); L.text(s, t === 20 ? '20 s' : String(t), t === 0 ? X(0) - 0.02 : t === 20 ? X(20) - 0.58 : X(t) - 0.3, bar + 0.7, 0.6, 0.26, { fontSize: F.small, align: t === 0 ? 'left' : t === 20 ? 'right' : 'center' }); });
  L.text(s, '单回合 20 s，共 1000 个控制步', r.x, bar + 1.0, r.w, 0.28, { fontSize: F.small, color: C.sub, align: 'center' });
  const my = bar + 1.4, avail = r.y + r.h - my - 0.1, h1 = avail * 0.4, h2 = avail - h1;
  const met = (y, h, name, sym, lines) => {
    L.rect(s, r.x, y, r.w, h, { fill: C.pale, name: '指标底' });
    L.text(s, [{ text: name + ' ', options: {} }, { text: sym, options: { italic: true, fontFace: 'Cambria' } }], r.x + 0.12, y + 0.08, r.w - 0.24, 0.32, { bold: true, color: C.dark });
    L.text(s, lines.map((t, i) => ({ ...t, options: { ...t.options, breakLine: i < lines.length - 1 } })), r.x + 0.12, y + 0.42, r.w - 0.2, h - 0.5);
  };
  met(my, h1, '存活率', 'S', [{ text: '全程保持直立', options: {} }]);
  met(my + h1 + 0.1, h2, '行驶成功率', 'D', [{ text: '保持直立，且失效后平均速度', options: {} }, { text: '不低于指令速度的一半', options: { bold: true, color: C.orange } }]);

  L.arrow(s, a, b); L.arrow(s, b, c);
  L.conclude(s, [L.num(String(T.total)), ' 种失效组合归并为 ', L.num(String(T.classes_total)), ' 个镜像类，并划分出互不重叠的开发集、测试集与留出集']);
};
