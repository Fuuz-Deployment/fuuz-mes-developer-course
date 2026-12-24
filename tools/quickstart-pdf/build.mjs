// Builds QUICKSTART.pdf, the illustrated learner quick start, from QUICKSTART.md and annotated screenshots.
//
//   cd tools/quickstart-pdf && npm install && node build.mjs
//
// The text comes from QUICKSTART.md, so the PDF and the Markdown never disagree: each "### N. Title" section becomes a
// step, its checkbox lines become numbered actions, and the paragraphs after them become "Good to know" notes.
// annotations.yaml places the screenshots (shots/, captured at 1440x900) and draws the callouts on them: a numbered
// box points at the control for that step's action of the same number, a plain box highlights something to check,
// and `spotlight: true` dims the rest of the shot. Coordinates are pixels of the screenshot as captured.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join, dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
import YAML from 'yaml';
import { marked } from 'marked';

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, '../..');
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const OUT = process.argv[2] ? resolve(process.argv[2]) : join(ROOT, 'QUICKSTART.pdf');
const ann = YAML.parse(readFileSync(join(HERE, 'annotations.yaml'), 'utf8'));
const md = readFileSync(join(ROOT, 'QUICKSTART.md'), 'utf8').replace(/\r\n/g, '\n');

const font = (pkg, w) => pathToFileURL(join(HERE, 'node_modules/@fontsource', pkg, 'files', `${pkg}-latin-${w}-normal.woff2`)).href;
const asset = (f) => pathToFileURL(join(HERE, f)).href;
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
// Inline Markdown. Links to repository files read as plain text in print; web links stay as links.
const inline = (s) => marked.parseInline(s.replace(/(?<!!)\[([^\]]+)\]\((?!https?:)[^)]+\)/g, '$1'));
const block = (s) => marked.parse(s.replace(/(?<!!)\[([^\]]+)\]\((?!https?:)[^)]+\)/g, '$1'));

