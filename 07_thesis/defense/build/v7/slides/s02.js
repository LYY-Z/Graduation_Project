// 第 2 页：1 研究背景与意义（论文 1.1、1.2 节，表 1-1）
const path = require('path');
module.exports = function (pres, L) {
  const { C, F, G, P } = L;
  const s = L.slide({ nav: 0, title: '1 研究背景与意义', purpose: '说明电机突然失效带来的问题、现有研究的进展和本文的研究目标' });
  const wA = 6.13, gap = 0.3, a = { x: G.x, y: G.y0, w: wA, h: G.y1 - G.y0 }, b = { x: G.x + wA + gap, y: G.y0, w: G.w - wA - gap, h: a.h };

  // ── 主视觉：机器人（左）与同一回合失效前后（右）──
  const p = L.panel(s, { ...a, title: '问题：行驶中电机突然失效' });
  const iw = 3.34, ih = iw * 0.68, X = (u) => p.x + u / 1000 * iw, Y = (v) => p.y + v / 1000 * iw;
  L.pic(s, 'a_stand.jpg', p.x, p.y, iw, 'Go2-W 轮足机器人');
  L.text(s, 'Go2-W', p.x + iw - 1.0, p.y + 0.06, 0.92, 0.3, { bold: true, color: C.dark, align: 'right' });
  const mark = (t, tx, ty, w, x1, y1, x2, y2) => { L.line(s, X(x1), Y(y1), X(x2), Y(y2), { color: C.main, w: 1.75 }); L.oval(s, X(x2) - 0.045, Y(y2) - 0.045, 0.09, 0.09, { fill: C.main }); L.text(s, t, X(tx), Y(ty) - 0.15, w, 0.3, { bold: true, color: C.dark }); };
  mark('髋', 395, 50, 0.3, 428, 92, 438, 215);
  mark('大腿', 600, 400, 0.52, 592, 395, 520, 345);
  mark('小腿', 600, 500, 0.52, 592, 497, 460, 485);
  mark('轮', 600, 600, 0.3, 592, 600, 430, 600);
  const ty = p.y + ih + 0.12, th = p.y + p.h - ty;
  L.rect(s, p.x, ty, iw, th, { fill: C.pale, name: '说明底' });
  L.text(s, [{ text: '4 条腿，共 ', options: {} }, { text: '16 个电机', options: { bold: true, color: C.dark, breakLine: true } }, { text: '磨损、过热可能使个别电机', options: { breakLine: true } }, { text: '突然失去输出力矩', options: { bold: true, color: C.red } }], p.x + 0.14, ty, iw - 0.2, th, { lineSpacingMultiple: 1.12 });

  const fx = p.x + iw + 0.2, fw = p.x + p.w - fx, fh = fw * 345 / 540, y2 = p.y + p.h - fh;
  [['a_fall_before.png', '失效前', p.y, C.dark], ['a_fall_after.png', '失效后', y2, C.red]].forEach(([f, t, y, c]) => {
    L.pic(s, path.join(P.FIG7, f), fx, y, fw, t + '的仿真画面'); L.rect(s, fx, y, fw, fh, { line: c, lw: 1.75, name: '图框' });
    L.tag(s, t, fx, y, 0.86, 0.32, { fill: c, fontSize: F.body });
  });
  const my = (p.y + fh + y2) / 2;
  L.block(s, fx + 0.3, my, { dir: 'down', len: 0.5, th: 0.4, color: C.red });
  L.text(s, '失稳摔倒', fx + 0.56, my - 0.16, fw - 0.5, 0.32, { fontSize: F.body, bold: true, color: C.red });

  // ── 现状表（论文表 1-1 中的四项代表性工作，列取自该表）──
  const r = L.panel(s, { ...b, title: '研究现状' }), br = (t, u) => ({ text: [{ text: t, options: { breakLine: true } }, { text: u, options: {} }] });
  const rows = [['文献', '机器人', '故障形式', br('最多同时', '故障数')],
    ['Zhang 等 2025', '四足', '零力矩/锁死', '3（单腿内）'], ['Xu 等 2025', '四足', '零力矩', '4'], ['Zhang 等 2026', 'Go2', br('出力退化/', '完全失效'), '8'],
    ['Chen 等 2026', '轮足', br('肢体截断/', '零力矩'), br('4 条腿', '（按肢体）')], ['本文', 'Go2-W', '零力矩', br('4', '（跨腿、突发）')]];
  const cw = [1.75, 0.85, 1.42, 1.84].map((v) => v * (b.w - 0.16) / 5.86), rh = [0.64, 0.46, 0.46, 0.65, 0.65, 0.65];
  L.table(s, rows, { x: b.x + 0.08, y: r.y - 0.02, w: b.w - 0.16, colW: cw, rowH: rh, hlRow: [5], fontSize: F.body });
  const ny = r.y + 3.54;
  L.text(s, '多条腿上多电机同时失效的评测较少', b.x + 0.08, ny, b.w - 0.16, r.y + r.h - ny + 0.06, { bold: true, color: C.dark, align: 'center' });
  L.conclude(s, ['研究目标：用一个控制策略，在任意 ', L.num('1–4'), ' 个电机突然失效后保持直立并按指令行驶']);
};
