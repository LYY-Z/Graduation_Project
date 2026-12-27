// 第 5 页：2.2 研究内容与技术路线（论文 1.3 节、图 1-1）。四项内容为并列关系，之间不画箭头
module.exports = function (pres, L) {
  const { C, F, G } = L;
  const s = L.slide({ nav: 1, title: '2.2 研究内容与技术路线', purpose: '围绕研究目标，将研究分为评测方法、网络设计、对比实验与鲁棒性验证四项内容' });
  const lx = G.x, lw = 0.82, x0 = lx + lw + 0.12, W = G.x + G.w - x0, gap = 0.14, cw = (W - 3 * gap) / 4, cX = (i) => x0 + i * (cw + gap);
  const y1 = G.y0, h1 = 0.64, y2 = y1 + h1 + 0.28, h3 = 0.8, y3 = G.y1 - h3, h2 = y3 - 0.28 - y2;
  const br = (t) => t.map((q, i) => ({ text: q, options: { breakLine: i < t.length - 1 } }));
  const side = (t, y, h) => { L.rect(s, lx, y, lw, h, { fill: C.main, name: '层名' }); L.text(s, br(t), lx, y, lw, h, { bold: true, color: C.white, align: 'center' }); };
  side(['研究', '目标'], y1, h1); side(['研究', '内容'], y2, h2); side(['解决的', '问题'], y3, h3);
  L.rect(s, x0, y1, W, h1, { fill: C.light, line: C.main, lw: 1, fontSize: 20, bold: true, color: C.dark, name: '研究目标', text: '用同一控制策略，使 Go2-W 在 1–4 个电机突然失效后尽可能保持直立并跟随速度指令' });

  const names = ['失效建模与评测方法', '策略网络设计', '对照与消融实验', '系统实现与鲁棒性验证'], hh = 0.42;
  const pt = ['失效模型与分层评测', '观测对齐与参数共享', '相同评测集上的比较', '跨仿真器与在线检测'];
  const ask = [['如何描述电机失效、', '如何评价失效后的行驶能力'], ['如何用同一策略应对', '多种失效组合'], ['方法是否有效，', '提升来自哪里'], ['结论在其他评测集、仿真器', '和在线检测下是否成立']];
  const vy = y2 + hh + 0.1, sep = y2 + h2 - 0.42;
  names.forEach((t, i) => {
    const x = cX(i), o = i === 1, c = o ? C.orange : C.main;
    L.rect(s, x, y2, cw, h2, { line: c, lw: o ? 2.25 : 1, name: '版块框' });
    L.rect(s, x, y2, 0.4, hh, { fill: o ? C.orange : C.dark, color: C.white, bold: true, fontSize: 20, text: String(i + 1), name: '序号' });
    L.tag(s, t, x + 0.4, y2, cw - 0.4, hh, { fontSize: 16, fill: c, wrap: false });
    L.rect(s, x + 0.12, sep, cw - 0.24, 0.01, { fill: C.rule, name: '分隔线' });
    L.text(s, pt[i], x, sep + 0.02, cw, 0.38, { align: 'center' });
    L.block(s, x + cw / 2, y1 + h1 + 0.14, { dir: 'down', len: 0.22, th: 0.34 });
    L.block(s, x + cw / 2, y3 - 0.14, { dir: 'down', len: 0.22, th: 0.34 });
    L.rect(s, x, y3, cw, h3, { fill: C.pale, line: c, lw: o ? 2.25 : 1, name: '问题框' }); L.text(s, br(ask[i]), x, y3, cw, h3, { align: 'center', fontSize: F.small });
  });

  // 一：16 个电机中 1–4 个失效（示意：左前髋、左前小腿、左后小腿）
  { const d = 0.23, px = 0.52, gx = cX(0) + 0.82, py = 0.29, hx = gx + d / 2;
    ['髋', '大腿', '小腿', '轮'].forEach((t, c) => L.text(s, t, hx + c * px - 0.3, vy - 0.02, 0.6, 0.28, { fontSize: F.small, align: 'center' }));
    ['左前', '右前', '左后', '右后'].forEach((t, r) => { const y = vy + 0.3 + r * py; L.text(s, t, cX(0) + 0.2, y - 0.02, 0.55, d + 0.04, { fontSize: F.small }); [0, 1, 2, 3].forEach((c) => { const f = (r === 0 && (c === 0 || c === 2)) || (r === 2 && c === 2); L.oval(s, gx + c * px, y, d, d, { fill: f ? C.red : C.white, line: f ? C.red : C.dark, lw: 1.5, name: '电机' }); }); }); }
  // 二：四条腿共用一个腿网络（本文方法）
  { const x = cX(1) + 0.14, w = cw - 0.28, u = (w - 0.24) / 4;
    ['左前', '右前', '左后', '右后'].forEach((t, i) => { const q = x + i * (u + 0.08), m = q + u / 2; L.rect(s, q, vy, u, 0.34, { fill: C.light, line: C.main, text: t, fontSize: F.small, wrap: false }); L.line(s, m, vy + 0.36, m, vy + 0.54, { color: C.dark, w: 1.75, head: true }); L.line(s, m, vy + 0.98, m, vy + 1.16, { color: C.dark, w: 1.75, head: true }); });
    L.rect(s, x, vy + 0.55, w, 0.42, { fill: C.orange, text: '同一腿网络（本文方法）', fontSize: F.small, bold: true, color: C.white, name: '腿网络' }); L.text(s, '各腿动作', x, vy + 1.16, w, 0.28, { fontSize: F.small, align: 'center' }); }
  // 三：三种网络
  L.NET.forEach((n, i) => L.rect(s, cX(2) + 0.24, vy + 0.05 + i * 0.48, cw - 0.48, 0.4, { fill: n.color, text: n.name + (i === 2 ? '（本文）' : '（对照）'), bold: true, color: C.white, name: '网络' }));
  // 四：两个仿真器
  { const vw = (cw - 0.34) / 2; [['a_after.jpg', 'Isaac Lab'], ['a_mujoco.jpg', 'MuJoCo']].forEach(([f, t], i) => { const x = cX(3) + 0.12 + i * (vw + 0.1), h = L.pic(s, f, x, vy + 0.06, vw, t + ' 仿真画面'); L.text(s, t, x, vy + 0.06 + h + 0.04, vw, 0.3, { fontSize: F.small, bold: true, color: C.main, align: 'center' }); }); }
  L.conclude(s, '四项内容对应论文第 3 章至第 5 章，其中策略网络设计是核心');
};