// ---- Split QUICKSTART.md into its parts.
const sections = {};
{
  let key = '_intro';
  for (const line of md.split('\n')) {
    const h2 = line.match(/^## (.+)/); const h3 = line.match(/^### (\d+)\. (.+)/);
    if (h3) key = `step${h3[1]}`, sections[key] = { title: h3[2], body: [] };
    else if (h2) key = h2[1].toLowerCase(), sections[key] = { title: h2[1], body: [] };
    else if (line.startsWith('# ')) continue;
    else (sections[key] ||= { body: [] }).body.push(line);
  }
}
const times = {};
for (const m of md.matchAll(/^\| (\d) \| (.+?) \| (.+?) \|$/gm)) times[m[1]] = { what: m[2], about: m[3] };

// A step body: intro paragraphs, checkbox actions (with their nested lines), then notes.
function parseStep(lines) {
  const intro = []; const actions = []; const notes = [];
  let cur = null; let phase = 'intro'; let para = [];
  const flush = () => { if (para.length) { (phase === 'intro' ? intro : notes).push(para.join('\n')); para = []; } };
  for (const line of lines) {
    const a = line.match(/^- \[ \] (.+)/);
    if (a) { flush(); phase = 'actions'; cur = { text: a[1], sub: [] }; actions.push(cur); continue; }
    if (phase === 'actions' && cur && /^\s{2,}\S/.test(line)) { cur.sub.push(line.replace(/^\s{2}/, '')); continue; }
    if (!line.trim()) { flush(); if (phase === 'actions') cur = null; continue; }
    if (phase === 'actions') phase = 'notes';
    para.push(line);
  }
  flush();
  return { intro, actions, notes };
}

// ---- Screenshots with callouts, as inline SVG over the image.
const VIOLET = '#4E25E2'; const GREEN = '#4BF486';
function shot(s, widthMm) {
  const file = join(HERE, 'shots', s.file);
  if (!existsSync(file)) return `<figure class="shot missing"><div>Screenshot to capture: ${esc(s.file)}</div>${s.caption ? `<figcaption>${inline(s.caption)}</figcaption>` : ''}</figure>`;
  const [W, H] = s.size || ann.defaultSize; // the capture size, in screenshot pixels
  const [cx, cy, cw, ch] = s.crop || [0, 0, W, H];
  const scale = (widthMm * 3.7795) / cw; // CSS px per screenshot px at the printed width
  const u = (px) => px / scale; // a printed size in CSS px, in screenshot px
  const marks = s.marks || [];
  const boxes = marks.filter((m) => m.box).map((m) => m.box);
  let svg = '';
  if (s.spotlight && boxes.length) {
    svg += `<defs><mask id="m-${esc(s.file)}"><rect x="${cx}" y="${cy}" width="${cw}" height="${ch}" fill="white"/>${boxes.map(([x, y, w, h]) => `<rect x="${x - u(3)}" y="${y - u(3)}" width="${w + u(6)}" height="${h + u(6)}" rx="${u(4)}" fill="black"/>`).join('')}</mask></defs>`;
    svg += `<rect x="${cx}" y="${cy}" width="${cw}" height="${ch}" fill="#05050D" fill-opacity="0.42" mask="url(#m-${esc(s.file)})"/>`;
  }
  for (const m of marks) {
    if (!m.box) continue;
    // Keep the box inside the crop, so a full-width row's outline doesn't run off the frame.
    const pad = u(3); const [bx0, by0, bw0, bh0] = m.box;
    const x = Math.max(bx0, cx + pad + u(1)); const y = Math.max(by0, cy + pad + u(1));
    const w = Math.min(bx0 + bw0, cx + cw - pad - u(1)) - x; const h = Math.min(by0 + bh0, cy + ch - pad - u(1)) - y;
    svg += `<rect x="${x - pad}" y="${y - pad}" width="${w + 2 * pad}" height="${h + 2 * pad}" rx="${u(4)}" fill="none" stroke="${m.ok ? '#0E9F55' : VIOLET}" stroke-width="${u(2.2)}"/>`;
    const r = u(9); const side = m.badge || 'left';
    // The number sits just outside the box so it never covers what the box points at; inside the crop's edge if
    // there is no room outside.
    const off = pad + r + u(2);
    let bx = side === 'right' ? x + w + off : side === 'top' ? x + w / 2 : x - off;
    let by = side === 'top' ? y - off : y + Math.min(h / 2, u(14));
    if (bx - r < cx) bx = x + w + off;
    if (bx + r > cx + cw) bx = x - off < cx + r ? x + r + u(2) : x - off;
    if (by - r < cy) by = y + h + off;
    const label = m.n ?? (m.ok ? '✓' : null);
    if (label != null) {
      svg += `<circle cx="${bx}" cy="${by}" r="${r}" fill="${m.ok ? '#0E9F55' : VIOLET}" stroke="white" stroke-width="${u(1.6)}"/>`;
      svg += `<text x="${bx}" y="${by + u(4.1)}" text-anchor="middle" font-family="Space Grotesk" font-weight="700" font-size="${u(11.5)}" fill="white">${esc(label)}</text>`;
    }
    if (m.note) {
      // A short label in a violet tag beside the box: below by default, `note_at: above|right|left` to move it.
      const fs = u(9.5); const tw = m.note.length * fs * 0.56 + u(12); const th = u(17);
      const at = m.note_at || 'below';
      let tx = x - pad; let ty = y + h + pad + u(4);
      if (at === 'above') ty = y - pad - th - u(4);
      if (at === 'right') { tx = x + w + pad + u(6); ty = y + h / 2 - th / 2; }
      if (at === 'left') { tx = x - pad - u(6) - tw; ty = y + h / 2 - th / 2; }
      tx = Math.max(cx + u(2), Math.min(tx, cx + cw - tw - u(2)));
      svg += `<rect x="${tx}" y="${ty}" width="${tw}" height="${th}" rx="${u(3)}" fill="${m.ok ? '#0E9F55' : VIOLET}"/>`;
      svg += `<text x="${tx + u(6)}" y="${ty + th / 2 + fs * 0.36}" font-family="Inter" font-weight="700" font-size="${fs}" fill="white">${esc(m.note)}</text>`;
    }
  }
  const img = `<svg class="frame" viewBox="${cx} ${cy} ${cw} ${ch}" xmlns="http://www.w3.org/2000/svg"><image href="${asset('shots/' + s.file)}" x="0" y="0" width="${W}" height="${H}"/>${svg}</svg>`;
  return `<figure class="shot" style="width:${widthMm}mm">${img}${s.caption ? `<figcaption>${inline(s.caption)}</figcaption>` : ''}</figure>`;
}

// ---- Pages.
const css = `
@font-face{font-family:"Space Grotesk";font-weight:500;src:url(${font('space-grotesk', 500)})}
@font-face{font-family:"Space Grotesk";font-weight:700;src:url(${font('space-grotesk', 700)})}
@font-face{font-family:Inter;font-weight:400;src:url(${font('inter', 400)})}
@font-face{font-family:Inter;font-weight:600;src:url(${font('inter', 600)})}
@font-face{font-family:Inter;font-weight:700;src:url(${font('inter', 700)})}
@page{size:Letter;margin:0}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:10pt/1.45 Inter,sans-serif;color:#05050D}
.page{width:215.9mm;height:279.4mm;position:relative;overflow:hidden;page-break-after:always;padding:16mm 16mm 18mm}
.page:last-child{page-break-after:auto}
.foot{position:absolute;left:16mm;right:16mm;bottom:8mm;display:flex;justify-content:space-between;font-size:7.5pt;color:#6B6B80;border-top:1px solid #E4E0F5;padding-top:2.5mm}
.foot img{height:3.6mm}
h1,h2,h3{font-family:"Space Grotesk";margin:0}
h2{font-size:21pt;font-weight:700;line-height:1.1}
h2 em{font-style:normal;color:${VIOLET}}
h3{font-size:12pt;font-weight:700;margin:5mm 0 2mm}
p{margin:0 0 2.2mm}
code{font:8.6pt "DejaVu Sans Mono",Consolas,monospace;background:#F1EEFD;color:#2A0880;padding:0.2mm 1mm;border-radius:1mm;overflow-wrap:anywhere}
a{color:${VIOLET};text-decoration:none}
strong{font-weight:700}
.eyebrow{font:700 7.5pt Inter;letter-spacing:.14em;text-transform:uppercase;color:${VIOLET};margin-bottom:2mm}
/* cover */
.cover{background:#05050D;color:white;padding:22mm 20mm}
.cover .bg{position:absolute;inset:0;background:url(${asset('brand/bg-geometric.png')}) center/cover;opacity:.16}
.cover>*{position:relative}
.cover .logo{height:9mm}
.cover h1{font-size:44pt;line-height:1.02;font-weight:700;margin:58mm 0 6mm}
.cover h1 em{font-style:normal;color:#8A6DFF}
.cover .lede{font-size:13pt;line-height:1.5;max-width:150mm;color:#D9D4F2}
.cover .meta{position:absolute;left:20mm;right:20mm;bottom:22mm;display:grid;grid-template-columns:repeat(3,1fr);gap:6mm}
.cover .meta div{border-top:1px solid #4E25E2;padding-top:3mm;font-size:9pt;color:#B9B2DC}
.cover .meta b{display:block;font:700 15pt "Space Grotesk";color:white;margin-bottom:1mm}
.cover .eyebrow{color:#8A6DFF}
/* overview */
.road{display:grid;grid-template-columns:repeat(7,1fr);gap:2mm;margin:4mm 0 6mm}
.road div{border:1px solid #E4E0F5;border-radius:3mm;padding:3mm 2.5mm;font-size:8pt;line-height:1.3;min-height:30mm;background:#FBFAFF}
.road b{display:flex;align-items:center;justify-content:center;width:7mm;height:7mm;border-radius:50%;background:${VIOLET};color:white;font:700 10pt "Space Grotesk";margin-bottom:2mm}
.road i{display:block;font-style:normal;color:#6B6B80;margin-top:1.5mm}
ul.need{padding-left:5mm;margin:0 0 3mm}ul.need li{margin-bottom:1.6mm}
.box{border-radius:3mm;padding:3.5mm 4.5mm;margin:3mm 0;font-size:9.2pt}
.box.hq{background:#F1EEFD;border-left:1.2mm solid ${VIOLET}}
.box.note{background:#FFF7E0;border-left:1.2mm solid #F9BF33}
.box.tip{background:#EAFBF1;border-left:1.2mm solid #0E9F55}
.box p:last-child{margin:0}
.box .lbl{font:700 7.5pt Inter;letter-spacing:.12em;text-transform:uppercase;display:block;margin-bottom:1mm}
.key{display:flex;gap:7mm;font-size:8.6pt;align-items:center;margin:2mm 0 0}
.key span{display:inline-flex;align-items:center;gap:2mm}
.key svg{width:7mm;height:5mm}
/* step pages */
.stephead{display:flex;align-items:center;gap:4.5mm;margin-bottom:4mm}
.stephead .num{width:15mm;height:15mm;border-radius:3mm;background:${VIOLET};color:white;font:700 24pt "Space Grotesk";display:flex;align-items:center;justify-content:center;flex:none}
.stephead .time{margin-left:auto;font-size:8.5pt;color:#6B6B80;border:1px solid #E4E0F5;border-radius:10mm;padding:1mm 3.5mm;white-space:nowrap}
.intro{font-size:10pt;color:#2C2C40;margin-bottom:3mm}
ol.actions{list-style:none;padding:0;margin:0 0 3mm;counter-reset:a}
ol.actions>li{position:relative;padding:0 0 0 10mm;margin-bottom:2.6mm;counter-increment:a;min-height:6.5mm}
ol.actions>li:before{content:counter(a);position:absolute;left:0;top:-0.3mm;width:6.5mm;height:6.5mm;border-radius:50%;background:${VIOLET};color:white;font:700 9.5pt/6.5mm "Space Grotesk";text-align:center}
ol.actions>li:after{content:"";position:absolute;left:0;top:-0.3mm}
ol.actions ul{margin:1.2mm 0 0;padding-left:4.5mm}ol.actions ul li{margin-bottom:1mm}
ol.actions .chk{display:inline-block;width:3.2mm;height:3.2mm;border:0.35mm solid #9A93C4;border-radius:0.7mm;margin-right:1.8mm;vertical-align:-0.4mm}
figure.shot{margin:2mm 0 4mm;break-inside:avoid}
figure.shot .frame{display:block;width:100%;height:auto;border-radius:2mm;border:1px solid #D9D4EE;box-shadow:0 1.2mm 4mm rgba(42,8,128,.13)}
figure.shot figcaption{font-size:8.3pt;color:#55556A;margin-top:1.8mm}
figure.missing>div{height:60mm;border:1.5px dashed #B9B2DC;border-radius:2mm;display:flex;align-items:center;justify-content:center;color:#6B6B80}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:5mm}
.pair figure.shot{width:auto!important}
table{border-collapse:collapse;width:100%;font-size:8.8pt;margin:2mm 0 3mm}
th,td{border:1px solid #E4E0F5;padding:1.8mm 2.5mm;text-align:left;vertical-align:top}th{background:#F4F2FD;font-weight:700}
/* readiness */
ul.ready{list-style:none;padding:0;margin:3mm 0}
ul.ready li{display:grid;grid-template-columns:7mm 1fr 18mm;gap:2mm;align-items:start;padding:2.6mm 0;border-bottom:1px solid #EEEAF8;font-size:9.6pt}
ul.ready .chk{width:4.6mm;height:4.6mm;border:0.45mm solid ${VIOLET};border-radius:1mm;margin-top:0.3mm}
ul.ready .st{font-size:8pt;color:#6B6B80;text-align:right}
`;

let pageNo = 1; // the cover is page 1
const foot = () => `<div class="foot"><span>MES Developer Course · Quick start</span><span>Page ${++pageNo} of <span class="total"></span></span></div>`;

const html = [];
// Cover.
const intro = sections._intro.body.join('\n').trim();
html.push(`<section class="page cover"><div class="bg"></div><img class="logo" src="${asset('brand/logo-horizontal-on-midnight.svg')}">
<h1>MES Developer<br>Course Quick <em>Start</em></h1><div class="eyebrow">From a new application to ready for Lab 1</div>
<p class="lede">${inline(intro.split('\n\n')[0].replace(/ \[?GETTING-STARTED\.md.*$/, ''))}</p>
<div class="meta"><div><b>7 steps</b>Each one builds on the one before it</div><div><b>About 2½ hours</b>Most of it is waiting for installs</div><div><b>No coding</b>Clicks, downloads and a few commands to paste</div></div>
<div style="position:absolute;bottom:${ann.coverNoteBottom || 10}mm;left:20mm;font-size:7.5pt;color:#8C86AE">${esc(ann.edition)}</div></section>`);

// Overview: before you start + the seven steps + how to read the screenshots.
{
  const b = sections['before you start'].body.join('\n');
  const [list, ...rest] = b.trim().split(/\n\n(?=\*\*)/);
  const items = list.replace(/^Have these ready:\s*/, '').trim().split('\n').filter((l) => l.startsWith('- ')).map((l) => `<li>${inline(l.slice(2))}</li>`).join('');
  const boxes = rest.map((r) => `<div class="box hq"><p>${inline(r.trim())}</p></div>`).join('');
  const road = Object.entries(times).map(([n, t]) => `<div><b>${n}</b>${esc(t.what)}<i>${esc(t.about)}</i></div>`).join('');
  const k = (stroke, fill, label, txt) => `<span><svg viewBox="0 0 28 20"><rect x="2" y="3" width="24" height="14" rx="2.5" fill="${fill}" stroke="${stroke}" stroke-width="2"/>${label ? `<circle cx="4" cy="6" r="4.5" fill="${stroke}"/><text x="4" y="8.2" font-size="6.5" font-weight="700" fill="white" text-anchor="middle" font-family="Space Grotesk">${label}</text>` : ''}</svg>${txt}</span>`;
  html.push(`<section class="page"><div class="eyebrow">Before you start</div><h2>What You <em>Need</em></h2>
<ul class="need" style="margin-top:4mm">${items}</ul>${boxes}
<h3>The seven steps</h3><div class="road">${road}</div>
<h3>How to read the screenshots</h3>
<p>Every step lists its actions as numbered checkboxes. The screenshots under them carry the same numbers, so <strong>callout 2</strong> points at what you click or type for <strong>action 2</strong>.</p>
<div class="key">${k(VIOLET, 'none', '2', 'Where you act for that action')}${k(VIOLET, 'none', '', 'Something to look at')}${k('#0E9F55', 'none', '✓', 'What success looks like')}</div>
<div class="box tip" style="margin-top:5mm"><span class="lbl">Tip</span><p>Keep this guide open beside your browser and tick each box as you go. If you get stuck, the last box you ticked tells your instructor where to pick up.</p></div>
${foot()}</section>`);
}

// Steps.
for (let n = 1; sections[`step${n}`]; n++) {
  const sec = sections[`step${n}`]; const st = parseStep(sec.body); const a = (ann.steps || {})[n] || {};
  const tables = []; const notes = [];
  for (const x of st.notes) (x.trim().startsWith('|') ? tables : notes).push(x);
  const introTables = st.intro.filter((x) => x.trim().startsWith('|'));
  const introText = st.intro.filter((x) => !x.trim().startsWith('|'));
  const actions = st.actions.map((x) => `<li><span class="chk"></span>${inline(x.text)}${x.sub.length ? block(x.sub.join('\n')) : ''}</li>`).join('');
  const noteHtml = notes.map((x, i) => `<div class="box ${(a.noteKinds || [])[i] || 'note'}"><span class="lbl">${(a.noteKinds || [])[i] === 'tip' ? 'Tip' : 'Good to know'}</span><p>${inline(x)}</p></div>`).join('');
  const figs = (a.shots || []);
  const layout = a.layout || [];
  // Pages for this step: page 1 holds the head, intro and actions, then figures as they fit (annotations.yaml says
  // which figures go on a page with `page: 2`, and `pair: true` sets two side by side).
  const pages = [[]]; for (const f of figs) { const p = (f.page || 1) - 1; (pages[p] ||= []).push(f); }
  const figHtml = (list) => {
    let out = ''; let pair = [];
    for (const f of list) {
      if (f.pair) { pair.push(f); if (pair.length === 2) { out += `<div class="pair">${pair.map((x) => shot(x, 89)).join('')}</div>`; pair = []; } continue; }
      out += shot(f, f.width || 183.9);
    }
    if (pair.length) out += `<div class="pair">${pair.map((x) => shot(x, 89)).join('')}</div>`;
    return out;
  };
  const head = `<div class="stephead"><div class="num">${n}</div><div><div class="eyebrow" style="margin:0 0 1mm">Step ${n} of 7</div><h2>${esc(sec.title)}</h2></div><div class="time">About ${esc(times[n]?.about || '')}</div></div>`;
  pages.forEach((list, i) => {
    let body = '';
    if (i === 0) body = head + introText.map((x) => `<p class="intro">${inline(x)}</p>`).join('') + introTables.map(block).join('') + `<ol class="actions">${actions}</ol>` + (a.notesFirst ? noteHtml : '');
    else body = `<div class="eyebrow">Step ${n} · ${esc(sec.title)}, continued</div>`;
    body += figHtml(list || []);
    if (i === pages.length - 1) body += tables.map(block).join('') + (a.notesFirst ? '' : noteHtml);
    html.push(`<section class="page">${body}${foot()}</section>`);
  });
}

// Readiness check.
{
  const b = sections['readiness check'].body.join('\n').trim();
  const lead = b.split('\n\n')[0];
  const items = [...b.matchAll(/^- \[ \] (.+?)(?: \((step \d)\))?\.?$/gm)].map((m) => `<li><span class="chk"></span><span>${inline(m[1])}</span><span class="st">${esc(m[2] || '')}</span></li>`).join('');
  const after = b.split('\n\n').slice(-1)[0];
  html.push(`<section class="page"><div class="eyebrow">Readiness check</div><h2>Ready for <em>Session 1</em></h2><p class="intro" style="margin-top:4mm">${inline(lead)}</p>
<ul class="ready">${items}</ul><div class="box tip"><span class="lbl">Next</span><p>${inline(after)}</p></div>${foot()}</section>`);
}

const doc = `<!doctype html><html lang="en"><meta charset="utf-8"><title>MES Developer Course Quick Start</title><style>${css}</style><body>${html.join('\n')}
<script>document.querySelectorAll('.total').forEach(e=>e.textContent=${pageNo})</script></body></html>`;
const tmp = join(HERE, '.quickstart.html'); writeFileSync(tmp, doc);
const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto(pathToFileURL(tmp).href, { waitUntil: 'networkidle' });
await page.evaluate(() => document.fonts.ready);
await page.pdf({ path: OUT, preferCSSPageSize: true, printBackground: true });
await browser.close();
console.log(`${OUT}: ${pageNo} pages`);
