// 第 11 页：4.2 失效场景示例（论文 5.3 节示例回合）。只保留失效 3 个电机一例，视频通栏
module.exports = function (pres, L) {
  const { C, F, G, NET } = L, n = (t, o) => ({ text: t, options: { ...o } });
  const s = L.slide({ nav: 3, title: '4.2 失效场景示例' });
  L.text(s, [n('同时失效：'), n('左前髋、左前小腿、左后小腿', { bold: true, color: C.red }), n('　指令速度约 1.0 m/s')], 6.6, 0.95, G.x + G.w - 6.6, 0.36, { align: 'right', wrap: false });
  const k = G.w / 1920, VH = 480 * k, hh = 0.44, y1 = G.y0 + hh, y2 = y1 + VH + 0.12, h2 = G.y1 - y2;
  L.video(s, '../v8/b_k3', G.x, y1, G.w, VH, { name: '视频失效3个', descr: '示例回合：失效 3 个电机，自左至右为整机、对称、共享网络', dur: 12600 });
  [['0.34', '明显减速'], ['0.17', '明显减速'], ['0.87', '继续行驶']].forEach(([v, t], i) => { const x = G.x + i * 650 * k, w = 620 * k, c = NET[i].color; L.tag(s, NET[i].name, x, G.y0, w, hh, { fill: c, fontSize: 20 }); L.rect(s, x, y2, w, h2, { fill: C.pale, line: c, lw: 1.5, wrap: false, name: '结果', text: [n(v, { fontSize: 32, bold: true, color: i ? c : C.sub }), n(' m/s', { bold: true, breakLine: true }), n('失效后' + t)] }); });
  L.conclude(s, '相同失效条件下，共享网络仍能以接近指令的速度继续行驶');
};
