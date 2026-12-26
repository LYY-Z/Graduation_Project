// 第 13 页：5.1 主要工作与创新点（论文 6.1 节）
module.exports = function (pres, L) {
  const { C, F, G, D } = L;
  const s = L.slide({ nav: 4, title: '5.1 主要工作与创新点' });
  const cs = L.cols([1, 1, 1], { ...L.area(), h: 6.95 - G.y0 }, 0.427), TH = 1.92;
  const col = (i, name, draw, how, eff) => {
    const p = L.panel(s, { ...cs[i], title: '创新点 ' + (i + 1) });
    L.text(s, name.map((t, j) => ({ text: t, options: { breakLine: j < name.length - 1 } })), p.x, p.y - 0.02, p.w, 0.64, { fontSize: 18, bold: true, color: C.dark, align: 'center' });
    const ty = p.y + 0.74; draw(p.x, ty, p.w);
    const y1 = ty + TH + 0.12, hs = [0.72, p.y + p.h - y1 - 0.82];
    [['做法', how, C.main], ['效果', eff, C.orange]].forEach(([t, v, c], j) => {
      const y = y1 + j * 0.82, h = hs[j]; L.rect(s, p.x, y, p.w, h, { fill: C.pale, name: '条目底' }); L.tag(s, t, p.x, y, 0.62, h, { fill: c });
      L.text(s, v.flatMap((r, m) => { const q = (Array.isArray(r) ? r : [r]).map((e) => (typeof e === 'string' ? { text: e, options: {} } : e)); q[q.length - 1] = { ...q[q.length - 1], options: { ...q[q.length - 1].options, breakLine: m < v.length - 1 } }; return q; }), p.x + 0.72, y, p.w - 0.74, h);
    });
  };
  const n = (t) => ({ text: t, options: { bold: true, color: C.dark } });
  col(0, ['多电机失效的建模与', '分层评测方法'], (x, y, w) => L.pic(s, 'b_split.png', x, y, w, '镜像类在各评测集中的分布'),
    ['失效时输出力矩归零，', '按失效电机数分层评测'], [['覆盖 ', n(String(D.combos.total)), ' 种失效组合，'], '三个互不重叠的评测集，', '区分保持直立与继续行驶']);
  col(1, ['观测对齐的腿间参数共享', '策略网络'], (x, y, w) => {
    const g = 0.1, bw = (w - 3 * g) / 4, X = (j) => x + j * (bw + g), LEG = ['左前', '右前', '左后', '右后'];
    LEG.forEach((t, j) => {
      const cx = X(j) + bw / 2;
      L.rect(s, X(j), y, bw, 0.36, { fill: C.white, line: C.main, text: t + '腿', fontSize: 14 }); L.line(s, cx, y + 0.37, cx, y + 0.53, { color: C.dark, w: 1.5, head: true });
      L.line(s, cx, y + 0.89, cx, y + 1.03, { color: C.dark, w: 1.5, head: true }); L.line(s, cx, y + 1.41, cx, y + 1.55, { color: C.dark, w: 1.5, head: true });
      L.rect(s, X(j), y + 1.56, bw, 0.36, { fill: C.white, line: C.main, text: '动作', fontSize: 14 });
    });
    L.rect(s, x, y + 0.54, w, 0.35, { fill: C.light, line: C.main, text: '观测与失效标志对齐到各腿视角' }); L.rect(s, x, y + 1.04, w, 0.37, { fill: C.orange, color: C.white, bold: true, text: '同一个腿网络（共用参数）' });
  }, ['观测对齐到各腿视角，', '四条腿共用一个腿网络'], ['失效 2、3 个电机时较对称', ['网络高 ', n('8、10'), ' 个百分点；'], '所需训练迭代更少']);
  col(2, ['面向 Go2-W 的训练评测系统', '与跨仿真器、在线检测验证'], (x, y, w) => {
    const bw = (w - 0.12) / 2, ih = bw * 498 / 600;
    [['b_isaac.jpg', 'Isaac Lab'], ['b_mujoco.jpg', 'MuJoCo']].forEach(([f, t], j) => { const X = x + j * (bw + 0.12); L.pic(s, f, X, y + 0.02, bw, t + ' 中的机器人'); L.rect(s, X, y + 0.02 + ih, bw, 0.36, { fill: C.main, color: C.white, bold: true, text: t }); });
  }, ['Isaac Lab 训练与评测，', 'MuJoCo 与检测器验证'], ['两仿真器成功率相差不超过', [n('1.3'), ' 个百分点；检测器闭环较'], ['对称网络高 ', n('8、11'), ' 个百分点']]);
};
