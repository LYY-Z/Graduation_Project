// 第 16 页（备用 3）：长训练学习曲线与失效标志延迟（论文 5.4、5.6 节，图 5-3、图 5-5）。版式与第 14 页相同
module.exports = function (pres, L) {
  const { C, F, P } = L, G = L.GB;
  const s = L.slide({ nav: null, title: '长训练学习曲线与失效标志延迟的影响' });
  const y = 1.55, h = G.y1 - y; let x = G.x;
  [[7.2, '完整学习曲线', P.FIG9 + '/b_curve.png', '行驶成功率随训练迭代次数的变化', '开发集，失效 3 个电机；共享、对称、整机网络各 3、3、2 次训练均值', ['共享网络训练 1 万次迭代，', '与对称网络训练 2.35 万次迭代的水平相当']], [G.w - 7.4, '失效标志延迟', P.FIG9 + '/b_delay.png', '失效标志延迟下的行驶成功率', '开发集，失效 3 个电机；训练 1 万次；各 2 次均值', ['标志延迟 0–0.20 s 时，', '共享网络均高于对照网络']]].forEach(([w, t, f, alt, note, say]) => {
    const p = L.panel(s, { x, y, w, h, title: t }), pw = p.w - 0.2; L.pic(s, f, p.x + 0.1, p.y - 0.04, pw, alt);
    L.note(s, note, p.x - 0.1, p.y + 3.86, p.w + 0.2);
    L.text(s, say.map((q, i) => ({ text: q, options: { breakLine: !i } })), p.x, p.y + p.h - 0.62, p.w, 0.62, { bold: true, color: C.dark, align: 'center' });
    x += w + 0.2;
  });
};
