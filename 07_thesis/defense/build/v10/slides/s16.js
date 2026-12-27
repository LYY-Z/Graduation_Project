// 第 16 页（备查页，致谢之后）：奖励函数与训练设置（论文表 4-2、4-3）
module.exports = function (pres, L) {
  const { M } = L, G = L.G;
  const s = L.slide({ nav: null, title: '奖励函数与训练设置', purpose: '给出三种网络共用的奖励函数与 PPO 训练超参数' }), SZ = 16;
  // 公式小标记：_{下标} ^{上标}；变量斜体，exp、cmd、单位、数字与汉字正体
  const it = (t, o) => t.split(/(exp|cmd|[A-Za-zα-ωσ]\u0308?)/).filter(Boolean).map((r) => ({ text: r, options: { ...o, italic: /^(?!exp|cmd|N$)[A-Za-zα-ω]/.test(r) } }));
  const f = (t) => ({ text: t.split(/([_^]\{[^}]*\})/).filter(Boolean).flatMap((q) => { const m = q.match(/^([_^])\{(.*)\}$/); return it(m ? m[2] : q, { fontFace: 'Cambria Math', fontSize: SZ, ...(m ? { [m[1] === '_' ? 'subscript' : 'superscript']: true } : {}) }); }) });
  const left = (t) => ({ text: t, options: { align: 'left' } }), va = (t, v) => ({ text: [{ text: t + ' ', options: { fontSize: SZ } }, { text: v, options: { italic: true, fontFace: 'Cambria Math', fontSize: SZ } }], options: { align: 'left' } });
  const yp = G.y0, hp = G.y1 - yp, w1 = 7.7, w2 = G.w - w1 - G.gap;
  const pa = L.panel(s, { x: G.x, y: yp, w: w1, h: hp, title: '奖励函数' }), pb = L.panel(s, { x: G.x + w1 + G.gap, y: yp, w: w2, h: hp, title: 'PPO 训练超参数' });
  pa.y -= 0.04; pa.h += 0.1; pb.y = pa.y;
  const RH = pa.h / 12, wa = pa.w, xb = pb.x, wb = pb.w, c0 = 2.65, c1 = 3.2;
  L.table(s, [['奖励项（11 项）', '公式', '权重'], ...[
    ['水平线速度跟随', 'exp(−‖v_{xy}^{cmd} − v_{xy}‖^{2} / 0.5^{2})', '+1.0'], ['偏航角速度跟随', 'exp(−(ω_{z}^{cmd} − ω_{z})^{2} / 0.5^{2})', '+0.5'],
    ['竖直速度惩罚', 'v_{z}^{2}', '−2.0'], ['横滚与俯仰角速度惩罚', 'ω_{x}^{2} + ω_{y}^{2}', '−0.05'], ['机身倾斜惩罚', 'n_{x}^{2} + n_{y}^{2}', '−0.1'], ['关节力矩惩罚', 'Σ τ_{j}^{2}，16 个电机', '−1×10^{−5}'],
    ['关节加速度惩罚', 'Σ q̈_{j}^{2}，12 个腿关节', '−2.5×10^{−7}'], ['动作变化率惩罚', '‖a_{t} − a_{t−1}‖^{2}', '−0.01'], ['关节位置越限惩罚', '腿关节越限距离之和', '−10'], ['机身高度偏离惩罚', '(z_{b} − 0.40)^{2}', '−30'], ['不期望接触惩罚', '受力超过 1 N 的部位数', '−1'],
  ].map(([x, y, z]) => [left(x), /受力|越限距离/.test(y) ? y : '', f(z)])], { x: pa.x, y: pa.y, w: wa, colW: [c0, c1, wa - c0 - c1], rowH: Array(12).fill(RH), fontSize: SZ });
  // 公式列用原生公式叠放在空单元格上，上下标位置才正确
  const v = M.v, m = M.t, xy = [v('x'), v('y')], cmd = [m('cmd')], q2 = m('2'), dd = { k: 'acc', c: '\u0308', e: [v('q')] };
  const fx = (row, parts, note) => { const y = pa.y + row * RH, x0 = pa.x + c0, w = c1; if (!note) return L.formula(s, parts, x0, y, w, RH, { fontSize: SZ }); L.formula(s, parts, x0, y, 1.2, RH, { fontSize: SZ, align: 'right' }); L.text(s, note, x0 + 1.4, y, 2.1, RH, { fontSize: SZ }); };
  fx(1, [m('exp(−‖'), M.ss('v', xy, cmd), m(' − '), M.sub('v', xy), M.sup(m('‖'), q2), m('/'), M.sup(m('0.5'), q2), m(')')]);
  fx(2, [m('exp(−('), M.ss('ω', 'z', cmd), m(' − '), M.sub('ω', 'z'), M.sup(m(')'), q2), m('/'), M.sup(m('0.5'), q2), m(')')]);
  fx(3, [M.ss('v', 'z', q2)]); fx(4, [M.ss('ω', 'x', q2), m(' + '), M.ss('ω', 'y', q2)]); fx(5, [M.ss('n', 'x', q2), m(' + '), M.ss('n', 'y', q2)]);
  fx(6, [m('Σ'), M.ss('τ', 'j', q2)], '16 个电机'); fx(7, [m('Σ'), M.ss(dd, 'j', q2)], '12 个腿关节');
  fx(8, [m('‖'), M.sub('a', 't'), m(' − '), M.sub('a', [v('t'), m('−1')]), M.sup(m('‖'), q2)]); fx(10, [m('('), M.sub('z', 'b'), m(' − 0.40'), M.sup(m(')'), q2)]);
  L.table(s, [['超参数', '取值'], ['并行环境数', '4096'], ['每环境采样步数', '24'], ['每次迭代更新', '5 周期 × 4 小批量'], ['初始学习率', f('1×10^{−3}')], ['KL 散度目标', '0.01'], [va('折扣因子', 'γ'), '0.99'], [va('GAE 参数', 'λ'), '0.95'], [va('裁剪系数', 'ε'), '0.2'], ['熵系数', '0.01'], ['优化器', 'Adam'], ['主 / 长训练迭代', '10000 / 23500']].map((r, i) => (i ? [typeof r[0] === 'string' ? left(r[0]) : r[0], r[1]] : r)),
    { x: xb, y: pa.y, w: wb, colW: [1.85, wb - 1.85], rowH: Array(12).fill(RH), fontSize: SZ });
  L.conclude(s, ['三种网络采用相同的奖励函数与超参数，主要实验训练 ', L.num('1 万'), ' 次迭代']);
};
