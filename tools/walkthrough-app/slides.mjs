// Text corrections for the session slides. The slides have no other source than the app itself.
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));

const EDITS = [
  ['3', 'notes', /filling line, from the common\s+Fuuz simulation suite\./, 'filling line. The simulators run\nin Fuuz Kojo.'],
  ['5', 'notes', /The order matters:[\s\S]*?\n\n/, "The order matters: the course\npackage first, because MES Core and Line 1's plant data are in it and every course record hangs off that plant\nmodel; then Fuuz Kojo, the gateway and the simulators' packages, which bring in the machines; then your own module.\n\n"],
  ['25', 'trainer', /from the suite's launch panel \(`http:\/\/localhost:7990`\)/, 'in Kojo (`http://localhost:4880`)'],
  ['40', 'notes', /its own JSON/, 'its own tag names'],
  ['57', 'trainer', /start it from the launch panel if it is stopped/, 'start it in Kojo if it is stopped'],
];
const IMAGES = { 5: 's005.webp', 36: 's036.webp' };

export function correctSlides(slides) {
  const by = Object.fromEntries(slides.map((s) => [String(s.number), s]));
  for (const [n, field, from, to] of EDITS) {
    const key = field in by[n] ? field : Object.keys(by[n]).find((k) => k.startsWith(field));
    if (from.test(by[n][key])) by[n][key] = by[n][key].replace(from, () => to);
    else if (!String(by[n][key]).includes(to.trim().split('\n').pop())) throw new Error(`Slide ${n}: the ${field} text to correct was not found`);
  }
  for (const [n, file] of Object.entries(IMAGES)) by[n].image = 'data:image/webp;base64,' + readFileSync(join(HERE, 'slides', file)).toString('base64');
  return slides;
}
