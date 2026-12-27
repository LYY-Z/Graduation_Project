// 第 2 页：1.1 研究背景与意义（论文 1.1 节"研究背景""研究问题与意义"）
const path = require('path');
module.exports = function (pres, L) {
  const { C, G, P } = L;
  const s = L.slide({ nav: 0, title: '1.1 研究背景与意义', purpose: '说明电机突然失效对轮足机器人作业的影响，以及开展容错控制研究的意义' });
  const SH = 0.8, h = G.y1 - G.y0 - SH - 0.14, wA = 4.9, a = { x: G.x, y: G.y0, w: wA, h }, b = { x: G.x + wA + G.gap, y: G.y0, w: G.w - wA - G.gap, h };
  const B = (t, o) => ({ text: t, options: { bold: true, color: C.dark, ...o } }), n = (t, o) => ({ text: t, options: { ...o } });

  // ── 左：应用场景与平台 ──
  const p = L.panel(s, { ...a, title: '研究背景' });
  L.text(s, [B('应用场景：'), n('巡检、物流、应急救援')], p.x, p.y - 0.04, p.w, 0.34);
  const ih = 1.9, iw = ih * 1400 / 1126, iy = p.y + 0.36, X = (u) => p.x + u / 1000 * iw, Y = (v) => iy + v / 1000 * iw;
  L.pic(s, path.join(P.FIG8, 'a_stand.png'), p.x, iy, iw, 'Go2-W 轮足机器人');
  const lx = p.x + iw + 0.36;
  [['髋关节电机', 672, 90], ['大腿关节电机', 742, 155], ['小腿关节电机', 852, 272], ['轮电机', 832, 372]].forEach(([t, u, v], i) => {
    const y = iy + 0.2 + i * 0.5;
    L.line(s, X(u), Y(v), lx - 0.06, y, { color: C.main, w: 1.75, name: '标注线' }); L.oval(s, X(u) - 0.05, Y(v) - 0.05, 0.1, 0.1, { fill: C.main, name: '标注点' });
    L.text(s, t, lx, y - 0.16, p.x + p.w - lx, 0.32, { bold: true, color: C.dark, wrap: false });
  });
  const ty = iy + ih + 0.08;
  L.text(s, [n('Go2-W 共 '), B('16 个电机'), n('，电机越多，'), n('', { breakLine: true }), n('行驶中出现失效的概率越高')], p.x, ty, p.w, p.y + p.h - ty + 0.06);

  // ── 右：同一回合失效前后（整机网络，失效电机 0、8、10）──
  const q = L.panel(s, { ...b, title: '行驶中电机突然失效' }), gp = 1.62, fw = (q.w - gp) / 2, fh = fw * 729 / 1140;
  [['a_fall_before.png', '失效前', q.x, C.dark], ['a_fall_after.png', '失效后', q.x + fw + gp, C.red]].forEach(([f, t, x, c]) => {
    L.pic(s, path.join(P.FIG9, f), x, q.y, fw, t + '的仿真画面'); L.rect(s, x, q.y, fw, fh, { line: c, lw: 1.5, name: '图框' });
    L.tag(s, t, x, q.y, 0.84, 0.32, { fill: c });
  });
  const mx = q.x + fw + gp / 2, my = q.y + fh / 2;
  L.text(s, '力矩突变为零', mx - gp / 2, my - 0.52, gp, 0.32, { bold: true, color: C.red, align: 'center', wrap: false });
  L.block(s, mx, my, { len: gp - 0.3, th: 0.36, color: C.red });
  L.text(s, '红色：失效电机所带动的连杆', q.x, q.y + fh + 0.06, q.w, 0.3, { fontSize: 16, align: 'right' });
  const by = q.y + fh + 0.44, bh = q.y + q.h - by + 0.04;
  L.rect(s, q.x, by, q.w, bh, { fill: C.pale, name: '说明底' });
  L.text(s, [B('原因：'), n('长期运行中部件磨损、驱动器过热等', { breakLine: true }), B('后果：'), n('机器人可能失稳摔倒')], q.x + 0.16, by, q.w - 0.3, bh, { lineSpacingMultiple: 1.1 });

  // ── 研究意义 ──
  const sy = G.y1 - SH, tw0 = 1.5;
  L.tag(s, '研究意义', G.x, sy, tw0, SH, { fill: C.dark, fontSize: 20 });
  L.rect(s, G.x + tw0, sy, G.w - tw0, SH, { fill: C.pale, name: '意义底' });
  L.text(s, [B('应用价值：'), n('电机失效后机器人仍能行驶，可减少设备损坏和作业中断', { breakLine: true }), B('方法价值：'), n('以单一策略覆盖多种失效组合，避免为每种组合单独设计控制器')], G.x + tw0 + 0.22, sy, G.w - tw0 - 0.3, SH, { lineSpacingMultiple: 1.1 });
  L.conclude(s, '电机突然失效后的容错行驶控制，是轮足机器人可靠作业需要解决的问题');
};
