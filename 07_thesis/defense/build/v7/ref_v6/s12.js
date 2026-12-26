// 第 12 页：4.4 对照、消融与鲁棒性验证（论文 5.5、5.6 节）
module.exports = function (pres, L) {
  const { C, F, G, D, NET } = L;
  const s = L.slide({ nav: 3, title: '4.4 对照、消融与鲁棒性验证' });
  const [a, b, c] = L.cols([1, 1, 1], undefined, 0.427);
  const bold = (t) => ({ text: t, options: { bold: true, color: C.dark } });
  const cmp = (o, rows) => L.table(s, [['较对称（百分点）', '2 个', '3 个'], ...rows.map(([t, u]) => [t, bold(L.pp(u.k2.diff)), bold(L.pp(u.k3.diff))])], { ...o, colW: [2.06, 0.75, 0.75].map((v) => v * o.w / 3.56), fontSize: 16 });

  const p = L.panel(s, { ...a, title: '对照与消融' });
  const sub = (t, y) => { L.rect(s, p.x, y, p.w, 0.32, { fill: C.light, text: t, bold: true, color: C.dark, name: '小标题' }); };
  const ih = p.w * 1.7 / 3.56, gp = p.h - 2 * (0.38 + ih);
  sub('统一输入后，共享网络仍更高', p.y); L.pic(s, 'b_fair.png', p.x, p.y + 0.38, p.w, '统一输入对称网络与共享网络');
  sub('取消前后换位后，成功率下降', p.y + 0.38 + ih + gp); L.pic(s, 'b_ablation.png', p.x, p.y + 0.76 + ih + gp, p.w, '完整共享网络与取消前后换位');

  const q = L.panel(s, { ...b, title: '泛化' }), vh = q.w * 612 / 1024;
  L.video(s, 'mujoco', q.x, q.y, q.w, vh, { name: '视频MuJoCo', descr: 'MuJoCo 中共享网络失效 3 个电机的行驶画面', dur: 11000 });
  L.text(s, 'MuJoCo：共享网络，失效 3 个电机', q.x, q.y + vh + 0.05, q.w, 0.28, { fontSize: F.small, color: C.sub, align: 'center' });
  const ty = q.y + vh + 0.44;
  cmp({ x: q.x, y: ty, w: q.w, rowH: [0.36, 0.36, 0.36] }, [['测试集 ' + D.combos.test_total + ' 类', D.test_set.compare], ['MuJoCo', D.mujoco.diff]].map(([t, u]) => [t, u.k2.diff ? u : { k2: { diff: u.k2 }, k3: { diff: u.k3 } }]));
  L.rect(s, q.x, ty + 1.2, q.w, q.y + q.h - ty - 1.2, { fill: C.pale, text: 'MuJoCo 中直接部署，未重新训练', name: '说明底' });

  const r = L.panel(s, { ...c, title: '在线检测' });
  NET.forEach((n, i) => { const x = r.x + i * 1.2; L.line(s, x, r.y + 0.14, x + 0.24, r.y + 0.14, { color: n.color, w: 3 }); L.text(s, n.name, x + 0.3, r.y, 0.9, 0.28, { fontSize: F.small }); });
  const dh = L.pic(s, 'b_delay_small.png', r.x, r.y + 0.36, r.w, '失效标志延迟下的行驶成功率 / %');
  const dy = r.y + 0.36 + dh + 0.08;
  cmp({ x: r.x, y: dy, w: r.w, rowH: [0.36, 0.36] }, [['检测器闭环', D.flag_checks.detector]]);
  const ky = dy + 0.84, kh = r.y + r.h - ky, kw = (r.w - 0.12) / 2;
  [['检出率', '> 99.9%'], ['检出延迟中位数', D.detector.delay_median_s[0] + ' s']].forEach(([t, v], i) => {
    const x = r.x + i * (kw + 0.12); L.rect(s, x, ky, kw, kh, { fill: C.pale, name: '指标底' });
    L.text(s, t, x, ky + 0.08, kw, 0.3, { align: 'center' }); L.text(s, v, x, ky + 0.4, kw, kh - 0.48, { align: 'center', fontSize: 22, bold: true, color: C.orange });
  });
  L.conclude(s, '更换失效组合、仿真器和失效标志来源后，共享网络均保持领先');
};
