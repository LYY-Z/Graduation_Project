// 第 4 页：2 研究内容与技术路线（论文 1.3 节、图 1-1）
module.exports = function (pres, L) {
  const { C, F, G, D } = L;
  const s = L.slide({ nav: 1, title: '2 研究内容与技术路线' });
  const lx = G.x, lw = 0.56, x0 = lx + lw + 0.16, W = G.x + G.w - x0, gap = 0.3, cw = (W - 3 * gap) / 4, cX = (i) => x0 + i * (cw + gap);
  const y1 = 1.55, h1 = 0.62, y2 = 2.5, h2 = 3.36, y3 = 6.18, h3 = 0.88;
  const side = (t, y, h, f) => { L.rect(s, lx, y, lw, h, { fill: f || C.main, name: '层名' }); L.text(s, t, lx, y, lw, h, { fontSize: F.body, bold: true, color: C.white, align: 'center' }); };
  const br = (t) => t.map((q, i) => ({ text: q, options: { breakLine: i < t.length - 1 } }));
  side(br(['研究', '目的']), y1, h1); side(br(['研', '究', '内', '容']), y2, h2); side(br(['研究', '成果']), y3, h3);

  // ── 研究目的 ──
  L.rect(s, x0, y1, W, h1, { fill: C.light, line: C.main, lw: 1, fontSize: 20, bold: true, color: C.dark, name: '研究目的', text: '用一个控制策略，使 Go2-W 在任意 1–4 个电机突然失效后仍保持直立并按指令行驶' });

  // ── 研究内容 ──
  const names = ['失效建模与评测', '共享策略网络设计', '对照与消融实验', '系统实现与验证'], no = ['一', '二', '三', '四'];
  const pts = [['失效与被动阻力建模', '组合枚举与镜像归类', '评测集划分与判定标准'], ['观测对齐到各腿视角', '四条腿共用一个腿网络', '标志位区分前后腿'], ['整机、对称网络作对照', '统一输入对照与消融', '按失效数比较成功率'], ['Isaac Lab 训练与评测', 'MuJoCo 跨仿真器部署', '失效标志序贯检测']];
  const pic = y2 + 0.82, phh = 1.42;
  names.forEach((t, i) => {
    const x = cX(i);
    L.rect(s, x, y2, cw, h2, { line: C.main, lw: 1, name: '版块框' });
    L.tag(s, '研究内容' + no[i], x + (cw - 1.6) / 2, y2, 1.6, G.labelH, { fontSize: F.label });
    L.text(s, t, x, y2 + 0.42, cw, 0.34, { fontSize: 18, bold: true, color: C.dark, align: 'center' });
    L.bullets(s, pts[i], x + 0.12, pic + phh + 0.12, cw - 0.16, 0.94, { fontSize: F.body, space: 3 });
    L.block(s, x + cw / 2, y1 + h1 + 0.165, { dir: 'down', len: 0.27, th: 0.36 });
    L.block(s, x + cw / 2, y2 + h2 + 0.16, { dir: 'down', len: 0.26, th: 0.36 });
    if (i < 3) L.block(s, x + cw + gap / 2, pic + phh / 2, { len: 0.24, th: 0.32 });
  });
  const ix = (i) => cX(i) + 0.13, iw = cw - 0.26;

  // 一：镜像类分布（论文图 3-2、表 3-2）
  const cls = [8, 64, 280, 924], sets = [D.combos.dev_per_k, [0, 15, 79, 150], [0, 0, 51, 165]], cl = [C.main, C.main2, C.main3], bx = ix(0) + 0.5, bw = iw - 0.52, rh = 0.265, py = pic + 0.27;
  if (cls.reduce((p, q) => p + q) !== D.combos.classes_total) throw new Error('第 4 页类数不符');
  cls.forEach((n, i) => {
    const y = py + 0.03 + i * (rh + 0.02); let x = bx;
    L.text(s, (i + 1) + ' 个', ix(0), y, 0.45, rh, { fontSize: F.small, align: 'left' });
    L.rect(s, bx, y + 0.04, bw * n / 924, rh - 0.08, { fill: C.rest, name: '其余' });
    sets.forEach((v, j) => { const w = bw * v[i] / 924; if (w) L.rect(s, x, y + 0.04, w, rh - 0.08, { fill: cl[j], name: '评测集' }); x += w; });
    if (i < 3) L.text(s, n + ' 类', bx + bw * n / 924 + 0.07, y, 0.9, rh, { fontSize: F.small }); else L.text(s, n + ' 类', bx + bw - 0.75, y, 0.7, rh, { fontSize: F.small, align: 'right' });
  });
  L.text(s, '失效数', ix(0), pic - 0.04, 0.7, 0.28, { fontSize: F.small, color: C.sub }); L.text(s, '镜像类数', ix(0) + iw - 1, pic - 0.04, 1, 0.28, { fontSize: F.small, color: C.sub, align: 'right' });
  L.line(s, bx, py, bx, py + 4 * (rh + 0.02) + 0.03, { color: C.ink, w: 1.25 });

  // 二：四条腿共用一个腿网络（论文图 4-1(c)）
  const u = (iw - 0.24) / 4;
  ['左前', '右前', '左后', '右后'].forEach((t, i) => {
    const x = ix(1) + i * (u + 0.08);
    L.rect(s, x, pic + 0.02, u, 0.34, { fill: C.light, line: C.main, text: t, fontSize: F.small, wrap: false });
    L.line(s, x + u / 2, pic + 0.37, x + u / 2, pic + 0.55, { color: C.dark, w: 1.5, head: true });
    L.line(s, x + u / 2, pic + 0.91, x + u / 2, pic + 1.09, { color: C.dark, w: 1.5, head: true });
    L.rect(s, x, pic + 1.1, u, 0.32, { fill: C.pale, line: C.gray, text: '4 维', fontSize: F.small, wrap: false });
  });
  L.rect(s, ix(1), pic + 0.56, iw, 0.34, { fill: C.orange, text: '同一腿网络（权重相同）', fontSize: F.small, bold: true, color: C.white });

  // 三：成功率缩略图
  L.pic(s, 'a_minibars.png', ix(2), pic - 0.04, iw, '三种网络的行驶成功率');

  // 四：两个仿真器
  const vw = (iw - 0.1) / 2, vh = vw * 630 / 750;
  [['a_after.jpg', 'Isaac Lab'], ['a_mujoco.jpg', 'MuJoCo']].forEach(([f, t], i) => {
    const x = ix(3) + i * (vw + 0.1);
    L.pic(s, f, x, pic + 0.05, vw, t + ' 仿真画面');
    L.text(s, t, x, pic + 0.05 + vh + 0.03, vw, 0.27, { fontSize: F.small, bold: true, color: C.main, align: 'center' });
  });

  // ── 研究成果 ──
  const n = (t) => ({ text: t, options: { fontSize: 20, bold: true, color: C.orange } }), k = (t, e) => ({ text: t, options: { breakLine: !!e } });
  [[n(String(D.combos.total)), k(' 种失效组合', 1), k('3 个互不重叠的评测集')], [n('1'), k(' 个腿网络控制四条腿', 1), k('同类失效共用一组权重')], [n('11'), k(' 次独立训练', 1), k('每个模型评测 5.5 万回合')], [n('2'), k(' 个仿真器结论一致', 1), k('成功率差 ≤ 1.3 个百分点')]].forEach((t, i) => {
    L.rect(s, cX(i), y3, cw, h3, { fill: C.pale, line: C.main, lw: 1, name: '成果框' });
    L.text(s, t, cX(i), y3, cw, h3, { align: 'center' });
  });
};
