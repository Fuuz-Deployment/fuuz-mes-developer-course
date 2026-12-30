// Text corrections for the session slides. The slides have no other source than the app itself.
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));

const EDITS = [
  ['3', 'notes', /filling line, from the common\s+Fuuz simulation suite\./, 'filling line. The simulators run\nin Fuuz Kojo.'],
  ['5', 'notes', /The order matters:[\s\S]*?\n\n/, "The order matters: the course\npackage first, because MES Core and Line 1's plant data are in it and every course record hangs off that plant\nmodel; then Fuuz Kojo, the gateway and the simulators' packages, which bring in the machines; then your own module.\n\n"],
  ['8', 'notes', /A Fuuz enterprise is your company[\s\S]*?(?=Inside one\s+application)/, 'Fuuz is organized from the top down: environment, enterprise, instance, application, edge.\nThe environment is the top level: Build, QA and Production, and each enterprise has its own. Below it sit your\nenterprise, then the instance, then your application, and at the edge the gateways and devices at the plant. An\ninstance is a single site or factory. For an application that serves the whole enterprise, it is a virtual site.\nYour MES is an application, with its own users and data.\n\n'],
  ['25', 'trainer', /from the suite's launch panel \(`http:\/\/localhost:7990`\)/, 'in Kojo (`http://localhost:4880`)'],
  ['40', 'notes', /its own JSON/, 'its own tag names'],
  ['57', 'trainer', /start it from the launch panel if it is stopped/, 'start it in Kojo if it is stopped'],
  ['61', 'trainer', /each learner's email in an AndonReason's responders, /, ''],
  ['65', 'notes', /, placed with one Screen Widget, the only change you make to the control panel\. The call/, '. You place the widget in an Application Substitute, your own copy of the control panel. Fuuz opens it in place of\nthe original, which stays as it came. The call'],
  ['65', 'notes', /reads priorities and responders from Core's AndonReason\. Supervisors/, "reads priorities from Core's AndonReason. A new call also goes to a notification channel, Andon Calls, which emails its\nrecipients a link that opens that call. Adding a responder means adding a recipient, not changing a flow. Supervisors"],
  ['66', 'notes', /function, the reason tiles in the control panel's Andon sheet and the board\./, "function, the Andon Calls notification channel with yourself as a recipient, the reason tiles in a substitute of the\ncontrol panel, and the board."],
  ['66', 'notes', /for two presses, flashing on acknowledge, off on resolve\./, 'for two presses. The link in the email opens the call; the light flashes on acknowledge and goes off on resolve.'],
  ['66', 'trainer', /No email: the learner's address is not in the reason's responders\./, 'No email: the learner is not a recipient of the Andon Calls channel, or Send Email is off on it.'],
];
const IMAGES = { 5: 's005.webp', 8: 's008.webp', 36: 's036.webp', 65: 's065.webp', 66: 's066.webp' };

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
