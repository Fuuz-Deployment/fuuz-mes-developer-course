// Rolling test history for Line 1 (MES Developer Course Test Data package).
// Builds the last 7 days of machine states, good counts, scrap with reasons and andon calls, and 14 days of
// per-shift OEE, from a fixed pseudo-random timeline: the same machine and half hour always get the same
// state, so every run creates only what is missing and never duplicates a record.
// Input: the "Get Line 1 And Test Records" query. Output: the records to create or update.
const SLOT = 30 * 60000;                    // one state per machine per half hour
const DAYS = 7, OEE_DAYS = 14, DRIVEN_HOURS = 8;
const now = Date.now();
const since = Math.floor(now / 86400000) * 86400000 - DAYS * 86400000;
const nodes = k => (($[k] || {}).edges || []).map(e => e.node);
const have = k => new Set(nodes(k).map(n => n.id));
const haveStates = have('workunitStateHistory'), haveProd = have('productionHistory'), haveOee = have('oeeShiftResult');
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

// Shifts come from Plant 1's schedules: DTSTART (UTC) and a duration per daily event.
const shifts = nodes('scheduleEvent').map(ev => {
  const rule = typeof ev.rrule === 'string' ? ev.rrule : JSON.stringify(ev.rrule);
  const m = /DTSTART[^:]*:\d{8}T(\d{2})(\d{2})(\d{2})/.exec(rule);
  return m && { scheduleId: ev.scheduleId, offset: ((+m[1]) * 3600 + (+m[2]) * 60 + (+m[3])) * 1000,
                length: seconds(ev.duration) * 1000 };
}).filter(Boolean);
function shiftAt(t) {
  for (const s of shifts) {
    for (const back of [0, 1]) {
      const start = Math.floor(t / 86400000) * 86400000 - back * 86400000 + s.offset;
      if (t >= start && t < start + s.length) return { scheduleId: s.scheduleId, start, day: iso(start).slice(0, 10) };
    }
  }
  return { scheduleId: shifts.length ? shifts[0].scheduleId : null, start: t, day: iso(t).slice(0, 10) };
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
const out = { states: [], production: [], oee: [], calls: [], resolve: [], workunits: [] };
const lastSlot = Math.floor(now / SLOT) * SLOT;          // the half hour in progress
for (const wu of units) {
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
    if (callType) {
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
  // Point the machine at its current test state, unless someone is running it for real.
  const cur = wu.currentStateHistory;
  const driven = cur && !String(cur.id).startsWith('TEST-') && Date.parse(cur.occurAt) > now - DRIVEN_HOURS * 3600000;
  if (current && !driven && (!cur || cur.id !== current.id))
    out.workunits.push({ id: wu.id, currentStateHistoryId: current.id });

  // OEE per finished shift over 14 days, from the same timeline (the hourly rollup writes the same numbers).
  const oeeFrom = Math.floor(now / 86400000) * 86400000 - OEE_DAYS * 86400000;
  for (let day = oeeFrom - 86400000; day < now; day += 86400000) {
    for (const s of shifts) {
      const ws = day + s.offset, we = ws + s.length, date = iso(ws).slice(0, 10);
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
out.total = out.states.length + out.production.length + out.oee.length + out.calls.length + out.resolve.length + out.workunits.length;
return out;
