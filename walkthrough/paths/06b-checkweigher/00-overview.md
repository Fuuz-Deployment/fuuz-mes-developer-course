---
lab: "6b"
number: 6.5
optional: true
labTitle: A vendor skid on MQTT
session: 4
day: 4
labMinutes: 45
summary: Map a checkweigher skid's own JSON over MQTT, with no timestamps, a packed alarm word and counters that restart from zero, onto the line standard as M4.
sims: [checkweigher-sim]
packages: [MES Core]
prereqs: [l06.all]
checkpoint: M4 reports counts and stops, the higher-priority alarm wins when two bits are set, and System 02 is unchanged.
title: What you will build
minutes: 2
check: self.read
homework: true
---
A checkweigher came with its own controller and publishes its own JSON on `vendor/cw01/#`:
`{"seq": 1842, "wt": 12.43, "res": "OK", "cnt_ok": 1790, "cnt_rej": 52, "st": "RUN"}` per case, and
`{"st": "STOP", "aw": 5}` as status, where `aw` packs four alarms into one number.

You build `Edge 03 - Vendor Checkweigher Mapper`. It stamps each message with the gateway's time, decodes the alarm
word in priority order, and publishes standard signals for M4.
