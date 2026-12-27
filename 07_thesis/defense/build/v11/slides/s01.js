// 第 1 页：封面
module.exports = function (pres, L) {
  const { C, G, P } = L;
  const s = L.coverSlide(), by = 1.72, bh = 2.72, by1 = by + bh, x = 0.8;
  L.pic(s, P.LOGO, x, 0.5, 3.9, '深圳技术大学校徽');
  L.text(s, '本科毕业论文（设计）答辩', G.W - 0.8 - 5, 0.62, 5, 0.5, { fontSize: 20, bold: true, color: C.dark, align: 'right' });
  L.rect(s, 0, by, G.W, bh, { fill: C.main, name: '题目色带' });
  s.addText('机器人自适应运动控制方法研究与实现', { placeholder: 'title', x, y: by + 0.52, w: 11.7, h: 0.9 });
  L.text(s, '轮足机器人多电机失效下的容错行驶控制', x, by + 1.6, 11.7, 0.5, { fontSize: 24, color: C.white });
  const ih = G.H - by1, iw = ih * 1800 / 800;
  L.pic(s, 'cover_robot.jpg', G.W - iw, by1, iw, 'Go2-W 轮足机器人');
  [['答\u2002辩\u2002人', '赖咏怡'], ['指导教师', '孙立君'], ['学　　院', '人工智能学院'], ['专　　业', '计算机科学与技术'], ['日　　期', '2027 年 5 月']].forEach(([a, b], i) => {
    const y = by1 + 0.36 + i * 0.47;
    L.text(s, a, x, y, 1.15, 0.4, { fontSize: 18, color: C.sub });
    L.text(s, b, x + 1.5, y, 4.6, 0.4, { fontSize: 18, bold: true, color: C.dark });
    L.rect(s, x + 1.29, y + 0.08, 0.02, 0.24, { fill: C.main });
  });
};
