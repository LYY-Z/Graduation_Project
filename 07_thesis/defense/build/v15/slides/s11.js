// 第 11 页：4.1 实验设置（论文 3.3、3.4、4.3、5.1 节）。对比方法、评价指标、评测流程、评测集
module.exports = function (pres, L) {
  const { C, F, G, D, M, R } = L, T = D.combos;
  const s = L.slide({ nav: 3, title: '4.1 实验设置', tag: '工作 4' });
  if (T.total !== 2516 || T.classes_total !== 1276 || T.dev_total + T.test_total + 216 !== 817) throw new Error('类数不符');
  const n = (t, o) => ({ text: t, options: { ...o } }), B = (t, c, o) => n(t, { bold: true, color: c || C.dark, ...o });
  const hA = 2.62, hB = G.y1 - G.y0 - hA - G.vgap, wA = 7.2, xb = G.x + wA + G.gap, wB = G.x + G.w - xb, y2 = G.y0 + hA + G.vgap;
  const p = L.panel(s, { x: G.x, y: G.y0, w: wA, h: hA, title: '对比方法' }), th = p.h - 0.36;
  L.table(s, [['网络', '结构特点', '来源'], ...[['整机网络', '一个网络输出全部动作', 'GRAM 原结构', C.sub], ['对称网络', '原输入与左右镜像输入的输出取平均', '同 ReLimb', C.main], ['共享网络', '四条腿共用一个腿网络', '本文方法', C.orange]].map(([a, b, c, k]) => [{ text: a, options: { bold: true, color: k } }, b, { text: c, options: { bold: k === C.orange, color: k === C.orange ? C.orange : C.ink } }])], { x: p.x, y: p.y, w: p.w, colW: [1.4, 3.75, p.w - 5.15], rowH: Array(4).fill(th / 4), fontSize: F.small });
  L.text(s, '三者参数量均约 20 万，奖励函数与失效采样相同', p.x, p.y + p.h - 0.3, p.w, 0.32, { fontSize: F.small, bold: true, color: C.dark, align: 'center', wrap: false });

  const q = L.panel(s, { x: xb, y: G.y0, w: wB, h: hA, title: '评价指标' }), ac = (e) => ({ k: 'acc', c: '\u0304', e: [M.v(e)] }), m = M.t, h1 = 0.72, h2 = q.h - h1 - 0.12;
  L.rect(s, q.x, q.y, q.w, h1, { fill: C.pale, name: '指标底' }); L.rect(s, q.x, q.y + h1 + 0.12, q.w, h2, { fill: C.orangePale, name: '指标底' });
  L.text(s, [B('存活率', C.main, { breakLine: true }), n('全程机身等未触地，结束时直立', { fontSize: F.small })], q.x + 0.18, q.y, q.w - 0.2, h1, { wrap: false });
  const qy = q.y + h1 + 0.12; L.text(s, [B('行驶成功率', C.orange), n('（主要指标）', { fontSize: F.small })], q.x + 0.18, qy + 0.16, q.w - 0.2, 0.32, { wrap: false });
  L.text(s, '存活，且失效后平均速度不低于指令的一半', q.x + 0.18, qy + 0.58, q.w - 0.2, 0.3, { fontSize: F.small, wrap: false }); 

  const r = L.panel(s, { x: G.x, y: y2, w: wA, h: hB, title: '评测流程（每回合 20 s）' }), by = r.y + 0.52, bh = 0.5, w = [1.9, 1.0, r.w - 2.9]; let x = r.x;
  L.text(s, '1–4 个电机突然失效，失效标志同时给定', r.x + 0.55, r.y - 0.02, 4.6, 0.3, { bold: true, color: C.red, fontSize: F.small, wrap: false }); 
  [['正常行驶', C.light, C.ink], ['过渡', C.main3, C.ink], ['统计平均速度', C.main, C.white]].forEach(([t, f, c], i) => { L.rect(s, x, by, w[i], bh, { fill: f, line: C.dark, text: t, color: c, bold: i === 2, wrap: false, name: '时间条' }); x += w[i]; });
  L.block(s, r.x + w[0], by - 0.11, { dir: 'down', len: 0.2, th: 0.26, color: C.red });
  [['0', r.x, 'left'], ['5 s', r.x + w[0] - 0.5, 'center'], ['6 s', r.x + w[0] + w[1] - 0.5, 'center'], ['20 s', r.x + r.w - 1, 'right']].forEach(([t, tx, al], i) => L.text(s, t, tx, by + bh + 0.04, 1, 0.28, { fontSize: F.small, align: al, bold: i === 1, color: i === 1 ? C.red : C.ink }));

  const k = L.panel(s, { x: xb, y: y2, w: wB, h: hB, title: '评测集' });
  L.text(s, [n('2516', { bold: true, fontSize: 20, color: C.main }), n(' 种组合归并后抽取 '), n('817', { bold: true, fontSize: 20, color: C.main }), n(' 类')], k.x, k.y - 0.02, k.w, 0.42, { align: 'center', wrap: false });
  const g = 0.12, u = (k.w - 2 * g) / 3, sy = k.y + 0.52, sh = k.y + k.h - sy;
  [['开发集', 357, '方法比较'], ['测试集', 244, '确认评测'], ['留出集', 216, '确认评测']].forEach(([a, c, d], i) => L.rect(s, k.x + i * (u + g), sy, u, sh, { fill: C.white, line: C.main, name: '评测集', wrap: false, text: [B(a, C.main, { fontSize: F.small, breakLine: true }), n(c + ' 类', { fontSize: F.small, breakLine: true }), n(i === 2 ? '单独留出' : d, { fontSize: F.small })] }));
  L.conclude(s, '以行驶成功率为主要指标，比较三种策略网络的容错行驶能力');
};
