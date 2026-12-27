// 第 7 页：3.2 系统总体框架（论文图 4-3、表 3-1、3.1 节"观测、动作与部署条件向量"、3.2 节"失效标志的序贯检测"）
module.exports = function (pres, L) {
  const { C, F, G } = L;
  const s = L.slide({ nav: 2, title: '3.2 系统总体框架' });
  const h = G.y1 - G.y0, wB = 5.1, a = { x: G.x, y: G.y0, w: G.w - wB - G.gap, h }, b = { x: G.x + G.w - wB, y: G.y0, w: wB, h };
  const p = L.panel(s, { ...a, title: '系统框图' }), it = (t) => ({ text: t, options: { italic: true, fontFace: 'Cambria Math' } });

  // 三列三行等大的框：左列为失效标志，中列为控制回路，右列为仿真、评测与训练
  const ch = 0.3, gx = 0.58, bw = (a.w - 2 * ch - 2 * gx) / 3, bh = 0.82, top = p.y + 0.02, gy = (p.h - 0.46 - 3 * bh) / 2;
  const X = [0, 1, 2].map((i) => a.x + ch + i * (bw + gx)), Y = [0, 1, 2].map((i) => top + i * (bh + gy)), mid = (i) => Y[i] + bh / 2;
  const box = (t, c, r, o = {}) => { L.rect(s, X[c], Y[r], bw, bh, { fill: C.white, line: C.dark, lw: 1.5, name: '框', ...o }); L.text(s, t.map((q, i) => ({ text: q, options: { breakLine: i < t.length - 1, bold: !/^（/.test(q) } })), X[c], Y[r], bw, bh, { align: 'center', color: o.tc || C.ink, wrap: false }); };
  const go = (v, o = {}) => v.slice(1).forEach((q, i) => L.line(s, v[i][0], v[i][1], q[0], q[1], { color: C.dark, w: 2, head: i === v.length - 2, ...o }));
  const lab = (t, x, y, w, o = {}) => L.text(s, t, x, y, w, 0.28, { fontSize: F.small, align: 'center', wrap: false, ...o });
  const RD = { color: C.red, w: 2.25 }, TR = { color: C.gray, w: 2, dash: true };
  box(['失效注入'], 0, 0, { line: C.red, tc: C.red }); box(['检测器', '（验证实验）'], 0, 1, { line: C.red, tc: C.red }); box(['部署条件向量'], 0, 2);
  box(['机器人', '与执行器'], 1, 0); box(['策略网络', '（50 Hz）'], 1, 2, { fill: C.orange, line: C.orange, tc: C.white });
  box(['Isaac Lab', '（200 Hz）'], 2, 0); box(['评测'], 2, 1); box(['PPO 训练'], 2, 2, { line: C.gray, dash: true });

  const m1 = X[1] + 0.26, m2 = X[1] + 0.72, m3 = X[1] + bw - 0.34, g1 = Y[0] + bh + gy / 2;
  go([[X[0] + bw, mid(0)], [X[1], mid(0)]], RD);                                                             // 失效注入 → 机器人
  go([[X[0], mid(0)], [X[0] - 0.18, mid(0)], [X[0] - 0.18, mid(2)], [X[0], mid(2)]], RD);                      // 失效标志：直接给定
  go([[m1, Y[0] + bh], [m1, mid(1)], [X[0] + bw, mid(1)]]);                                                   // 机器人 → 检测器
  go([[X[0] + bw / 2, Y[1] + bh], [X[0] + bw / 2, Y[2]]], RD); lab('失效标志', X[0] + bw / 2 - 1.02, Y[1] + bh + gy / 2 - 0.14, 0.95, { color: C.red, align: 'right', bold: true });
  go([[X[0] + bw, mid(2)], [X[1], mid(2)]]);
  go([[m2, Y[2]], [m2, Y[0] + bh]]); go([[X[2] + 0.3, Y[0] + bh], [X[2] + 0.3, g1], [m3, g1], [m3, Y[2]]]);
  const two = (t, d, x) => L.text(s, [{ text: t, options: { breakLine: true } }, { text: d, options: {} }], x, mid(1) + 0.02, 0.62, 0.56, { fontSize: F.small, align: 'left', wrap: false });
  two('动作', '16 维', m2 + 0.08); two('观测', '53 维', m3 + 0.08);
  go([[X[1] + bw, mid(0) - 0.09], [X[2], mid(0) - 0.09]]); go([[X[2], mid(0) + 0.09], [X[1] + bw, mid(0) + 0.09]]); lab('力矩', X[1] + bw, mid(0) - 0.39, gx); lab('状态', X[1] + bw, mid(0) + 0.12, gx);
  go([[X[2] + bw / 2, Y[0] + bh], [X[2] + bw / 2, Y[1]]]);
  go([[X[2] + bw, mid(0)], [X[2] + bw + 0.18, mid(0)], [X[2] + bw + 0.18, mid(2)], [X[2] + bw, mid(2)]], TR); go([[X[2], mid(2)], [X[1] + bw, mid(2)]], TR);
  const ly = p.y + p.h - 0.1;
  [['在线控制', 1.75, {}], ['仅训练', 4.05, TR]].forEach(([t, x, o]) => { go([[a.x + x, ly], [a.x + x + 0.55, ly]], o); lab(t, a.x + x + 0.65, ly - 0.14, 1.2, { align: 'left' }); });

  // ── 输入与输出 ──
  const q = L.panel(s, { ...b, title: '策略网络的输入与输出' }), W = q.w + 0.14, br = (v) => ({ text: v.map((t, i) => ({ text: t, options: { breakLine: i < v.length - 1 } })), options: { align: 'left' } });
  const nm = (v, y, e) => ({ text: [{ text: v + (e ? '' : ' '), options: { bold: true, breakLine: !!e } }, ...(e ? [{ text: e + ' ', options: { bold: true } }] : []), it(y)] });
  L.table(s, [['变量', '维数', '组成'],
    [nm('观测', 'o'), '53', br(['机身角速度、重力投影、速度指令', '关节角、关节速度、上一步动作'])],
    [nm('部署条件', 'c\u0302', '向量'), '30', br(['16 位失效标志', '质量、摩擦、零偏'])],
    [nm('动作', 'a'), '16', br(['12 个腿关节目标角', '4 个轮目标转速'])]],
  { x: q.x - 0.07, y: q.y + 0.04, w: W, colW: [0.98, 0.54, W - 1.52], rowH: [0.46, 0.88, 0.88, 0.88], fontSize: F.small });
  const y = q.y + 3.36, H = q.y + q.h - y;
  L.rect(s, q.x, y, q.w, H, { fill: C.pale, name: '说明底' }); L.rect(s, q.x, y, 0.07, H, { fill: C.red, name: '说明边' });
  L.text(s, [{ text: '失效标志：', options: { bold: true, color: C.red } }, { text: '实验中直接给定，', options: { breakLine: true } }, { text: '或由检测器在线给出', options: {} }], q.x + 0.22, y, q.w - 0.3, H);
  L.conclude(s, '同一策略网络依据失效标志与观测在线调整动作，不需要切换控制器或重新训练');
};
