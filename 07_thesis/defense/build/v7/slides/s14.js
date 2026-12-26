// 第 14 页（备 2）：奖励函数与训练超参数（论文表 4-2、4-3）
module.exports = function (pres, L) {
  const { C, G } = L;
  const s = L.slide({ nav: null, title: '奖励函数与训练超参数', purpose: '三种策略网络的训练算法、奖励函数与失效采样相同' }), SZ = 18;
  // 公式小标记：_{下标} ^{上标}；变量斜体，exp、cmd、单位、数字与汉字正体
  const it = (t, o) => t.split(/(exp|cmd|[A-Za-zα-ωσ]\u0308?)/).filter(Boolean).map((r) => ({ text: r, options: { ...o, italic: /^(?!exp|cmd|N$)[A-Za-zα-ω]/.test(r) } }));
  const f = (t) => ({ text: t.split(/([_^]\{[^}]*\})/).filter(Boolean).flatMap((q) => { const m = q.match(/^([_^])\{(.*)\}$/); return it(m ? m[2] : q, { fontFace: 'Cambria Math', fontSize: SZ, ...(m ? { [m[1] === '_' ? 'subscript' : 'superscript']: true } : {}) }); }) });
  const left = (t) => ({ text: t, options: { align: 'left' } }), va = (t, v) => ({ text: [{ text: t + ' ', options: { fontSize: SZ } }, { text: v, options: { italic: true, fontFace: 'Cambria Math', fontSize: SZ } }], options: { align: 'left' } });
  const [a, b] = L.cols([8.0, 4.233], { ...L.area(), h: 7.02 - G.y0 }, 0.2), RH = (a.h - 0.56) / 12;
  const p = L.panel(s, { ...a, title: '奖励函数（11 项）' }), q = L.panel(s, { ...b, title: 'PPO 超参数' });
  L.table(s, [['项目', '公式', '权重'], ...[
    ['水平线速度跟随', 'exp(−‖v_{xy}^{cmd} − v_{xy}‖^{2} / σ_{r}^{2})，σ_{r} = 0.5', '+1.0'], ['偏航角速度跟随', 'exp(−(ω_{z}^{cmd} − ω_{z})^{2} / σ_{r}^{2})，σ_{r} = 0.5', '+0.5'],
    ['竖直速度惩罚', 'v_{z}^{2}', '−2.0'], ['横滚与俯仰角速度惩罚', 'ω_{x}^{2} + ω_{y}^{2}', '−0.05'], ['机身倾斜惩罚', 'n_{x}^{2} + n_{y}^{2}', '−0.1'], ['关节力矩惩罚', 'Σ τ_{j}^{2}，16 个电机', '−1×10^{−5}'],
    ['关节加速度惩罚', 'Σ q̈_{j}^{2}，12 个腿关节', '−2.5×10^{−7}'], ['动作变化率惩罚', '‖a_{t} − a_{t−1}‖^{2}', '−0.01'], ['关节位置越限惩罚', '腿关节越限距离之和', '−10'], ['机身高度偏离惩罚', '(z_{b} − 0.40)^{2}', '−30'], ['不期望接触惩罚', '受力超过 1 N 的部位数', '−1'],
  ].map(([x, y, z]) => [left(x), f(y), f(z)])], { x: p.x, y: p.y, w: p.w, colW: [2.52, 3.95, p.w - 6.47], rowH: Array(12).fill(RH), fontSize: SZ });
  L.table(s, [['项目', '取值'], ['并行环境数', '4096'], ['每环境采样步数', '24'], ['每次迭代更新', '5 周期 × 4 小批量'], ['初始学习率', f('1×10^{−3}')], ['KL 散度目标', '0.01'], [va('折扣因子', 'γ'), '0.99'], [va('GAE 参数', 'λ'), '0.95'], [va('裁剪系数', 'ε'), '0.2'], ['熵系数', '0.01'], ['优化器', 'Adam'], ['主 / 长训练迭代', '10000 / 23500']].map((r, i) => (i ? [typeof r[0] === 'string' ? left(r[0]) : r[0], r[1]] : r)),
    { x: q.x, y: q.y, w: q.w, colW: [1.83, q.w - 1.83], rowH: Array(12).fill(RH), fontSize: SZ });
};
