// 第 17 页：致谢（与封面同一风格）
module.exports = function (pres, L) {
  const { C, G, P } = L;
  const s = L.coverSlide(), by = 1.72, bh = 2.72, by1 = by + bh, x = 0.8;
  L.pic(s, P.LOGO, x, 0.5, 3.9, '深圳技术大学校徽');
  L.text(s, '本科毕业论文（设计）答辩', G.W - 0.8 - 5, 0.62, 5, 0.5, { fontSize: 20, bold: true, color: C.dark, align: 'right' });
  L.rect(s, 0, by, G.W, bh, { fill: C.main, name: '致谢色带' });
  s.addText('敬请各位老师批评指正', { placeholder: 'title', x, y: by + 0.52, w: 11.7, h: 0.9 });
  L.text(s, '感谢指导教师的悉心指导，感谢各位老师的聆听', x, by + 1.6, 11.7, 0.5, { fontSize: 24, color: C.white });
  const ih = G.H - by1, iw = ih * 1800 / 800;
  L.pic(s, 'cover_robot.jpg', G.W - iw, by1, iw, 'Go2-W 轮足机器人');
  [['答\u2002辩\u2002人', '赖咏怡'], ['指导教师', '孙立君']].forEach(([a, b], i) => {
    const y = by1 + 0.95 + i * 0.62;
    L.text(s, a, x, y, 1.25, 0.44, { fontSize: 20, color: C.sub }); L.text(s, b, x + 1.65, y, 4.4, 0.44, { fontSize: 20, bold: true, color: C.dark });
    L.rect(s, x + 1.42, y + 0.09, 0.02, 0.26, { fill: C.main });
  });
};
