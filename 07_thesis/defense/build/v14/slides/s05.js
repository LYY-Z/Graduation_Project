// 第 5 页：2.2 研究内容与技术路线（论文 1.3 节、2.2–2.4 节、第 3–5 章）。技术基础为已有方法；本文工作四项前后依赖，用箭头连接
module.exports = function (pres, L) {
  const { C, G } = L;
  const s = L.slide({ nav: 1, title: '2.2 研究内容与技术路线' });
  const lw = 0.92, x0 = G.x + lw + 0.1, W = G.x + G.w - x0, gap = 0.4, cw = (W - 3 * gap) / 4, cX = (i) => x0 + i * (cw + gap);
  const h = [0.66, 0.78, 1.72, 0.76], y = [G.y0, G.y0 + 0.78, G.y0 + 2.0, G.y1 - 0.76];
  const br = (t) => t.map((q, i) => ({ text: q, options: { breakLine: i < t.length - 1 } }));
  [['研究', '目标'], ['技术', '基础'], ['本文', '工作'], ['解决的', '问题']].forEach((t, i) => { L.rect(s, G.x, y[i], lw, h[i], { fill: C.main, name: '层名' }); L.text(s, br(t), G.x, y[i], lw, h[i], { bold: true, color: C.white, align: 'center' }); });
  L.rect(s, x0, y[0], W, h[0], { fill: C.light, line: C.main, fontSize: 20, bold: true, color: C.dark, name: '研究目标', text: '1–4 个电机突然失效后，由同一控制策略使 Go2-W 尽可能保持直立并继续行驶' });

  const g3 = 0.3, bw = (W - 2 * g3) / 3;
  [['PPO 强化学习算法', '限制每次策略更新的幅度'], ['GRAM 上下文自适应框架', '环境参数编码为隐变量供策略调整'], ['Isaac Lab 并行仿真平台', '4096 个环境并行训练']].forEach(([t, d], i) => L.rect(s, x0 + i * (bw + g3), y[1], bw, h[1], { fill: C.main3, wrap: false, color: C.dark, name: '已有方法', text: [{ text: t, options: { bold: true, breakLine: true } }, { text: d, options: { fontSize: 16 } }] }));
  L.block(s, x0 + W / 2, (y[1] + h[1] + y[2]) / 2, { dir: 'down', len: 0.3, th: 0.6 });

  const hh = 0.72;
  [[['Go2-W', '平台适配'], ['执行器、观测、', '动作、奖励适配'], ['已有框架如何用于', '轮足机器人']],
    [['电机失效建模'], ['零力矩失效模型，', '训练中随机注入'], ['如何描述电机失效，', '并用于策略训练']],
    [['腿间参数共享', '策略网络'], ['四条腿共用腿网络，', '观测与失效标志对齐'], ['如何用同一策略', '应对多种失效组合']],
    [['评测方法与', '实验验证'], ['行驶成功率，', '三种网络对比，', '跨仿真器与在线检测'], ['如何评价行驶能力，', '结论是否稳定']]].forEach(([t, d, q], i) => {
    const x = cX(i), me = i === 2, c = me ? C.orange : C.main, lwd = me ? 2.25 : 1;
    L.rect(s, x, y[2], cw, h[2], { line: c, lw: lwd, name: '版块框' });
    L.rect(s, x, y[2], cw, hh, { fill: c, name: '版块标题底' });
    L.rect(s, x, y[2], 0.46, hh, { fill: me ? C.orange : C.dark, color: C.white, bold: true, fontSize: 22, text: String(i + 1), name: '序号' });
    L.text(s, br(t), x + 0.46, y[2], cw - 0.46, hh, { bold: true, color: C.white, align: 'center', wrap: false });
    L.text(s, br(d), x, y[2] + hh, cw, h[2] - hh, { align: 'center', wrap: false });
    if (i < 3) L.block(s, x + cw + gap / 2, y[2] + h[2] / 2, { len: 0.28, th: 0.38 });
    L.block(s, x + cw / 2, (y[2] + h[2] + y[3]) / 2, { dir: 'down', len: 0.22, th: 0.34, color: c });
    L.rect(s, x, y[3], cw, h[3], { fill: C.pale, line: c, lw: lwd, name: '问题框' }); L.text(s, br(q), x, y[3], cw, h[3], { align: 'center', wrap: false });
  });
  L.tag(s, '创新点 1、2', cX(2) + cw - 1.4, y[2] - 0.34, 1.4, 0.34, { fill: C.dark });
  L.conclude(s, '在已有框架上完成平台适配与失效建模，核心是腿间参数共享策略网络');
};
