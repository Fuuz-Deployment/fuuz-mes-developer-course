// Line 1 sample history, shared by the Course Data flows (Starter package) and Test 01 (Test Data package).
// Builds the last 7 days of machine states, good counts and scrap with reasons, and, where the options ask
// for them, andon calls and 14 days of per-shift OEE, from a fixed pseudo-random timeline: the same machine
// and half hour always get the same state, so a run creates only what is missing and never duplicates a record.
// Every record it writes has an id that starts with TEST-.
// Options ($state.context.options):
//   mode   load    add what is missing up to now (at least the last 7 days), and drop sample rows older than 30 days
//          more    the same, with one more week of history before the oldest sample row (at most 30 days)
//          reset   delete every sample state and count, then load a fresh 7 days up to now
//          remove  delete every sample state and count
//   oee, andon     also write OeeShiftResult and AndonCall rows (the Test Data package; learners build these)
// Every state but each machine's last gets its end time and duration.
// Input: the "Get Line 1 And Sample Records" query. Output: the records to delete, create or update.
const opt = Object.assign({ mode: 'load', oee: false, andon: false }, ($state && $state.context && $state.context.options) || {});
const SLOT = 30 * 60000;                    // one state per machine per half hour
const DAY = 86400000, DAYS = 7, MAX_DAYS = 30, OEE_DAYS = 14, ANDON_DAYS = 7, DRIVEN_HOURS = 8;
const now = Date.now();
const today = Math.floor(now / DAY) * DAY;
const nodes = k => (($[k] || {}).edges || []).map(e => e.node);
const oldStates = nodes('workunitStateHistory'), oldProd = nodes('productionHistory');
// The window: the last 7 days, or back to the oldest sample row if "more" reached further; "more" adds a week.
const oldest = oldStates.reduce((m, r) => Math.min(m, Math.floor(Date.parse(r.occurAt) / DAY) * DAY), today - DAYS * DAY);
const since = Math.max(today - MAX_DAYS * DAY,
  opt.mode === 'reset' ? today - DAYS * DAY : opt.mode === 'more' ? oldest - DAYS * DAY : oldest);
// reset and remove start from nothing; load and more keep what is there and drop what is older than the window
const keep = opt.mode === 'load' || opt.mode === 'more';
const drop = r => !keep || Date.parse(r.occurAt) < since;
const out = { states: [], close: [], production: [], oee: [], calls: [], resolve: [], workunits: [], clear: [],
              deleteStates: oldStates.filter(drop).map(r => r.id), deleteProduction: oldProd.filter(drop).map(r => r.id) };
const gone = new Set(out.deleteStates);
const haveStates = new Set(oldStates.filter(r => !drop(r)).map(r => r.id));
const haveProd = new Set(oldProd.filter(r => !drop(r)).map(r => r.id));
const haveOee = new Set(nodes('oeeShiftResult').map(n => n.id));
const calls = nodes('andonCall');
const haveCalls = new Set(calls.map(c => c.id));

// Deterministic random number in [0, 1) for a key (FNV-1a hash).
function rand(key) {
  let h = 2166136261;
  for (let i = 0; i < key.length; i++) { h ^= key.charCodeAt(i); h = Math.imul(h, 16777619); }
  return ((h >>> 0) % 1000000) / 1000000;
}
function pick(weights, r) {
  const total = Object.values(weights).reduce((a, b) => a + b, 0);
  let x = r * total;
  for (const [k, w] of Object.entries(weights)) { if ((x -= w) < 0) return k; }
  return Object.keys(weights)[0];
}
const stamp = t => new Date(t).toISOString().replace(/[-:]/g, '').slice(0, 13);  // 20261209T1130
const iso = t => new Date(t).toISOString();
function seconds(d) {
  const m = /PT(?:([\d.]+)H)?(?:([\d.]+)M)?(?:([\d.]+)S)?/.exec(d || '') || [];
  return (+(m[1] || 0)) * 3600 + (+(m[2] || 0)) * 60 + (+(m[3] || 0));
}

