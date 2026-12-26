// 第 2 页：1 研究背景与意义（论文 1.1、1.2 节，表 1-1；研究目标见 3.1 节）
const path = require('path');
module.exports = function (pres, L) {
  const { C, F, G, P } = L;
  const s = L.slide({ nav: 0, title: '1 研究背景与意义', purpose: '分析电机突然失效对行驶的影响与现有研究的不足，确定本文的研究目标' });
  const h = G.y1 - G.y0, wA = 5.5, a = { x: G.x, y: G.y0, w: wA, h }, b = { x: G.x + wA + G.gap, y: G.y0, w: G.w - wA - G.gap, h };

  // ── 左：机器人与同一回合失效前后（整机网络，失效电机 0、8、10）──
  const p = L.panel(s, { ...a, title: '问题：行驶中电机突然失效' }), cap = 0.3, hh = p.h - cap;
  const iw = 2.75, ih = iw * 1126 / 1400, X = (u) => p.x + u / 1000 * iw, Y = (v) => p.y + v / 1000 * iw;
  L.pic(s, path.join(P.FIG8, 'a_stand.png'), p.x, p.y, iw, 'Go2-W 轮足机器人');
  const mark = (t, tx, ty, w, x2, y2) => { L.line(s, X(tx) - 0.05, Y(ty), X(x2), Y(y2), { color: C.main, w: 1.75 }); L.oval(s, X(x2) - 0.05, Y(y2) - 0.05, 0.1, 0.1, { fill: C.main }); L.text(s, t, X(tx), Y(ty) - 0.15, w, 0.3, { bold: true, color: C.dark }); };
  L.line(s, X(405), Y(125), X(455), Y(262), { color: C.main, w: 1.75 }); L.oval(s, X(455) - 0.05, Y(262) - 0.05, 0.1, 0.1, { fill: C.main }); L.text(s, '髋', X(405) - 0.15, Y(125) - 0.3, 0.3, 0.3, { bold: true, color: C.dark, align: 'center' });
  mark('大腿', 640, 535, 0.52, 530, 370); mark('小腿', 640, 640, 0.52, 482, 520); mark('轮', 640, 740, 0.3, 428, 690);
  const ty = p.y + ih + 0.12, th = p.y + hh - ty;
  L.rect(s, p.x, ty, iw, th, { fill: C.pale, name: '说明底' });
  L.text(s, [{ text: 'Go2-W 共 ', options: {} }, { text: '16 个电机', options: { bold: true, color: C.dark, breakLine: true } }, { text: '每条腿 3 个关节电机、', options: { breakLine: true } }, { text: '1 个轮电机', options: {} }], p.x + 0.14, ty, iw - 0.2, th, { lineSpacingMultiple: 1.1 });

  const fx = p.x + iw + 0.18, fw = p.x + p.w - fx, fh = fw * 729 / 1140, y2 = p.y + hh - fh;
  [['a_fall_before.png', '失效前', p.y, C.dark], ['a_fall_after.png', '失效后', y2, C.red]].forEach(([f, t, y, c]) => {
    L.pic(s, path.join(P.FIG9, f), fx, y, fw, t + '的仿真画面'); L.rect(s, fx, y, fw, fh, { line: c, lw: 1.5, name: '图框' });
    L.tag(s, t, fx, y, 0.84, 0.32, { fill: c, fontSize: F.body });
  });
  const my = (p.y + fh + y2) / 2;
  L.block(s, fx + 0.22, my, { dir: 'down', len: y2 - p.y - fh - 0.08, th: 0.34, color: C.red });
  L.text(s, '力矩突变为零', fx + 0.46, my - 0.16, fw - 0.46, 0.32, { bold: true, color: C.red });
  L.note(s, 'Isaac Lab 仿真示例，失效 3 个电机；红色为对应连杆', p.x, p.y + p.h - 0.22, p.w);

  // ── 右：研究现状（论文表 1-1 中的五项）──
  const r = L.panel(s, { ...b, title: '研究现状' }), br = (t, u) => ({ text: [{ text: t, options: { breakLine: true } }, { text: u, options: {} }] });
  const rows = [['文献', '机器人', '故障形式', '最多同时故障数'],
    ['Zhang 等 2025', '四足', '零力矩/锁死', '3（单腿内）'], ['Xu 等 2025', '四足', '零力矩', '4'], ['Zhang 等 2026', 'Go2', '出力退化*', '8'],
    ['Chen 等 2026', '轮足', br('肢体截断/', '零力矩'), '4 条腿（按肢体）'], ['本文', 'Go2-W', '零力矩', '4（跨腿、突发）']];
  const cw = [1.86, 1.0, 1.62, 1.99].map((v) => v * (b.w - 0.16) / 6.47), rh = [0.42, 0.41, 0.41, 0.41, 0.62, 0.42];
  L.table(s, rows, { x: b.x + 0.08, y: r.y, w: b.w - 0.16, colW: cw, rowH: rh, hlRow: [5], fontSize: F.body });
  const ny = r.y + 2.76;
  L.note(s, '* 含完全失效。以下不足限于已检索的文献范围', r.x, ny, r.w, { align: 'left' });
  const by = ny + 0.32, bh = r.y + r.h - by + 0.02;
  L.rect(s, r.x, by, r.w, bh, { fill: C.pale, name: '小结底' });
  L.text(s, [{ text: '不足一：', options: { bold: true, color: C.dark } }, { text: '行驶中跨腿多电机突发失效的评测较少', options: { breakLine: true } }, { text: '不足二：', options: { bold: true, color: C.dark } }, { text: '腿间参数共享未见用于此类失效', options: {} }], r.x + 0.14, by, r.w - 0.2, bh, { lineSpacingMultiple: 1.08 });
  L.conclude(s, '研究目标：电机突然失效后，同一控制策略使机器人尽可能保持直立并继续行驶');
};
