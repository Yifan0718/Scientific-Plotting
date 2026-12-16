#!/usr/bin/env node
// Optional rebuild of the offline reader. Requires Node.js, marked and Pandoc.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';
import {spawnSync} from 'node:child_process';

const require=createRequire(import.meta.url);
let marked;
try { ({marked}=await import('marked')); }
catch (err) {
  if (!process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES) throw err;
  ({marked}=await import(pathToFileURL(require.resolve('marked', {paths:[process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES]})).href));
}
// Store equations as native MathML in the finished HTML: no CDN or runtime script.
const mathCache=new Map();
let mathRenderCount=0, mathOption;
function mathml(tex,display){
  mathRenderCount++;
  const key=(display?'display:':'inline:')+tex;
  if(mathCache.has(key))return mathCache.get(key);
  if(!mathOption){
    const help=spawnSync('pandoc',['--help'],{encoding:'utf8',windowsHide:true});
    if(help.error||help.status!==0)throw new Error('Install Pandoc to rebuild the offline handbook equations. The supplied HANDBOOK.html already includes them.');
    mathOption=help.stdout.includes('--math-method')?'--math-method=mathml':'--mathml';
  }
  const delimiter=display?'$$':'$';
  const result=spawnSync('pandoc',['--from=markdown+tex_math_dollars','--to=html5',mathOption,'--fail-if-warnings'],{
    input:delimiter+tex+delimiter,encoding:'utf8',windowsHide:true,maxBuffer:1024*1024
  });
  const match=result.stdout?.match(/<math\b[\s\S]*?<\/math>/);
  if(result.error||result.status!==0||!match)throw new Error('MathML conversion failed for '+tex+': '+(result.stderr||result.error||'no math element'));
  mathCache.set(key,match[0]);return match[0];
}
marked.use({extensions:[
  {name:'displayMath',level:'block',start(src){const i=src.indexOf('$$');return i<0?undefined:i;},
   tokenizer(src){const m=/^\$\$\s*([\s\S]*?)\$\$(?:\n|$)/.exec(src);if(m)return {type:'displayMath',raw:m[0],text:m[1].trim()};},
   renderer(token){return '<div class="math-block">'+mathml(token.text,true)+'</div>\n';}},
  {name:'inlineMath',level:'inline',start(src){const i=src.indexOf('$');return i<0?undefined:i;},
   tokenizer(src){const m=/^\$(?!\$)((?:\\[\s\S]|[^\\$\n])+?)\$(?!\$)/.exec(src);if(m)return {type:'inlineMath',raw:m[0],text:m[1]};},
   renderer(token){return mathml(token.text,false);}}
]});
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const workspaceFlag=process.argv.indexOf('--case-workspace');
const caseWorkspace=workspaceFlag>=0?path.resolve(process.argv[workspaceFlag+1]||''):root;
if(workspaceFlag>=0&&!process.argv[workspaceFlag+1])throw new Error('--case-workspace requires a directory');
const catalogue=JSON.parse(fs.readFileSync(path.join(root,'research/full_paper_library/catalogue.json'),'utf8'));
const strictPaperCount=catalogue.papers.filter(p=>p.strict_core_eligible===true).length;
const currentResearchLabel=strictPaperCount?String(strictPaperCount)+'篇完整精读':'完整论文精读库';
const paths=[
  'README_FIRST.md','HANDOFF_PROMPT.md','AUTHOR_CLAIM_FIDELITY.md',
  'research/full_paper_library/READING_PROTOCOL.md','research/full_paper_library/READING_INDEX.md','research/full_paper_library/formal_material_scope.json',
  'examples/real_paper_reproductions/README.md','examples/real_paper_reproductions/CASE_CONTRACT.md','examples/real_paper_reproductions/CASE_INDEX.md',
  ...fs.readdirSync(path.join(root,'handbook')).filter(p=>p.endsWith('.md')).sort().map(p=>'handbook/'+p),
  ...fs.readdirSync(path.join(root,'prompts')).filter(p=>p.endsWith('.md')).sort().map(p=>'prompts/'+p),
  'templates/README.md','templates/MIXED_PANEL_FILLING_GUIDE.md','tools/README.md','examples/README.md','examples/CAPTION_AND_BODY.md','examples/SMALL_PANEL_CAPTIONS.md',
  'references/paper_figures.md','references/open_source_tools.md','references/community_guidance.md',
  'references/visual_focus_sources.md','references/complex_figures_tex_sources.md','language_guidance/README.md',
  'examples/fig1_paper_suite/README.md','examples/fig1_paper_suite/VALIDATION.md','examples/README_PAPER_PLOTS.md',
  'examples/contribution_focus/PAPER_README.md','examples/qualitative_grid/PAPER_README.md','ci/README.md',
  'examples/architecture_compositor/README.md','examples/architecture_compositor/outputs/CAPTION_AND_BODY.md',
  'examples/contribution_focus/README.md','examples/contribution_focus/outputs/CAPTION_AND_BODY.md',
  'examples/qualitative_grid/README.md','examples/manuscript_extensions/README.md',
  'references/community_styles_sizes.md','references/community_quantitative_sizes.md','references/community_general_sources.md','references/community_specialized_sources.md','references/SOURCES.md',

  'references/typography/font_research.md','references/fig1_patterns/FIG1_PATTERNS_RESEARCH.md',


  'examples/semantic_comics/README.md',
  'templates/SEMANTIC_STORYBOARD_CARD.md','templates/SEMANTIC_OBJECT_LEDGER.md','templates/FONT_DECISION_CARD.md',
  'research/v1_4_expansion/README.md','research/v1_4_expansion/PAPER_ATLAS_62.md','research/v1_4_expansion/TECHNICAL_SOURCES.md',
  'research/v1_4_expansion/group_a/RESEARCH.md','research/v1_4_expansion/group_a/FONT_FINDINGS.md',
  'research/v1_4_expansion/group_b/RESEARCH.md','research/v1_4_expansion/group_b/EXTRAS.md','research/v1_4_expansion/group_b/FONT_FINDINGS.md',
  'research/v1_4_expansion/group_c/RESEARCH.md','research/v1_4_expansion/group_c/FONT_FINDINGS.md',


  ...['research/full_paper_library/SYNTHESIS_FOR_FIGURE_WORKFLOW.md'].filter(p=>fs.existsSync(path.join(root,p)))
];
const idFor=p=>'doc-'+p.replace(/[^a-zA-Z0-9]/g,'-');
for(let i=paths.length-1;i>=0;i--){if(!fs.existsSync(path.join(root,paths[i])))paths.splice(i,1);}
const included=new Set(paths);
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const titleOf=p=>fs.readFileSync(path.join(root,p),'utf8').split('\n').find(s=>s.startsWith('# ')).slice(2);
const groups=[['入口',paths.slice(0,3)],['制作与验收',paths.filter(p=>p.startsWith('handbook/'))],['执行提示词',paths.filter(p=>p.startsWith('prompts/'))],['模板与示例',paths.filter(p=>/^(templates|tools|examples)\//.test(p))],['证据与来源',paths.filter(p=>/^(references|research|provenance|language_guidance)\//.test(p))]];
const nav=groups.map(([label,ps])=>'<div class="nav-group"><strong>'+label+'</strong>'+ps.map(p=>'<a href="#'+idFor(p)+'">'+esc(titleOf(p))+'</a>').join('')+'</div>').join('');
// The compact distribution retains some full articles inside its offline reader.
const bundledReader=path.join(root,'HANDBOOK.html');
const archived=new Map();
if(fs.existsSync(bundledReader)){
 const prior=fs.readFileSync(bundledReader,'utf8');
 for(const m of prior.matchAll(/<article\b[^>]*\bid="([^"]+)"[^>]*>[\s\S]*?<\/article>/g))archived.set(m[1],m[0]);
}
let body='';
for(const p of paths) {
  const raw=fs.readFileSync(path.join(root,p),'utf8');
  if(raw.length<650 && raw.includes('HANDBOOK.html#') && archived.has(idFor(p))){
    body+=archived.get(idFor(p));continue;
  }
  let html=marked.parse(raw,{gfm:true});
  // Scope explicit anchors so a paper card retains a precise offline target.
  html=html.replace(/\bid="([^"]+)"/g,(_,id)=>'id="'+idFor(p)+'--'+id+'"');
  const headingCounts=new Map();
  html=html.replace(/<(h[1-6])>([\s\S]*?)<\/\1>/g,(_,tag,inside)=>{
    const base=inside.replace(/<[^>]*>/g,'').replace(/&amp;/g,'&').replace(/&quot;/g,'"').toLowerCase().replace(/[^\p{L}\p{N}_\-\s]/gu,'').replace(/\s+/g,'-');
    const n=headingCounts.get(base)||0;headingCounts.set(base,n+1);
    return '<'+tag+' id="'+idFor(p)+'--'+base+(n?'-'+n:'')+'">'+inside+'</'+tag+'>';
  });
  html=html.replace(/href="([^"]*)"/g,(all,href)=>{
    if(/^(https?:|mailto:)/.test(href))return all;
    if(href.startsWith('#'))return 'href="#'+idFor(p)+'--'+href.slice(1)+'"';
    const [local,fragment]=href.split('#');
    const normalized=path.posix.normalize(path.posix.join(path.posix.dirname(p),local));
    return 'href="'+(included.has(normalized)?'#'+idFor(normalized)+(fragment?'--'+fragment:''):esc(normalized+(fragment?'#'+fragment:'')))+'"';
  });
  html=html.replace(/src="([^"]*)"/g,(all,src)=>{
    if(/^(data:|https?:)/.test(src))return all;
    const normalized=path.posix.normalize(path.posix.join(path.posix.dirname(p),decodeURIComponent(src)));
    const local=path.resolve(root,normalized), relative=path.relative(root,local);
    if(relative.startsWith('..')||path.isAbsolute(relative))throw new Error('Image outside handbook: '+src);
    const ext=path.extname(local).toLowerCase();
    const mime={'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.svg':'image/svg+xml','.webp':'image/webp'}[ext];
    if(!mime||!fs.existsSync(local))throw new Error('Missing or unsupported handbook image: '+normalized);
    return 'src="data:'+mime+';base64,'+fs.readFileSync(local).toString('base64')+'"';
  });
  html=html.replace(/<table>/g,'<div class="table-wrap" tabindex="0"><table>').replace(/<\/table>/g,'</table></div>');
  html=html.replace(/<(\/?)(h[1-6])([^>]*)>/g,(_,slash,h,attrs)=>'<'+slash+'h'+Math.min(6,Number(h[1])+1)+attrs+'>');
  body+='<article id="'+idFor(p)+'"><div class="source-label">'+esc(p)+'</div>'+html+'</article>';
}
function preview(rel,caption){
  const imageRoot=rel.startsWith('examples/real_paper_reproductions/')?caseWorkspace:root;
  let imagePath=path.join(imageRoot,rel);

  const image=fs.readFileSync(imagePath).toString('base64');
  return '<figure><img src="data:image/png;base64,'+image+'" alt="'+esc(caption)+'"><figcaption>'+esc(caption)+'</figcaption></figure>';
}
const registry=JSON.parse(fs.readFileSync(path.join(root,'examples/real_paper_reproductions/CASE_REGISTRY.json'),'utf8'));
const showcase=[
  ['M05','BYOL：在线与目标分支的对应、参数更新与梯度路径'],
  ['M24','Sketch-RNN：序列编码与逐步笔画生成'],

  ['M26','视觉交流：实际对象与信息传递'],
  ['Q10','完整定量图：面板、坐标与系列的对应'],
  ['V01','完整定性图：原始结果、分组与标签']
];
const previewItems=showcase.map(([id,label])=>{
  const c=registry.cases.find(x=>x.case_id===id);
  if(!c)throw new Error('Missing showcase case '+id);
  return [c.native_figure_pdf.replace(/\.pdf$/,'.png'),id+' · '+label+'。来源与完整案例见案例索引。'];
});
const previews=previewItems.map(([rel,caption])=>preview(rel,caption)).join('');
const html='<!doctype html>\n<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>科研绘图 AI 完整工作流与质量验收手册</title><style>'+`
.math-block{overflow-x:auto;margin:20px 0;padding:10px 0}.math-block math{margin:0 auto}math{font-size:1em}annotation{display:none}
:root{--ink:#172630;--muted:#576972;--line:#d9e1e5;--accent:#145f7a;--paper:#fff;--soft:#f2f6f7}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:20px}body{margin:0;color:var(--ink);background:var(--paper);font:16px/1.85 system-ui,-apple-system,"Segoe UI","Noto Sans CJK SC","Microsoft YaHei",sans-serif}a{color:var(--accent);text-underline-offset:3px;overflow-wrap:anywhere}a:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid #cc8f24;outline-offset:3px}aside{position:fixed;inset:0 auto 0 0;width:272px;overflow:auto;padding:22px 19px;border-right:1px solid var(--line);background:#f8fafb}aside .brand{font-size:18px;font-weight:750;line-height:1.5;margin-bottom:16px}aside p{font-size:12px;color:var(--muted);line-height:1.65}aside a{display:block;padding:6px 0;font-size:13px;line-height:1.6;text-decoration:none}aside a:hover{text-decoration:underline}.nav-group{margin:20px 0}.nav-group strong{font-size:12px;color:var(--muted);letter-spacing:.08em}main{margin-left:272px;max-width:1300px;padding:52px 52px 90px}.hero{border-bottom:2px solid var(--ink);padding:0 0 28px;margin-bottom:36px}.eyebrow{font-size:13px;letter-spacing:.08em;color:var(--muted)}h1{font-size:34px;line-height:1.45;margin:12px 0}h2{font-size:26px;line-height:1.5;margin:18px 0}h3{font-size:21px;line-height:1.5;margin-top:30px}h4,h5,h6{font-size:17px;margin-top:26px}p,ul,ol{margin:14px 0}li{margin:6px 0}article{border-top:1px solid var(--line);padding:30px 0 42px;overflow-wrap:anywhere}.source-label{color:var(--muted);font:12px/1.5 ui-monospace,monospace}pre{padding:18px;background:var(--soft);border:1px solid var(--line);border-radius:5px;overflow:auto;font:13px/1.7 ui-monospace,monospace}code{font-family:ui-monospace,monospace;font-size:.88em}p code,li code,td code{background:var(--soft);padding:1px 4px;border-radius:3px}.table-wrap{overflow-x:auto;margin:20px 0}table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.75}th,td{padding:11px 13px;vertical-align:top;border:1px solid var(--line);min-width:90px}th{background:var(--soft);font-weight:700;text-align:left}blockquote{border-left:3px solid #8faebc;margin:20px 0;padding:0 20px;color:#324b58}figure{margin:26px 0 42px}img{max-width:100%;height:auto;display:block;border:1px solid var(--line)}figcaption{font-size:13px;color:var(--muted);margin-top:9px}.note{border-left:3px solid var(--accent);padding:10px 18px;background:var(--soft)}footer{color:var(--muted);font-size:13px;border-top:1px solid var(--line);padding-top:20px}button{font:inherit;background:white;border:1px solid var(--line);border-radius:4px;padding:6px 12px;cursor:pointer}#toc-toggle{display:none}.back{display:block;text-align:right;font-size:13px}
@media(max-width:1000px){aside{width:230px}main{margin-left:230px;padding:36px 28px}h1{font-size:30px}}
@media(max-width:760px){aside{position:static;width:auto;max-height:none;border-right:0;border-bottom:1px solid var(--line);padding:16px 22px}aside .brand{margin:0}#toc-toggle{display:block;margin-top:10px}#toc{display:none}#toc.open{display:block}aside p{margin:6px 0}main{margin:0;padding:28px 20px}h1{font-size:27px}h2{font-size:23px}body{font-size:16px}th,td{min-width:140px;padding:9px}article{padding-top:24px}}
@media print{aside{display:none}main{margin:0;max-width:none;padding:0}body{font-size:10pt;line-height:1.65}article{break-before:page}h1{font-size:24pt}h2{font-size:18pt}h3{font-size:13pt}.table-wrap{overflow:visible}table{font-size:8.5pt}th,td{min-width:0;padding:6px}pre{white-space:pre-wrap;overflow:visible}a{color:inherit}figure{break-inside:avoid}.hero{border-bottom:1px solid #555}}
`+'</style></head><body><aside><div class="brand">科研绘图 AI<br>制作与质量验收</div><p>1217 · v1.5<br>'+currentResearchLabel+' · 完整原图复现<br>制作流程、提示词与可编辑示例</p><button id="toc-toggle" type="button" aria-controls="toc" aria-expanded="false">展开目录</button><nav id="toc" aria-label="文档目录">'+nav+'<a href="#visual-examples">真实论文案例</a></nav></aside><main><header class="hero"><div class="eyebrow">SCIENTIFIC FIGURES · AUTHOR-FAITHFUL PRODUCTION</div><h1>从研究问题到论文终稿</h1><p>语义手绘、结构草图、简笔画、标准框图、数据图与真实图像；覆盖大小版面、图标、图例、图注和正文的制作与验收。</p><p class="note">忠实呈现作者确定的主张、方法、结果与重点；把布局、字体、数据和图文对应做好。最终复现计数以冻结版本后的干净重建与三轮独立实图验收记录为准。</p><p>本页可离线阅读。完整论文逐图分析见 <a href="RESEARCH_LIBRARY.html">研究阅读库</a>，成图与稿件见 <a href="CASE_GALLERY.html">整图案例画廊</a>；可编辑模板、源码、图文和实际验收记录随包提供。</p></header>'+body+'<article id="visual-examples"><h2>真实论文案例</h2>'+previews+'</article><footer>主手册完整保留在handbook/；执行指令在HANDOFF_PROMPT.md。本文件不预填任何新论文的验收结果。</footer></main><script>const b=document.getElementById("toc-toggle"),n=document.getElementById("toc");b.addEventListener("click",()=>{const v=n.classList.toggle("open");b.setAttribute("aria-expanded",String(v));b.textContent=v?"收起目录":"展开目录";});</script></body></html>';
fs.writeFileSync(path.join(root,'HANDBOOK.html'),html);
console.log(JSON.stringify({output:'HANDBOOK.html',included_documents:paths.length,strict_full_papers:strictPaperCount,showcase_image_root:caseWorkspace,footer_previews:previewItems.length,embedded_image_count:(html.match(/src="data:image/g)||[]).length,mathml_expressions:mathRenderCount,unique_mathml_expressions:mathCache.size,pandoc_math_option:mathOption,bytes:Buffer.byteLength(html)}));