// Each machine's mix of stops when it isn't running (about one half hour in four).
const STOPS = {
  M1: { Starved: 5, Blocked: 6, Idle: 2, JAM: 3, LOWAIR: 2, SENSOR: 2, MOTOR: 1, GUARD: 1 },
  M2: { Starved: 5, Blocked: 3, Idle: 1, CAPFEED: 5, JAM: 4, SENSOR: 2, MOTOR: 1 },
  M3: { Starved: 6, Blocked: 4, Idle: 1, JAM: 5, GUARD: 2, PLCFAULT: 1, ESTOP: 1 },
  M4: { Starved: 8, Blocked: 3, Idle: 1, SENSOR: 3, JAM: 2 },
};
const SCRAP = {
  M1: { UNDERFILL: 7, DAMAGED: 1 }, M2: { BADCAP: 6, UNDERFILL: 1 },
  M3: { DAMAGED: 6, BADCAP: 1 }, M4: { UNDERFILL: 5, DAMAGED: 2 },
};
const FAULTS = new Set(['JAM', 'LOWAIR', 'SENSOR', 'MOTOR', 'GUARD', 'PLCFAULT', 'ESTOP', 'CAPFEED']);
const CATEGORY = s => s === 'Running' ? 'Running' : s === 'MEETING' ? 'Planned Downtime' : 'Other';
const PRODUCTS = ['SPARK-12', 'SPARK-24', 'STILL-12'];

// Shifts come from Plant 1's schedules: DTSTART and a duration per daily event.
// A shift's rule holds its start as clock time in the application's time zone (the TimeZone setting), the way MES
// Core reads it: DTSTART:20260101T060000Z is 06:00 at the plant, in winter and in summer.
const tz = (((($.setting || {}).edges || [])[0] || {}).node || {}).defaultValue || 'UTC';
const clock = new Intl.DateTimeFormat('en-US', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric',
  day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric' });
function zoneOffset(t) {  // how far the plant's clock is ahead of UTC at time t, in milliseconds
  const p = {};
  clock.formatToParts(new Date(t)).forEach(x => { p[x.type] = +x.value; });
  return Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute, p.second) - Math.floor(t / 1000) * 1000;
}
const localDay = t => new Date(t + zoneOffset(t)).toISOString().slice(0, 10);  // the plant's date at time t
const shifts = nodes('scheduleEvent').map(ev => {
  const rule = typeof ev.rrule === 'string' ? ev.rrule : JSON.stringify(ev.rrule);
  const m = /DTSTART[^:]*:\d{8}T(\d{2})(\d{2})(\d{2})/.exec(rule);
  return m && { scheduleId: ev.scheduleId, time: `${m[1]}:${m[2]}:${m[3]}`, length: seconds(ev.duration) * 1000 };
}).filter(Boolean);
const starts = {};
function startOn(day, s) {  // the moment the plant's clock shows the shift's start on this date
  const key = day + s.time;
  if (!(key in starts)) {
    const wall = Date.parse(`${day}T${s.time}Z`);
    starts[key] = wall - zoneOffset(wall - zoneOffset(wall));
  }
  return starts[key];
}
function shiftAt(t) {
  for (const s of shifts) {
    for (const back of [0, 1]) {
      const day = localDay(t - back * 86400000), start = startOn(day, s);
      if (t >= start && t < start + s.length) return { scheduleId: s.scheduleId, start, day };
    }
  }
  return { scheduleId: shifts.length ? shifts[0].scheduleId : null, start: t, day: localDay(t) };
}

