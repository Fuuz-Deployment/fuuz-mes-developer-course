// Prints the six session study guides, one slide with its narration per page, from the walkthrough app's flows.
// Trainer cues are left out, because learners read these.
//
//   node tools/walkthrough-app/study-guides.mjs <new.json from build.mjs> <folder>
import { createRequire } from 'node:module'; import fs from 'node:fs'; import { pathToFileURL as U, fileURLToPath } from 'node:url'; import { join, resolve, dirname } from 'node:path';
const Q=resolve(dirname(fileURLToPath(import.meta.url)),'../quickstart-pdf')+'/'; const [src,out]=process.argv.slice(2).map((p)=>p&&resolve(p));
if(!src||!out){console.error('Usage: node study-guides.mjs <new.json> <folder>');process.exit(1);}
const rq=createRequire(Q+'x.js'); const mk=await import(rq.resolve('marked')); const M=mk.marked||mk.default?.marked||mk.default; const {chromium}=createRequire(import.meta.url)('playwright');
let d; (function find(n){ if(d) return; if(typeof n==='string'){ if(n.length>1e5&&/^\s*[[{]/.test(n)){ try{ find(JSON.parse(n)); }catch{} } } else if(n&&typeof n==='object'){ if(Array.isArray(n.slides)&&n.slides[0]?.notes!==undefined) d=n.slides; else Object.values(n).forEach(find); } })(JSON.parse(fs.readFileSync(src,'utf8')));
if(!d) throw new Error('No slides in '+src); d.sort((a,b)=>a.number-b.number);
const f=(p,w)=>U(`${Q}node_modules/@fontsource/${p}/files/${p}-latin-${w}-normal.woff2`).href; fs.mkdirSync(out,{recursive:true});
const css=`@page{size:Letter;margin:0}@font-face{font-family:SG;font-weight:700;src:url(${f('space-grotesk',700)})}@font-face{font-family:Inter;font-weight:400;src:url(${f('inter',400)})}@font-face{font-family:Inter;font-weight:700;src:url(${f('inter',700)})}
*{box-sizing:border-box}body{margin:0;font:11pt/1.55 Inter;color:#05050D;-webkit-print-color-adjust:exact}section{width:215.9mm;height:279.4mm;padding:16mm 16mm 0;position:relative;break-after:page;overflow:hidden}section:last-child{break-after:auto}
.k{font-size:8pt;letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:#4E25E2;margin-bottom:4mm}.s{display:block;width:183.9mm;height:103.44mm;border:.3mm solid #DDD8F2;border-radius:2mm}
h2{font:700 17pt/1.2 SG;margin:8mm 0 3mm}p{margin:0 0 3.2mm;max-width:165mm}code{font:9.5pt "DejaVu Sans Mono",monospace;background:#F1EEFD;color:#2A0880;padding:.2mm 1mm;border-radius:1mm}
footer{position:absolute;left:16mm;right:16mm;bottom:10mm;border-top:.3mm solid #DDD8F2;padding-top:3mm;font-size:8pt;color:#6B6B80;display:flex;justify-content:space-between;align-items:center}footer img{height:4mm}`;
const b=await chromium.launch();
for(let n=1;n<=6;n++){ const s=d.filter(x=>+x.session==n); const name=s[0].title;
 const h=`<!doctype html><html lang=en><meta charset=utf-8><title>Session ${n} study guide</title><style>${css}</style>`+s.map((x,i)=>`<section><div class=k>Session ${n} study guide · ${name}</div><img class=s alt="Slide ${i+1}: ${x.title.replace(/"/g,'&quot;')}" src="${x.image}"><h2>${M.parseInline(x.title)}</h2>${M.parse(x.notes)}<footer><img alt=Fuuz src="${U(Q+'brand/logo-horizontal.svg').href}"><span>Fuuz Certified MES Developer · Session ${n}</span><span>${i+1} of ${s.length}</span></footer></section>`).join('');
 const t=join(out,`.guide-${n}.html`); fs.writeFileSync(t,h); const p=await b.newPage(); await p.goto(U(t).href,{waitUntil:'networkidle'}); await p.evaluate(()=>document.fonts.ready);
 const bad=await p.evaluate(()=>[...document.querySelectorAll('section')].map((s,i)=>[i+1,s.querySelector('footer').offsetTop-(s.querySelector('footer').previousElementSibling.offsetTop+s.querySelector('footer').previousElementSibling.offsetHeight)]).filter(x=>x[1]<12)); const imgs=await p.evaluate(()=>[...document.images].filter(i=>!i.naturalWidth).length);
 await p.pdf({path:`${out}/Session ${n} study guide.pdf`,preferCSSPageSize:true,printBackground:true,tagged:true}); console.log(n,s.length,'overflow',JSON.stringify(bad),'broken images',imgs); await p.close(); fs.rmSync(t); if(bad.length||imgs) process.exitCode=1;}
await b.close();
