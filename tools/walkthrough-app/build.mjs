// Puts the lab steps and slide corrections into an export of the walkthrough app's flows.
//
//   (cd tools/quickstart-pdf && npm install --no-package-lock)
//   node tools/walkthrough-app/build.mjs <exported.json> <new.json>
//
// It changes mesWalkSeed (labs), mesWalkSlideSeed (slides), and the version numbers and old simulator
// names in mesWalkApi and mesWalkCheck. Import and deploy the four together: the app reloads its content
// when the version in mesWalkApi differs from the one on the records.
import { readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { readSteps } from './content.mjs';
import { correctSlides } from './slides.mjs';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const [src, out] = process.argv.slice(2);
if (!src || !out) { console.error('Usage: node build.mjs <exported.json> <new.json>'); process.exit(1); }
const NEW_SHOTS = ['setup__gateway', 'setup__simulators', 'l05__devices', 'l05__run-it'];
const hash = (v) => createHash('sha1').update(JSON.stringify(v)).digest('hex').slice(0, 12);
const doc = JSON.parse(readFileSync(src, 'utf8'));
const source = await readSteps(ROOT);

// Visits every string in the export, and strings that hold JSON of their own.
const visit = (node, fn) => {
  if (Array.isArray(node)) return node.map((v) => visit(v, fn));
  if (node && typeof node === 'object') { for (const k of Object.keys(node)) node[k] = visit(node[k], fn); return node; }
  if (typeof node !== 'string') return node;
  const mine = fn(node); if (mine !== node) return mine;
  if (/^\s*[[{]/.test(node)) {
    let inner; try { inner = JSON.parse(node); } catch { return node; }
    const before = JSON.stringify(inner); const after = JSON.stringify(visit(inner, fn));
    if (after !== before) return after;
  }
  return node;
};
// The content is one JSONata object, plain JSON except for `"input": $`.
const INPUT = /("?input"?\s*:\s*)\$(?=\s*[,}])/;
const open = (text) => { const m = text.match(INPUT); return { m, data: JSON.parse(m ? text.replace(INPUT, () => '"input":"@@INPUT@@"') : text) }; };
const close = ({ m, data }) => { const s = JSON.stringify(data); return m ? s.replace('"@@INPUT@@"', () => '$') : s; };

const versions = {}; const report = { changed: [], fields: null };
const seedLabs = (text) => {
  const o = open(text); const { courses, steps } = o.data; const old = o.data.version;
  const missing = [...Object.keys(source).filter((id) => !steps.some((s) => s.id === id)), ...steps.filter((s) => !source[s.id]).map((s) => s.id)];
  if (missing.length) throw new Error('Steps differ between the app and walkthrough/paths: ' + missing.join(', '));
  report.fields = Object.keys(steps[0]);
  for (const s of steps) {
    const n = source[s.id]; const before = JSON.stringify(s);
    const put = (k, v) => { if (k in s && v !== undefined) s[k] = v; };
    put('number', n.number); put('title', n.fm.title); put('minutes', n.fm.minutes); put('page', n.fm.page); put('deepLink', n.fm.deepLink);
    put('routeConfirmed', n.fm.routeConfirmed); put('shot', n.fm.shot); put('markdown', n.markdown); put('html', n.html);
    if ('nameIt' in s) s.nameIt = typeof s.nameIt === 'string' ? JSON.stringify(n.nameIt) : n.nameIt;
    if (NEW_SHOTS.includes(s.id) && n.shot) s.image = 'data:image/png;base64,' + readFileSync(n.shot).toString('base64');
    if (JSON.stringify(s) !== before) report.changed.push(s.id);
  }
  for (const c of courses) {
    const f = source[`${c.id}__overview`].fm;
    const put = (k, v) => { if (k in c && v !== undefined) c[k] = v; };
    put('title', f.labTitle); put('summary', f.summary); put('checkpoint', f.checkpoint); put('labMinutes', f.labMinutes);
    if (Array.isArray(c.packages)) put('packages', f.packages);
    put('minutes', steps.filter((s) => (s.courseId ?? s.id.split('__')[0]) === c.id).reduce((a, s) => a + s.minutes, 0));
  }
  versions[old] = hash([courses.map(({ contentVersion, version, ...c }) => c), steps]);
  o.data.version = versions[old];
  return close(o).replaceAll(old, versions[old]);
};
const seedSlides = (text) => {
  const o = open(text); const old = o.data.version; correctSlides(o.data.slides);
  versions[old] = hash(o.data.slides.map(({ deckVersion, version, ...s }) => s));
  o.data.version = versions[old];
  return close(o).replaceAll(old, versions[old]);
};
let labs = 0, slides = 0;
visit(doc, (t) => {
  if (t.length < 100000) return t;
  let data; try { ({ data } = open(t)); } catch { return t; }
  if (Array.isArray(data.steps) && data.courses) { labs++; return seedLabs(t); }
  if (Array.isArray(data.slides)) { slides++; return seedSlides(t); }
  return t;
});
if (labs !== 1 || slides !== 1) throw new Error(`Expected one copy of the labs and one of the slides, found ${labs} and ${slides}`);
const TERMS = [
  [/the ((simulation )?suite's )?launch panel \((`?)http:\/\/localhost:7990\/?\3\)/, (...m) => `Kojo (${m[3]}http://localhost:4880${m[3]})`],
  [/from the ((simulation )?suite's )?launch panel/, () => 'in Kojo'],
  [/http:\/\/localhost:7990/, () => 'http://localhost:4880'],
  [/http:\/\/sap-s4hana:8000/, () => 'http://host.docker.internal:8123'],  // What to do when a check in mesWalkCheck fails.
  [/Create WO-LAB3-01 in Core's Work Order Management: /, () => 'Run the lab\'s command in the API Explorer to create WO-LAB3-01 (Core\'s form numbers orders itself): '],
  [/add the standard subscriptions for M1 and M2 \(Name it exactly\), link/, () => 'add the standard subscriptions for M1 and M2 with the lab\'s commands in the API Explorer (the device\'s own form makes ids without dots), link'],
  [/Add subscriptions ending in Line_RejectCount, Line_FaultCode, HMI_Mode on simsLogixL83e, link/, () => 'Run the lab\'s command in the API Explorer to add the subscriptions ending in Line_RejectCount, Line_FaultCode and HMI_Mode to simsLogixL83e, link'],
  [/add the subscriptions cw01\.AcceptCount, cw01\.RejectCount, cw01\.BeltSpeed on the CW01 nodes, then/, () => 'add the subscriptions cw01.AcceptCount, cw01.RejectCount and cw01.BeltSpeed with the lab\'s command in the API Explorer, then'],
  [/from each simulator's Connect to Fuuz page/, () => 'from each simulator\'s Fuuz package tab'],
];
const around = (t, i) => t.slice(Math.max(0, i - 110), i + 130).replace(/\s+/g, ' ');
visit(doc, (t) => {
  if (t.length >= 100000) return t;
  let n = t; for (const [from, to] of Object.entries(versions)) if (from !== to && n.includes(from)) { console.log(`version ${from} -> ${to}: ${n.split(from).length - 1} time(s)`); n = n.replaceAll(from, to); }
  for (const [re, to] of TERMS) for (let m; (m = re.exec(n));) { console.log('was:', around(n, m.index)); n = n.slice(0, m.index) + to(...m) + n.slice(m.index + m[0].length); console.log('now:', around(n, m.index)); }
  return n;
});
// Each changed flow becomes a new version: the next patch number and its own id, so the deployed one stays as it is.
const nextId = (id, seed) => {
  const h = createHash('sha256').update(id + seed).digest('hex');
  if (/^[0-9a-f]{8}-/.test(id)) return `${h.slice(0, 8)}-${h.slice(8, 12)}-4${h.slice(13, 16)}-a${h.slice(17, 20)}-${h.slice(20, 32)}`;
  return id[0] + BigInt('0x' + h).toString(36).slice(-(id.length - 1));
};
const original = JSON.parse(readFileSync(src, 'utf8'));
const flows = (n, found = []) => { if (n && typeof n === 'object') { if (n.flow?.nodes && n.number) found.push(n); else Object.values(n).forEach((v) => flows(v, found)); } return found; };
const before = flows(original);
flows(doc).forEach((v, i) => {
  if (JSON.stringify(v) === JSON.stringify(before[i])) return;
  const number = v.number.replace(/\d+$/, (d) => +d + 1); const id = nextId(v.id, JSON.stringify(v.flow));
  for (const part of [v.flow, v.diagram]) if (part) visit(part, (s) => (s === v.id ? id : s));
  console.log(`${v.flow.name ?? v.dataFlowId ?? 'flow'}: ${v.number} (${v.id}) -> ${number} (${id})`);
  if (v.description) v.description = v.description.replaceAll(v.number, number);
  if (v.diagram) visit(v.diagram, (s) => (s === v.number ? number : s));
  v.flow.version = number; v.number = number; v.id = id; v.flow.id = id;
});
const left = JSON.stringify(doc).replace(/data:image\/[a-z]+;base64,[A-Za-z0-9+/=]+/g, '').match(/.{0,60}(launch panel|localhost:7990|sap-s4hana:8000|labMqttBroker|line1Opcua|sandbox-gw|simulation suite).{0,40}/gi) ?? [];
writeFileSync(out, JSON.stringify(doc));
console.log('step fields:', report.fields.join(', ')); console.log(`${report.changed.length} steps changed:`, report.changed.join(' '));
console.log('versions:', versions); console.log(left.length ? 'STILL THERE:' : 'no old simulator names left', left.slice(0, 20));
