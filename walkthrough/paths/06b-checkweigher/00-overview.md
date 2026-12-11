---
lab: "6b"
number: 6.5
optional: true
labTitle: A vendor checkweigher
session: 4
day: 4
labMinutes: 45
summary: Map a vendor checkweigher with its own tag names, no state and counters that can be reset, onto the line standard as M4.
sims: [opcua-food-plant]
packages: [MES Core]
prereqs: [l06.all]
checkpoint: M4 reports counts and stops, a counter reset adds nothing negative, and System 02 is unchanged.
title: What you will build
minutes: 2
check: self.read
homework: true
---
The checkweigher `CW01` at the end of the Food plant's filling line came from a vendor with its own tag names:
`AcceptCount`, `RejectCount`, `ActualWeight`, `BeltSpeed`, `RejectBinFull` and more. It has no state, no mode and no
fault code.

You build `Edge 03 - Checkweigher Mapper (Machine 4)`. It maps the counters to the standard's, infers the state from
the belt speed, stamps each signal with the gateway's time, and publishes standard signals for M4.
