// 总装：node build.js [输出文件名] [页号 …]。默认装入 slides/ 下全部 sNN.js，输出到 defense/
const path = require('path'), fs = require('fs');
const L = require('./lib.js');
const { pres, P, THEME, EA } = L;
const args = process.argv.slice(2), only = args.filter((a) => /^\d+$/.test(a)).map(Number), name = args.find((a) => /\.pptx$/.test(a)) || '答辩PPT_v20.pptx';
const OUT = path.isAbsolute(name) ? name : path.join(P.DIR, name);
const files = fs.readdirSync(path.join(__dirname, 'slides')).filter((f) => /^s\d+\.js$/.test(f)).sort().filter((f) => !only.length || only.includes(parseInt(f.slice(1), 10)));

const SCRIPT = {}, sf = path.join(P.DIR, '讲稿_v20.md');
if (fs.existsSync(sf)) fs.readFileSync(sf, 'utf8').split(/^## /m).forEach((b) => { const m = b.match(/^第 (\d+) 页[^\n]*\n([\s\S]*?)(?:\n---|$)/); if (m) SCRIPT[+m[1]] = m[2].replace(/\*\*/g, '').trim(); });

(async () => {
  for (const f of files) {
    const n = parseInt(f.slice(1), 10), k = pres.slides.length;
    require('./slides/' + f)(pres, L);
    if (pres.slides.length !== k + 1) throw new Error(f + ' 应当恰好生成一页');
    if (SCRIPT[n]) pres.slides[k].addNotes(SCRIPT[n]);
    pres.slides[k]._slideNum = k + 1;
  }
  await pres.writeFile({ fileName: OUT });
  await require(path.join(process.env.PPTX_SKILL, 'scripts', 'apply_theme.js')).applyTheme(OUT, THEME);
  const JSZip = require(require.resolve('jszip', { paths: [require.resolve('pptxgenjs')] }));
  const zip = await JSZip.loadAsync(fs.readFileSync(OUT));
  // 主题中文字体
  let th = await zip.file('ppt/theme/theme1.xml').async('string');
  th = th.replace(/<a:ea typeface="[^"]*"\/>/g, `<a:ea typeface="${EA}"/>`).replace(/<a:font script="Hans" typeface="[^"]*"\/>/g, `<a:font script="Hans" typeface="${EA}"/>`);
  zip.file('ppt/theme/theme1.xml', th);
  let nf = 0, nv = 0;
  for (const f of Object.keys(zip.files).filter((n) => /^ppt\/slides\/slide\d+\.xml$/.test(n))) {
    let x = await zip.file(f).async('string');
    x = x.replace(/baseline="-40000"/g, 'baseline="-20000"');   // 文字下标上移，避免压到下一行
    // 公式：换成原生公式，文本版留作兼容显示
    for (const q of L._.formulas) x = x.replace(/<p:sp>(?:(?!<\/p:sp>)[\s\S])*<\/p:sp>/g, (sp) => {
      if (!sp.includes(`name="${q.name}"`)) return sp;
      nf++;
      const nat = sp.replace(/(<a:lstStyle\/>|<a:lstStyle><\/a:lstStyle>)[\s\S]*<\/p:txBody>/, (_, a) => a + q.xml + '</p:txBody>');
      if (nat === sp) throw new Error('公式替换失败 ' + q.name);
      return `<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"><mc:Choice xmlns:a14="http://schemas.microsoft.com/office/drawing/2010/main" Requires="a14">${nat}</mc:Choice><mc:Fallback>${sp}</mc:Fallback></mc:AlternateContent>`;
    });
    // 视频：进页自动播放、循环、静音
    const vs = L._.videos.filter((q) => x.includes(`name="${q.name}"`));
    if (vs.length) {
      const T = [], N = [];
      let id = 3;
      vs.forEach((v, i) => {
        const vid = 901 + L._.videos.indexOf(v);
        x = x.replace(new RegExp(`<p:cNvPr id="\\d+" name="${v.name}"[^>]*>`), (m) => `<p:cNvPr id="${vid}" name="${v.name}" descr="${v.descr}"${m.endsWith('/>') ? '/>' : '>'}`);
        const tgt = `<p:tgtEl><p:spTgt spid="${vid}"/></p:tgtEl>`;
        T.push(`<p:par><p:cTn id="${id++}" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="${i ? 'withEffect' : 'afterEffect'}"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="${id++}" dur="${v.dur}" fill="hold"/>${tgt}</p:cBhvr></p:cmd></p:childTnLst></p:cTn></p:par>`);
        N.push([tgt, v]); nv++;
      });
      const a = id++, b = id++;
      const nodes = N.map(([tgt]) => `<p:video><p:cMediaNode vol="80000" mute="1"><p:cTn id="${id++}" repeatCount="indefinite" fill="hold" display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn>${tgt}</p:cMediaNode></p:video>`).join('');
      const nav = (e, t) => `<p:${t}CondLst><p:cond evt="${e}" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:${t}CondLst>`;
      x = x.replace('</p:sld>', `<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst><p:par><p:cTn id="${a}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst><p:par><p:cTn id="${b}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>${T.join('')}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn>${nav('onPrev', 'prev')}${nav('onNext', 'next')}</p:seq>${nodes}</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing></p:sld>`);
    }
    zip.file(f, x);
  }
  if (nf !== L._.formulas.length || nv !== L._.videos.length) throw new Error(`公式 ${nf}/${L._.formulas.length} 视频 ${nv}/${L._.videos.length}`);
  // 版式中的图片说明默认是本机路径，改为通用说明
  for (const f of Object.keys(zip.files).filter((n) => /^ppt\/slide(Layout|Master)s\/[^/]+\.xml$/.test(n))) zip.file(f, (await zip.file(f).async('string')).replace(/descr="[A-Za-z]:[^"]*"/g, 'descr="深圳技术大学校徽"'));
  for (const n of Object.keys(zip.files)) if (zip.files[n].dir) delete zip.files[n];
  fs.writeFileSync(OUT, await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));
  console.log(OUT, files.join(' '), (fs.statSync(OUT).size / 1e6).toFixed(1) + ' MB', '公式', nf, '视频', nv);
})().catch((e) => { console.error(e); process.exit(1); });
