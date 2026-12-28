// 第 10 页：4.1 实验设计（论文 3.3、3.4、5.1 节）。在此介绍对照网络（紧接 4.2 使用）；指标、评测流程与四组实验
module.exports = function (pres, L) {
  const { C, F, G, D } = L, T = D.combos;
  const s = L.slide({ nav: 3, title: '4.1 实验设计' });
  if (T.total !== 2516 || T.classes_total !== 1276 || T.dev_total + T.test_total + 216 !== 817) throw new Error('类数不符');
  const n = (t, o) => ({ text: t, options: { ...o } }), B = (t, c, o) => n(t, { bold: true, color: c || C.dark, ...o }), le = (t) => ({ text: t, options: { align: 'left' } });
  const hA = 2.5, hB = G.y1 - G.y0 - hA - G.vgap, wA = 7.6, xb = G.x + wA + G.gap, wB = G.x + G.w - xb, y2 = G.y0 + hA + G.vgap;
  const p = L.panel(s, { x: G.x, y: G.y0, w: wA, h: hA, title: '对比方法' }), nm = (i) => ({ text: L.NET[i].name, options: { bold: true, color: i ? L.NET[i].color : C.sub, fontSize: F.body } });
  L.table(s, [['网络', '结构', '在实验中的作用'], [nm(0), le('一个网络控制全部电机'), le('GRAM 原有结构，作为基准')], [nm(1), le('整机网络加左右镜像平均'), le('已有方法，作为较强对照')], [nm(2), le('四条腿共用一个腿网络'), { text: '本文方法', options: { align: 'left', bold: true, color: C.orange } }]],
    { x: p.x, y: p.y, w: p.w, colW: [1.5, 2.8, p.w - 4.3], rowH: Array(4).fill((p.h - 0.4) / 4), fontSize: F.small });
  L.text(s, '三种网络参数量相近，训练迭代次数、奖励函数与失效采样相同', p.x, p.y + p.h - 0.3, p.w, 0.34, { fontSize: F.small, bold: true, color: C.dark, align: 'center', wrap: false });
  const q = L.panel(s, { x: xb, y: G.y0, w: wB, h: hA, title: '评价指标' }), h1 = 0.68, g1 = 0.1;
  L.rect(s, q.x, q.y, q.w, h1, { fill: C.pale, name: '指标底', wrap: false, text: [B('存活率', C.main, { breakLine: true }), n('失效后保持直立，未摔倒', { fontSize: F.small })] });
  L.rect(s, q.x, q.y + h1 + g1, q.w, q.h - h1 - g1, { fill: C.orangePale, name: '指标底', wrap: false, text: [B('行驶成功率（主要指标）', C.orange, { breakLine: true }), n('保持直立，且失效后平均速度', { fontSize: F.small, breakLine: true }), n('不低于指令的一半', { fontSize: F.small })] });
  const r = L.panel(s, { x: G.x, y: y2, w: wA, h: hB, title: '评测流程' }), by = r.y + 0.46, bh = 0.42, w = [1.9, 1.0, r.w - 2.9]; let x = r.x;
  L.text(s, '1–4 个电机突然失效', r.x + w[0] - 1.5, r.y - 0.08, 3, 0.3, { bold: true, color: C.red, fontSize: F.small, align: 'center', wrap: false });
  [['正常行驶', C.light, C.ink], ['过渡', C.main3, C.ink], ['统计平均速度', C.main, C.white]].forEach(([t, f, c], i) => { L.rect(s, x, by, w[i], bh, { fill: f, line: C.dark, text: t, color: c, bold: i === 2, wrap: false, name: '时间条' }); x += w[i]; });
  L.block(s, r.x + w[0], by - 0.1, { dir: 'down', len: 0.18, th: 0.26, color: C.red });
  [['0', r.x, 'left'], ['5 s', r.x + w[0] - 0.5, 'center'], ['6 s', r.x + w[0] + w[1] - 0.5, 'center'], ['20 s', r.x + r.w - 1, 'right']].forEach(([t, tx, al], i) => L.text(s, t, tx, by + bh + 0.02, 1, 0.28, { fontSize: F.small, align: al, bold: i === 1, color: i === 1 ? C.red : C.ink }));
  L.text(s, [B('失效组合：'), n('2516 种'), n('　→　左右镜像归并为 1276 类　→　抽取 '), B('817 类', C.main), n('评测')], r.x, r.y + r.h - 0.28, r.w, 0.34, { fontSize: F.small, align: 'center', wrap: false });
  const k = L.panel(s, { x: xb, y: y2, w: wB, h: hB, title: '四组实验' }), g = 0.12, u = (k.w - g) / 2, v = (k.h - g) / 2;
  [['总体对比', '效果是否更好'], ['训练效率', '学习是否更快'], ['消融实验', '设计是否有效'], ['鲁棒性验证', '结论是否稳定']].forEach(([a, c], i) => L.rect(s, k.x + (i % 2) * (u + g), k.y + Math.floor(i / 2) * (v + g), u, v, { fill: C.light, line: C.main, name: '实验', wrap: false, text: [B(a, C.main, { breakLine: true }), n(c, { fontSize: F.small })] }));
  L.conclude(s, ['在相同训练条件下，检验方法的', L.num('效果、效率、设计作用与稳定性')]);
};