function stateAt(wu, t) {
  const sh = shiftAt(t);
  // A team meeting opens the day shift on most days, on every machine at once.
  if (sh.scheduleId === 'DAY' && t === sh.start && rand('meeting|' + sh.day) < 0.6) return 'MEETING';
  return rand(wu + '|' + t) < 0.76 ? 'Running' : pick(STOPS[wu] || STOPS.M1, rand(wu + '|stop|' + t));
}
function slotCounts(wu, t, ideal) {
  const perf = 0.8 + 0.17 * rand(wu + '|perf|' + t);
  const total = Math.floor(SLOT / 1000 / (ideal || 1.5) * perf);
  const scrap = rand(wu + '|scrap|' + t) < 0.4 ? Math.ceil(total * (0.003 + 0.02 * rand(wu + '|sq|' + t))) : 0;
  return { good: total - scrap, scrap, reason: pick(SCRAP[wu] || SCRAP.M1, rand(wu + '|reason|' + t)) };
}

const units = nodes('workunit');
// A machine pointing at a sample state that is about to go loses its pointer first (a deleted row can't stay current).
for (const wu of units) if (wu.currentStateHistory && gone.has(wu.currentStateHistory.id)) out.clear.push(wu.id);
const lastSlot = Math.floor(now / SLOT) * SLOT;          // the half hour in progress
for (const wu of (opt.mode === 'remove' ? [] : units)) {
  const ideal = seconds(wu.idealDuration) || 1.5;
  let current = null, segment = null;
  const segments = [];
  for (let t = since; t <= lastSlot; t += SLOT) {
    const state = stateAt(wu.id, t);
    // A new state row starts when the state changes, and at the start of the window.
    if (!segment || segment.state !== state) {
      segment = { state, start: t, end: t + SLOT };
      segments.push(segment);
    } else segment.end = t + SLOT;
    if (t < lastSlot && state === 'Running') {    // finished running half hours count production
      const c = slotCounts(wu.id, t, ideal), sh = shiftAt(t);
      const at = t + SLOT - 30000, day = sh.day, product = PRODUCTS[Math.floor(rand('product|' + sh.scheduleId + sh.day) * 3)];
      const base = { workunitId: wu.id, productId: product, occurAt: iso(at), creditedAt: day };
      const gid = `TEST-PH-${wu.id}-${stamp(t)}`, sid = `TEST-SC-${wu.id}-${stamp(t)}`;
      if (!haveProd.has(gid)) out.production.push(Object.assign({ id: gid, quantity: c.good, scrap: false }, base));
      if (c.scrap && !haveProd.has(sid))
        out.production.push(Object.assign({ id: sid, quantity: c.scrap, scrap: true, scrapReasonId: c.reason }, base));
    }
  }
  for (const s of segments) {
    s.id = `TEST-WSH-${wu.id}-${stamp(s.start)}`;
    const sh = shiftAt(s.start);
    if (!haveStates.has(s.id))
      out.states.push({ id: s.id, workunitId: wu.id, occurAt: iso(s.start), scheduleId: sh.scheduleId,
                        modeId: s.state === 'MEETING' ? 'Idle' : 'Production', stateId: s.state,
                        transactionTypeId: 'Mode Change', message: 'Test data' });
    current = s;
    // Andon: most breakdowns call maintenance; some long starves call material handling.
    const callType = FAULTS.has(s.state) && rand('call|' + s.id) < 0.45 ? 'MAINT'
      : s.state === 'Starved' && rand('call|' + s.id) < 0.15 ? 'MATERIAL' : null;
    if (callType && opt.andon && s.start >= now - ANDON_DAYS * DAY) {
      const id = `TEST-AC-${wu.id}-${stamp(s.start)}`, ended = s.end <= now;
      const existing = calls.find(c => c.id === id);
      if (!haveCalls.has(id))
        out.calls.push({ id, workunitId: wu.id, andonReasonId: callType, status: ended ? 'RESOLVED' : 'OPEN',
                         raisedAt: iso(s.start + Math.floor(60000 + 180000 * rand('raise|' + id))),
                         comment: s.state === 'Starved' ? 'Waiting on material' : `Machine stopped: ${s.state}`,
                         resolutionNote: ended ? 'Back running (test data)' : null });
      else if (ended && existing && existing.status !== 'RESOLVED') out.resolve.push(id);
    }
  }
  // A sample state ends when the next one starts; the last one stays open. MES Core's own flow fills in end times
  // too, but it reads 1,000 open rows at a time in no set order, so the sample history doesn't leave it a backlog.
  // Fuuz reads a number in a Duration field as milliseconds.
  // A row that is already closed is only moved if it runs past the next sample state.
  const rows = oldStates.filter(r => !gone.has(r.id) && r.workunitId === wu.id)
    .concat(out.states.filter(r => r.workunitId === wu.id))
    .sort((a, b) => Date.parse(a.occurAt) - Date.parse(b.occurAt));
  rows.slice(0, -1).forEach((r, i) => {
    const end = Date.parse(rows[i + 1].occurAt);
    if (r.endAt && Date.parse(r.endAt) <= end) return;
    const closed = { endAt: iso(end), duration: end - Date.parse(r.occurAt) };
    if (haveStates.has(r.id)) out.close.push(Object.assign({ id: r.id }, closed));
    else Object.assign(r, closed);
  });
  // Point the machine at its current test state, unless someone is running it for real.
  const cur = wu.currentStateHistory;
  const driven = cur && !String(cur.id).startsWith('TEST-') && Date.parse(cur.occurAt) > now - DRIVEN_HOURS * 3600000;
  if (current && !driven && (!cur || cur.id !== current.id || gone.has(cur.id)))
    out.workunits.push({ id: wu.id, currentStateHistoryId: current.id });

  // OEE per finished shift over 14 days, from the same timeline (the hourly rollup writes the same numbers).
  const oeeFrom = Math.floor(now / 86400000) * 86400000 - OEE_DAYS * 86400000;
  for (let day = oeeFrom - 86400000; opt.oee && day < now; day += 86400000) {
    for (const s of shifts) {
      const date = iso(day).slice(0, 10), ws = startOn(date, s), we = ws + s.length;
      const id = `${wu.id}_${s.scheduleId}_${date}`;
      if (ws < oeeFrom || we > now || haveOee.has(id)) continue;
      let planned = 0, run = 0, good = 0, scrap = 0;
      for (let t = ws; t < we; t += SLOT) {
        const st = stateAt(wu.id, t);
        if (CATEGORY(st) === 'Planned Downtime') planned += SLOT / 1000;
        if (st === 'Running') { run += SLOT / 1000; const c = slotCounts(wu.id, t, ideal); good += c.good; scrap += c.scrap; }
      }
      const ppt = Math.max(0, s.length / 1000 - planned), total = good + scrap;
      const availability = ppt > 0 ? Math.min(1, run / ppt) : 0;
      const performance = run > 0 ? Math.min(1, ideal * total / run) : 0;
      const quality = total > 0 ? good / total : 0;
      out.oee.push({ id, workunitId: wu.id, scheduleId: s.scheduleId, shiftDate: date, windowStart: iso(ws), windowEnd: iso(we),
                     plannedProductionSeconds: ppt, downtimeSeconds: Math.max(0, ppt - run), goodCount: good,
                     scrapCount: scrap, idealCycleTimeSeconds: ideal, availability, performance, quality,
                     oee: availability * performance * quality });
    }
  }
}
out.total = out.states.length + out.close.length + out.production.length + out.oee.length + out.calls.length + out.resolve.length +
  out.workunits.length + out.clear.length + out.deleteStates.length + out.deleteProduction.length;
out.summary = opt.mode === 'remove'
  ? `Removed ${out.deleteStates.length} sample states and ${out.deleteProduction.length} sample counts.`
  : `${opt.mode === 'more' ? 'History now starts ' + new Date(since).toISOString().slice(0, 10) + '. ' : ''}${opt.mode === 'reset' ? 'Reset: removed ' + out.deleteStates.length + ' sample states and ' + out.deleteProduction.length +
     ' counts, then added ' : 'Added '}${out.states.length} states and ${out.production.length} counts` +
    (opt.andon ? `, ${out.calls.length} andon calls` : '') + (opt.oee ? `, ${out.oee.length} OEE results` : '') + '.';
return out;
