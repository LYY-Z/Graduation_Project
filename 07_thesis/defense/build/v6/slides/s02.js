// 第 2 页：目录
module.exports = function (pres, L) {
  const { C, G, P } = L;
  const s = L.coverSlide(), bw = 4.5, ih = bw * 877 / 1400;
  L.rect(s, 0, 0, bw, G.H, { fill: C.main, name: '目录色块' });
  s.addText('目录', { placeholder: 'title', x: 0.8, y: 2.2, w: 3.2, h: 0.9 });
  L.text(s, 'CONTENTS', 0.8, 3.08, 3.2, 0.5, { fontSize: 24, color: C.white, charSpacing: 3 });
  L.rect(s, 0.8, 3.72, 0.9, 0.05, { fill: C.white, name: '短线' });
  L.pic(s, 'a_robot.jpg', 0, G.H - ih, bw, 'Go2-W 轮足机器人');
  const x = 5.3, r = G.W - 0.8, y0 = 1.55, h = 1.06;
  L.pic(s, P.LOGO, r - 2.6, 0.5, 2.6, '深圳技术大学校徽');
  [['研究背景与意义', '应用背景、研究问题、研究现状'], ['研究内容与技术路线', '四项研究内容与对应成果'], ['研究方法', '失效建模与评测、三种网络、观测对齐'], ['实验结果与分析', '总体性能、训练效率、消融与鲁棒性'], ['总结与展望', '创新点、研究不足、研究展望']].forEach(([a, b], i) => {
    const y = y0 + i * h;
    L.tag(s, '0' + (i + 1), x, y + 0.16, 0.9, 0.74, { fontSize: 28 });
    L.text(s, a, x + 1.2, y + 0.1, 5.8, 0.46, { fontSize: 24, bold: true, color: C.dark });
    L.text(s, b, x + 1.2, y + 0.58, 5.8, 0.34, { fontSize: 16, color: C.sub });
    if (i < 4) L.line(s, x, y + h, r, y + h, { color: C.rule, w: 1 });
  });
};
