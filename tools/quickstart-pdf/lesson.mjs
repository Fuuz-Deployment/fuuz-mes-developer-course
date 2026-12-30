// Prints one of the course's Markdown pages as a PDF, for the lessons in Fuuz Academy.
//
//   cd tools/quickstart-pdf && npm install && node lesson.mjs ../../docs/labs/lab-05.md "Lab 5.pdf"
//
// The text comes from the Markdown, so edit the page and print it again; never edit the PDF.
import { readFileSync, writeFileSync, rmSync } from 'node:fs';
import { join, dirname, resolve, relative } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
import { marked } from 'marked';

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, '../..');
const REPO = 'https://github.com/Fuuz-Deployment/fuuz-mes-developer-course/blob/main/';
const { chromium } = createRequire(import.meta.url)('playwright');
const [src, out] = process.argv.slice(2).map((p) => resolve(p));
if (!src || !out) { console.error('Usage: node lesson.mjs <page.md> <out.pdf>'); process.exit(1); }

const font = (pkg, w) => pathToFileURL(join(HERE, 'node_modules/@fontsource', pkg, 'files', `${pkg}-latin-${w}-normal.woff2`)).href;
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const md = readFileSync(src, 'utf8').replace(/\r\n/g, '\n');
const title = md.match(/^# (.+)$/m)[1];
// A link to another file in the repository opens it on GitHub, because the PDF is read on its own.
const body = marked.parse(md.replace(/^# .+$/m, '')
  .replace(/(?<!!)\[([^\]]+)\]\((?!https?:|#)([^)#]+)(#[^)]*)?\)/g, (_, text, path, hash = '') => `[${text}](${REPO}${relative(ROOT, resolve(dirname(src), path)).split('\\').join('/')}${hash})`))
  .replace(/<li><input([^>]*)>/g, '<li class="task"><span class="chk"></span>')
  // Pictures are relative to the page, not to this folder.
  .replace(/(<img[^>]*\ssrc=")(?!https?:|data:)([^"]+)/g, (_, tag, path) => tag + pathToFileURL(resolve(dirname(src), path)).href);

const css = `
@font-face{font-family:"Space Grotesk";font-weight:700;src:url(${font('space-grotesk', 700)})}
@font-face{font-family:Inter;font-weight:400;src:url(${font('inter', 400)})}
@font-face{font-family:Inter;font-weight:700;src:url(${font('inter', 700)})}
*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:10pt/1.5 Inter,sans-serif;color:#05050D}
header{background:#05050D;color:white;border-radius:3mm;padding:8mm 9mm;margin-bottom:6mm}
img{max-width:100%}header img{height:6mm;display:block;margin-bottom:8mm}
h1,h2,h3{font-family:"Space Grotesk";line-height:1.15;break-after:avoid}
h1{font-size:25pt;margin:0}h2{font-size:15pt;color:#4E25E2;margin:7mm 0 2.5mm}h3{font-size:12pt;margin:5mm 0 2mm}
p{margin:0 0 2.6mm}a{color:#4E25E2;text-decoration:none}
ul,ol{margin:0 0 3mm;padding-left:6mm}li{margin-bottom:1.6mm;break-inside:avoid}
p:has(+ul),p:has(+ol),p:has(+table),li:first-child{break-after:avoid}li:last-child{break-before:avoid}
li.task{list-style:none;margin-left:-6mm;padding-left:6mm;position:relative}
.chk{position:absolute;left:0;top:.9mm;width:3.4mm;height:3.4mm;border:.35mm solid #9A93C4;border-radius:.7mm}
code{font:8.5pt "DejaVu Sans Mono",Consolas,monospace;background:#F1EEFD;color:#2A0880;padding:.2mm 1mm;border-radius:1mm;overflow-wrap:break-word}
pre{background:#F1EEFD;border-radius:2mm;padding:3mm 4mm;break-inside:avoid;white-space:pre-wrap}pre code{padding:0;background:none}
blockquote{margin:3mm 0;padding:3mm 4.5mm;background:#F1EEFD;border-left:1.2mm solid #4E25E2;border-radius:2mm;break-inside:avoid}blockquote p:last-child{margin:0}
table{border-collapse:collapse;width:100%;font-size:8.8pt;margin:2mm 0 4mm}tr{break-inside:avoid}
th,td{border:1px solid #E4E0F5;padding:1.8mm 2.5mm;text-align:left;vertical-align:top}th{background:#F4F2FD}
`;
const logo = pathToFileURL(join(HERE, 'brand/logo-horizontal-on-midnight.svg')).href;
const tmp = join(HERE, `.lesson-${process.pid}.html`);
writeFileSync(tmp, `<!doctype html><html lang="en"><meta charset="utf-8"><title>${esc(title)}</title><style>${css}</style><body><header><img src="${logo}" alt="Fuuz"><h1>${marked.parseInline(title)}</h1></header>${body}</body></html>`);
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  await page.goto(pathToFileURL(tmp).href, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: out, format: 'Letter', printBackground: true, displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: `<div style="font:7.5px sans-serif;color:#6B6B80;width:100%;padding:0 16mm;display:flex;justify-content:space-between"><span>MES Developer Course · ${esc(title)}</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>`,
    margin: { top: '14mm', bottom: '17mm', left: '16mm', right: '16mm' } });
} finally { await browser.close(); rmSync(tmp); }
console.log(out);
