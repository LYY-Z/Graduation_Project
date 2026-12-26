// 第 2 页：1 研究背景（论文 1.1、3.1 节）。左：Go2-W 与 16 个电机；右：同一回合失效前后两帧（整机网络，失效电机 0、8、10，素材 defense_v2/V2_k3opp）
const path = require('path');
module.exports = function (pres, L) {
  const { C, F, G, P } = L;
  const s = L.slide({ nav: 0, title: '1 研究背景', claim: '目标：电机突然失效后，同一控制策略尽可能保持直立并继续行驶' });
  const y = 2.1, h = 3.8, cy = y + h + 0.12, ch = 0.6;
  const wL = h * 920 / 740, wF = h * 430 / 560, xB = G.x + G.w - wF, gapA = 1.32, xA = xB - gapA - wF;

  // ── 左：机器人 ──
  L.pic(s, path.join(P.FIG8, 'a_stand.png'), G.x, y, wL, 'Go2-W 轮足机器人');
  const X = (u) => G.x + u / 1000 * wL, Y = (v) => y + v / 1000 * wL;            // 图内坐标以图宽为 1000
  const mark = (t, tx, ty, w, x2, y2) => { L.line(s, X(tx) - 0.05, Y(ty), X(x2), Y(y2), { color: C.main, w: 2 }); L.oval(s, X(x2) - 0.06, Y(y2) - 0.06, 0.12, 0.12, { fill: C.main }); L.text(s, t, X(tx), Y(ty) - 0.17, w, 0.34, { fontSize: 20, bold: true, color: C.dark }); };
  L.line(s, X(405), Y(88), X(455), Y(262), { color: C.main, w: 2 }); L.oval(s, X(455) - 0.06, Y(262) - 0.06, 0.12, 0.12, { fill: C.main }); L.text(s, '髋', X(405) - 0.15, Y(88) - 0.36, 0.3, 0.34, { fontSize: 20, bold: true, color: C.dark });
  mark('大腿', 610, 470, 0.6, 530, 370); mark('小腿', 610, 565, 0.6, 482, 520); mark('轮', 610, 660, 0.3, 428, 690);
  L.text(s, [{ text: 'Go2-W：', options: { fontSize: 24 } }, { text: '16 个电机', options: { fontSize: 32, bold: true } }], G.x, cy, wL, ch, { color: C.dark, align: 'center' });

  // ── 右：失效前 → 失效后 ──
  [['a_fall_before.png', '失效前', xA, C.dark], ['a_fall_after.png', '失效后', xB, C.red]].forEach(([f, t, x, c]) => {
    L.pic(s, path.join(P.FIG8, f), x, y, wF, t + '的仿真画面');
    L.text(s, t, x, cy, wF, ch, { fontSize: 24, bold: true, color: c, align: 'center' });
  });
  L.text(s, 'Isaac Lab 仿真示例回合：失效 3 个电机，红色为对应连杆', xA, cy + ch + 0.06, xB + wF - xA, 0.32, { fontSize: F.small, color: C.sub, align: 'center' });
  const m = xB - gapA / 2, my = y + h / 2 + 0.3;
  L.text(s, [{ text: '电机突然', options: { breakLine: true } }, { text: '失去力矩', options: {} }], m - gapA / 2, my - 1.12, gapA, 0.76, { fontSize: 20, bold: true, color: C.red, align: 'center' });
  L.block(s, m, my, { len: 1.0, th: 0.62, color: C.red });
};
