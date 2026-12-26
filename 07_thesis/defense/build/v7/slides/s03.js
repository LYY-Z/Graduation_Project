// 第 3 页：2 研究内容与技术路线（论文 1.3 节、图 1-1）
module.exports = function (pres, L) {
  const { C, F, G, D } = L;
  const s = L.slide({ nav: 1, title: '2 研究内容与技术路线', purpose: '围绕一个研究目的，依次完成建模、设计、实验、验证四项内容' });
  const lx = G.x, lw = 0.56, x0 = lx + lw + 0.16, W = G.x + G.w - x0, gap = 0.36, cw = (W - 3 * gap) / 4, cX = (i) => x0 + i * (cw + gap);
  const y1 = 1.92, h1 = 0.6, y2 = 2.82, h2 = 2.9, y3 = 6.02, h3 = 1.08;
  const br = (t) => t.map((q, i) => ({ text: q, options: { breakLine: i < t.length - 1 } }));
  const side = (t, y, h) => { L.rect(s, lx, y, lw, h, { fill: C.main, name: '层名' }); L.text(s, br(t), lx, y, lw, h, { bold: true, color: C.white, align: 'center' }); };
  side(['目的'], y1, h1); side(['研', '究', '内', '容'], y2, h2); side(['研究', '成果'], y3, h3);
  L.rect(s, x0, y1, W, h1, { fill: C.light, line: C.main, lw: 1, fontSize: 20, bold: true, color: C.dark, name: '研究目的', text: '用一个控制策略，使 Go2-W 在任意 1–4 个电机突然失效后仍保持直立并按指令行驶' });

  const names = ['失效建模与评测', '共享策略网络设计', '对照与消融实验', '系统实现与验证'];
  const pt = ['失效模型与分层评测', '观测对齐，四腿共用', '同一评测集上比较', '跨仿真器与在线检测'];
  const vy = y2 + 0.62, vh = 1.68;
  names.forEach((t, i) => {
    const x = cX(i), o = i === 1;
    L.rect(s, x, y2, cw, h2, { line: o ? C.orange : C.main, lw: o ? 2.5 : 1, name: '版块框' });
    L.tag(s, (i + 1) + ' ' + t, x, y2, cw, 0.44, { fontSize: F.label, fill: o ? C.orange : C.main });
    L.text(s, pt[i], x, y2 + h2 - 0.48, cw, 0.36, { align: 'center' });
    L.block(s, x + cw / 2, (y1 + h1 + y2) / 2, { dir: 'down', len: 0.24, th: 0.36 });
    L.block(s, x + cw / 2, (y2 + h2 + y3) / 2, { dir: 'down', len: 0.24, th: 0.36 });
    if (i < 3) L.block(s, x + cw + gap / 2, vy + vh / 2, { len: 0.28, th: 0.34 });
  });

  // 一：16 个电机中任取 1–4 个失效
  { const d = 0.31, px = 0.44, gx = cX(0) + 0.86, py = 0.42; ['左前', '右前', '左后', '右后'].forEach((t, r) => { const y = vy + 0.03 + r * py; L.text(s, t, cX(0) + 0.24, y, 0.55, d, { fontSize: F.small }); [0, 1, 2, 3].forEach((c) => { const f = [0, 2].includes(c) && r === 0 || c === 2 && r === 2; L.oval(s, gx + c * px, y, d, d, { fill: f ? C.red : C.white, line: f ? C.red : C.dark, lw: 1.5, name: '电机' }); }); }); }
  // 二：四条腿共用一个腿网络
  { const x = cX(1) + 0.14, w = cw - 0.28, u = (w - 0.24) / 4; ['左前', '右前', '左后', '右后'].forEach((t, i) => { const q = x + i * (u + 0.08); L.rect(s, q, vy + 0.06, u, 0.38, { fill: C.light, line: C.main, text: t, fontSize: F.small, wrap: false }); L.line(s, q + u / 2, vy + 0.46, q + u / 2, vy + 0.7, { color: C.dark, w: 1.75, head: true }); L.line(s, q + u / 2, vy + 1.18, q + u / 2, vy + 1.42, { color: C.dark, w: 1.75, head: true }); }); L.rect(s, x, vy + 0.72, w, 0.44, { fill: C.orange, text: '同一腿网络', bold: true, color: C.white }); L.text(s, '各腿动作', x, vy + 1.4, w, 0.3, { fontSize: F.small, align: 'center' }); }
  // 三：三种网络
  L.NET.forEach((n, i) => L.rect(s, cX(2) + 0.2, vy + 0.06 + i * 0.54, cw - 0.4, 0.44, { fill: n.color, text: n.name + (i === 2 ? '（本文）' : ''), bold: true, color: C.white, name: '网络' }));
  // 四：两个仿真器
  { const vw = (cw - 0.34) / 2; [['a_after.jpg', 'Isaac Lab'], ['a_mujoco.jpg', 'MuJoCo']].forEach(([f, t], i) => { const x = cX(3) + 0.12 + i * (vw + 0.1), h = L.pic(s, f, x, vy + 0.16, vw, t + ' 仿真画面'); L.text(s, t, x, vy + 0.16 + h + 0.05, vw, 0.3, { fontSize: F.small, bold: true, color: C.main, align: 'center' }); }); }

  // ── 研究成果 ──
  if (D.combos.dev_total + D.combos.test_total + 216 !== 817) throw new Error('评测类数不符');
  const n = (t) => ({ text: t, options: { bold: true, color: C.orange } }), k = (t, e) => ({ text: t, options: { breakLine: !!e } });
  [[k('训练覆盖 '), n('2516'), k(' 种组合', 1), k('归并为 '), n('1276'), k(' 类', 1), k('评测 '), n('817'), k(' 类')], [k('一个腿网络控制四条腿', 1), n('训练效率更高')], [k('失效 2、3 个电机时', 1), k('成功率较对称网络高', 1), n('8、10 个百分点')], [k('Isaac Lab 与 MuJoCo', 1), k('两个仿真器'), n('结论一致')]].forEach((t, i) => {
    L.rect(s, cX(i), y3, cw, h3, { fill: C.pale, line: C.main, lw: 1, name: '成果框' }); L.text(s, t, cX(i), y3, cw, h3, { align: 'center' });
  });
};
