"""Generate the Course 1 module P0b diagrams (docs/course-1/images/*.svg).

Visual language: light ground, zone colors
(teal = plant/OT, amber = edge gateway, violet = Fuuz application, red = business systems).

    python tools/course1_diagrams.py .
"""
import os
import sys

STYLE = """<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#3B3B52"/></marker>
<marker id="av" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#4E25E2"/></marker>
<marker id="ae" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#B7791F"/></marker></defs>
<style>text{font-family:Arial,Helvetica,sans-serif;fill:#0B0D2A}.t{font-size:20px;font-weight:700}.s{font-size:17px;fill:#3B3B52}.x{font-size:15px;fill:#3B3B52}.m{font-family:'Courier New',monospace;font-size:15px;fill:#3F1FBD}.h{font-size:22px;font-weight:700}.ttl{font-size:26px;font-weight:700}.it{font-style:italic}.b{font-weight:700}
.cloud{fill:#F4F1FE;stroke:#4E25E2;stroke-width:2}.edge{fill:#FEF4DC;stroke:#B7791F;stroke-width:2}.plant{fill:#E3F4F1;stroke:#0F766E;stroke-width:2}.biz{fill:#FCE8E6;stroke:#B4473C;stroke-width:2}.neu{fill:#F2F2F5;stroke:#8A8AA0;stroke-width:1.5}.white{fill:#FFFFFF;stroke:#8A8AA0;stroke-width:1.5}
.ln{stroke:#3B3B52;stroke-width:2;fill:none}.lv{stroke:#4E25E2;stroke-width:2.5;fill:none}.le{stroke:#B7791F;stroke-width:2.5;fill:none}.dash{stroke:#8A8AA0;stroke-width:2;stroke-dasharray:8 6;fill:none}
.cv{fill:#3F1FBD}.ce{fill:#7A4B00}.cp{fill:#0B5752}.cb{fill:#8A2E25}</style>"""


def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
            f'<title>{title}</title>\n{STYLE}\n<rect width="{w}" height="{h}" fill="#FFFFFF"/>\n'
            + "\n".join(body) + "\n</svg>\n")


def stack():
    b = []
    a = b.append
    a('<text class="ttl" x="20" y="38">Where Fuuz sits in the industrial stack</text>')
    a('<text class="x" x="20" y="62">ISA-95 levels, with the rhythm each level works at.</text>')
    rows = [  # cls, level, desc, rhythm
        ("biz", "Level 4", "Business planning · ERP, supply chain", "Months, weeks, days"),
        ("cloud", "Level 3", "Manufacturing operations · MES", "Shifts, hours, minutes"),
        ("plant", "Level 2", "Supervisory control · SCADA, HMI, historian", "Seconds"),
        ("plant", "Level 1", "Control · PLCs, drives, robots", "Milliseconds"),
        ("plant", "Level 0", "The process · sensors, valves, motors", "Continuous"),
    ]
    cx, top, hgt, gap = 380, 90, 72, 10
    for i, (cls, lvl, desc, rhythm) in enumerate(rows):
        y = top + i * (hgt + gap) + (20 if i >= 2 else 0)
        half_top = 165 + i * 24
        half_bot = half_top + 12
        a(f'<polygon class="{cls}" points="{cx-half_top},{y} {cx+half_top},{y} {cx+half_bot},{y+hgt} {cx-half_bot},{y+hgt}"/>')
        a(f'<text class="t" x="{cx}" y="{y+30}" text-anchor="middle">{lvl}</text>')
        a(f'<text class="s" x="{cx}" y="{y+54}" text-anchor="middle">{desc}</text>')
        a(f'<text class="x it" x="672" y="{y+42}">{rhythm}</text>')
    divide = top + 2 * (hgt + gap) + 5
    a(f'<line class="dash" x1="20" y1="{divide}" x2="1180" y2="{divide}"/>')
    a(f'<text class="x b" x="672" y="{divide-8}">the OT/IT divide</text>')
    a(f'<text class="h cv" x="20" y="150">IT</text><text class="x" x="20" y="174">business</text><text class="x" x="20" y="194">systems</text>')
    a(f'<text class="h ce" x="20" y="330">OT</text><text class="x" x="20" y="354">operations</text><text class="x" x="20" y="374">technology</text>')
    a('<text class="x b" x="672" y="84">RHYTHM</text>')
    # Fuuz application bracket over L3 and L4
    y4, y3e = top, top + hgt * 2 + gap
    a(f'<path class="lv" d="M845,{y4+2} h14 v{y3e-y4-4} h-14"/>')
    a(f'<text class="t cv" x="875" y="{y4+40}">Fuuz application</text>')
    a(f'<text class="s" x="875" y="{y4+64}">The MES you build: data models,</text>')
    a(f'<text class="s" x="875" y="{y4+86}">flows, screens, MES Core.</text>')
    a(f'<text class="s" x="875" y="{y4+108}">Integration flows to ERP.</text>')
    a(f'<text class="x it" x="875" y="{y4+132}">Cloud or on-premises.</text>')
    # gateway bracket over L2 and L1
    y2 = top + 2 * (hgt + gap) + 20
    y1e = y2 + hgt * 2 + gap
    a(f'<path class="le" d="M845,{y2+2} h14 v{y1e-y2-4} h-14"/>')
    a(f'<text class="t ce" x="875" y="{y2+34}">Fuuz Edge Gateway</text>')
    a(f'<text class="s" x="875" y="{y2+58}">Reaches levels 2 and 1 over</text>')
    a(f'<text class="s" x="875" y="{y2+80}">OPC UA and MQTT. Sits beside</text>')
    a(f'<text class="s" x="875" y="{y2+102}">SCADA, not inside it.</text>')
    return svg(1200, 566, "Where Fuuz sits in the industrial stack (ISA-95)", b)


def horizons():
    b = []
    a = b.append
    X = {"lq": 160, "lw": 270, "ls": 380, "lh": 490, "now": 620, "nh": 750, "rs": 860, "nw": 970, "nq": 1080}
    a('<text class="ttl" x="20" y="38">Every system lives in a different time</text>')
    a('<text class="x" x="20" y="62">Where each system\'s attention sits, relative to right now. The scale is illustrative, not linear.</text>')
    a(f'<line x1="{X["now"]}" y1="92" x2="{X["now"]}" y2="636" stroke="#0B0D2A" stroke-width="2" stroke-dasharray="6 6"/>')
    a(f'<rect x="{X["now"]-36}" y="78" width="72" height="26" rx="13" fill="#0B0D2A"/>')
    a(f'<text x="{X["now"]}" y="96" text-anchor="middle" style="fill:#FFFFFF;font-size:14px;font-weight:700">NOW</text>')
    a(f'<text class="x b" x="{X["lq"]}" y="96">THE PAST</text><text class="x b" x="{X["nq"]}" y="96" text-anchor="end">THE FUTURE</text>')

    def row(y, name, cname, quote):
        a(f'<text class="t {cname}" x="20" y="{y}">{name}</text>')
        a(f'<text class="s" x="190" y="{y}">{quote}</text>')

    row(140, "SCADA / HMI", "cp", "“What is happening right this second?”")
    a(f'<rect class="plant" x="{X["now"]-62}" y="156" width="62" height="30" rx="6"/>')
    a(f'<text class="x" x="{X["now"]+16}" y="177">Live values, alarms, a short trend. Milliseconds to minutes.</text>')

    row(242, "Historian", "cp", "“What exactly happened?”")
    a(f'<rect class="plant" x="{X["lq"]}" y="258" width="{X["now"]-X["lq"]}" height="30" rx="6" style="fill:#F3FAF8;stroke-dasharray:6 4"/>')
    a(f'<text class="x" x="{X["lq"]+12}" y="279">The facts: every value with a timestamp, kept for years</text>')
    a(f'<text class="x" x="{X["now"]+16}" y="279">Records the past. Has no opinion about the future.</text>')

    a('<rect class="neu" x="10" y="312" width="1180" height="150" rx="10" style="fill:#FAF9FF;stroke:#4E25E2"/>')
    row(346, "MES", "cv", "“What happened and why, and what needs to happen next?”")
    a(f'<rect class="cloud" x="{X["lw"]}" y="362" width="{X["now"]-X["lw"]}" height="30" rx="6"/>')
    a(f'<text class="x" x="{X["lw"]+12}" y="383">Context: which job, product, shift, lot, reason</text>')
    a(f'<rect x="{X["now"]}" y="362" width="{X["nw"]-X["now"]}" height="30" rx="6" fill="#4E25E2"/>')
    a(f'<text x="{X["now"]+12}" y="383" style="fill:#FFFFFF;font-size:15px">Direction: next order, setup, check, response</text>')
    a(f'<text class="x" x="{X["lw"]}" y="422">The only layer that looks both ways. It records the past as transactions tied to a job,</text>')
    a(f'<text class="x" x="{X["lw"]}" y="444">and it tells people and machines what to do over the next minutes, shifts and days.</text>')

    row(506, "ERP", "cb", "“What did we promise, make, buy and spend?”")
    a(f'<rect class="biz" x="{X["lq"]}" y="522" width="{X["nq"]-X["lq"]}" height="30" rx="6"/>')
    a(f'<text class="x" x="{X["lq"]+12}" y="543">Summaries by day, week and month: demand, inventory, cost, plan</text>')
    a(f'<text class="x" x="{X["now"]+16}" y="578">Wide horizon, low resolution. It knows an order finished</text>')
    a(f'<text class="x" x="{X["now"]+16}" y="598">today, not the minute a machine stopped.</text>')

    a(f'<line x1="{X["lq"]}" y1="640" x2="{X["nq"]}" y2="640" stroke="#8A8AA0" stroke-width="1.5"/>')
    labels = [("lq", "Last quarter"), ("lw", "Last week"), ("ls", "Last shift"), ("lh", "Last hour"), ("now", "This second"),
              ("nh", "Next hour"), ("rs", "Rest of shift"), ("nw", "Next week"), ("nq", "Next quarter")]
    for k, t in labels:
        x = X[k]
        if k != "now":
            a(f'<line x1="{x}" y1="634" x2="{x}" y2="646" stroke="#8A8AA0"/>')
        a(f'<text class="x{" b" if k == "now" else ""}" x="{x}" y="666" text-anchor="middle">{t}</text>')
    return svg(1200, 720, "Each system lives in a different time horizon", b)


def context():
    b = []
    a = b.append
    X = lambda h, m=0: 280 + (h - 6 + m / 60) * 107.5
    a('<text class="ttl" x="20" y="38">Same facts, now with context</text>')
    a('<text class="x" x="20" y="62">Line 1, M2 Capper, first shift. SCADA and the historian saw everything. Only the MES can say which job it was and why.</text>')

    def label(y, t, sub, c):
        a(f'<text class="t {c}" x="20" y="{y}">{t}</text><text class="x" x="20" y="{y+20}">{sub}</text>')

    # historian
    label(110, "Historian", "The facts", "cp")
    a('<rect class="plant" x="170" y="84" width="1010" height="136" rx="8" style="fill:#F3FAF8"/>')
    a('<text class="x" x="190" y="106">M2 rate, bottles/min</text>')
    pts = [(X(6), 128), (X(8), 130), (X(8, 2), 206), (X(8, 22), 206), (X(8, 26), 134), (X(9, 10), 133), (X(9, 12), 158),
           (X(9, 40), 160), (X(9, 44), 134), (X(14), 132)]
    a('<polyline points="' + " ".join(f"{x:.0f},{y}" for x, y in pts) + '" fill="none" stroke="#0F766E" stroke-width="2.5"/>')
    a('<text class="x cb" x="1170" y="182" text-anchor="end">Rejects per 10 min</text>')
    for i in range(48):
        t = 6 + i / 6
        x = X(6) + i * 107.5 / 6
        if 8 <= t < 8 + 22 / 60:
            continue
        hh = 26 if 9 + 10 / 60 <= t < 9 + 40 / 60 else 3
        a(f'<rect x="{x+3:.0f}" y="{214-hh}" width="11" height="{hh}" fill="#B4473C"/>')
    # scada
    label(262, "SCADA", "What it saw then", "cp")
    a('<rect class="plant" x="170" y="236" width="1010" height="56" rx="8" style="fill:#F3FAF8"/>')
    for x, t, anc, dx in [(X(8), "08:00 State CHANGEOVER", "end", -14), (X(9, 12), "09:12 Alarm: reject gate high", "start", 14)]:
        a(f'<polygon points="{x},252 {x+8},260 {x},268 {x-8},260" fill="#B7791F"/>')
        a(f'<text class="x" x="{x+dx}" y="265" text-anchor="{anc}">{t}</text>')
    # mes
    label(336, "MES", "The context", "cv")
    a('<rect class="cloud" x="170" y="312" width="1010" height="300" rx="8"/>')
    lanes = [
        ("Shift", [(6, 0, 14, 0, "Shift 1, crew B", "white")]),
        ("Work order", [(6, 0, 8, 0, "WO-1042, SKU 2210", "cloud"), (8, 0, 8, 22, "", "neu"), (8, 22, 14, 0, "WO-1043, SKU 2215 (new size)", "cloud")]),
        ("Downtime", [(8, 0, 8, 22, "", "neu")]),
        ("Material", [(6, 0, 9, 5, "Cap lot L-7712", "white"), (9, 5, 14, 0, "Cap lot L-7781 (new supplier lot)", "solid")]),
        ("Quality", [(9, 10, 9, 40, "", "biz")]),
    ]
    y = 326
    for name, segs in lanes:
        a(f'<text class="x" x="186" y="{y+21}">{name}</text>')
        for h1, m1, h2, m2, t, c in segs:
            x1, x2 = X(h1, m1), X(h2, m2)
            if c == "solid":
                a(f'<rect x="{x1:.0f}" y="{y+4}" width="{x2-x1:.0f}" height="26" rx="4" fill="#4E25E2"/>')
                a(f'<text x="{x1+10:.0f}" y="{y+22}" style="fill:#FFFFFF;font-size:15px">{t}</text>')
            else:
                a(f'<rect class="{c}" x="{x1:.0f}" y="{y+4}" width="{x2-x1:.0f}" height="26" rx="4"/>')
                if t:
                    a(f'<text class="x" x="{x1+10:.0f}" y="{y+22}">{t}</text>')
        y += 46
    a(f'<text class="x" x="{X(8,22)+8:.0f}" y="{326+46*2+22}">Planned changeover, 22 min, reason CHG-SIZE</text>')
    a(f'<text class="x" x="{X(9,40)+8:.0f}" y="{326+46*4+22}">Rejects 4x normal, only on WO-1043 with lot L-7781</text>')
    a('<line x1="280" y1="580" x2="1140" y2="580" stroke="#8A8AA0"/>')
    for h in range(6, 15):
        x = X(h)
        a(f'<line x1="{x}" y1="574" x2="{x}" y2="586" stroke="#8A8AA0"/><text class="x" x="{x}" y="602" text-anchor="middle">{h:02d}:00</text>')
    # highlight band
    a(f'<rect x="{X(9,5):.0f}" y="84" width="{X(9,45)-X(9,5):.0f}" height="528" fill="#4E25E2" opacity="0.08"/>')
    # callout
    a('<rect class="neu" x="10" y="636" width="1180" height="132" rx="10"/>')
    a('<text class="x b" x="34" y="668">THE QUESTION</text>')
    a('<text class="h" x="34" y="698">Why did rejects spike at 09:10?</text>')
    a('<text class="x" x="34" y="726">The historian proves that they did.</text>')
    a('<text class="x" x="34" y="746">SCADA raised the alarm when it happened.</text>')
    a('<text class="x b cv" x="470" y="668">THE MES ANSWER</text>')
    a('<text class="s" x="470" y="696">WO-1043 loaded a new cap lot, L-7781, at 09:05. Rejects rose five minutes</text>')
    a('<text class="s" x="470" y="718">later, only on that order and that lot.</text>')
    a('<rect x="470" y="732" width="62" height="24" rx="12" fill="#4E25E2"/>')
    a('<text x="501" y="749" text-anchor="middle" style="fill:#FFFFFF;font-size:13px;font-weight:700">NEXT</text>')
    a('<text class="s" x="544" y="750">Hold lot L-7781, open a quality check, notify the supplier.</text>')
    return svg(1200, 806, "The MES adds context to historian and SCADA facts", b)


def data_layers():
    b = []
    a = b.append
    a('<text class="ttl" x="20" y="38">Same MES data, two ways to get there</text>')
    a('<text class="x" x="20" y="62">What you build and maintain around SQL Server or Postgres, compared with what one Fuuz model definition gives you.</text>')
    # left column
    a('<text class="h" x="20" y="108">Traditional tabular database</text>')
    a('<text class="x" x="20" y="130">Each layer is yours to build, keep in step and test.</text>')
    left = [
        ("Tables, keys, join tables", "One table per entity, link tables for many-to-many"),
        ("Data access", "Queries, views, stored procedures or ORM mappings"),
        ("API", "Endpoints or named queries for each entity and screen"),
        ("Change events", "Triggers, change data capture or polling"),
        ("Audit and history", "Audit columns, triggers or temporal tables"),
        ("Schema changes", "Migration scripts, then update every layer above"),
        ("AI access", "Document tables and joins so assistants don't guess"),
    ]
    y = 150
    for t, s in left:
        a(f'<rect class="neu" x="20" y="{y}" width="520" height="62" rx="8"/>')
        a(f'<text class="t" x="38" y="{y+27}">{t}</text><text class="x" x="38" y="{y+49}">{s}</text>')
        a(f'<text class="x b cb" x="524" y="{y+27}" text-anchor="end">you build</text>')
        y += 72
    a(f'<rect class="white" x="20" y="{y+6}" width="520" height="44" rx="8"/>')
    a(f'<text class="x" x="38" y="{y+34}">Tables and rows, joined in each query you write</text>')
    # right column
    a('<text class="h cv" x="640" y="108">Fuuz</text>')
    a('<text class="x" x="640" y="130">Declare the model once. The platform generates the rest.</text>')
    a('<rect class="cloud" x="640" y="150" width="540" height="96" rx="8" style="fill:#4E25E2"/>')
    a('<text x="660" y="182" style="fill:#FFFFFF;font-size:20px;font-weight:700">Model definition</text>')
    a('<text x="660" y="206" style="fill:#FFFFFF;font-size:15px">Fields, relations to other models, rules, indexes,</text>')
    a('<text x="660" y="226" style="fill:#FFFFFF;font-size:15px">change publishing, custom fields, version migrations</text>')
    a('<line x1="760" y1="250" x2="760" y2="276" stroke="#4E25E2" stroke-width="2.5" marker-end="url(#av)"/>')
    a('<text class="x b cv" x="774" y="270">generated by the Fuuz graph ORM layer</text>')
    right = [
        "GraphQL queries that follow relations, with filters, sorting, paging",
        "Aggregations (count, sum, average, percentiles) in the same query",
        "Create, update, upsert, delete in batches, one transaction per call",
        "Data change events that start flows",
        "Audit fields on every record, optional change history",
        "Custom fields per application, without forking the model",
        "A self-describing schema that AI assistants can read",
    ]
    y = 284
    for t in right:
        a(f'<rect class="cloud" x="640" y="{y}" width="540" height="38" rx="6"/>')
        a(f'<text class="x" x="656" y="{y+25}">{t}</text>')
        y += 44
    a(f'<rect class="white" x="640" y="{y+6}" width="540" height="62" rx="8"/>')
    a(f'<text class="x" x="656" y="{y+31}">MongoDB, made relational: real relations,</text>')
    a(f'<text class="x" x="656" y="{y+51}">enforced and queryable, with document flexibility.</text>')
    a('<text class="x" x="20" y="744">Every layer on the left is code your team writes, tests and keeps in step. On the right, it comes from the model.</text>')
    return svg(1200, 764, "Tabular database layers compared with a Fuuz model definition", b)


def enterprise():
    b = []
    a = b.append
    a('<text class="ttl" x="20" y="38">From one plant to the enterprise</text>')
    a('<text class="x" x="20" y="62">The same three plants, with an MES installed site by site, and with one Fuuz enterprise.</text>')
    # left
    a('<text class="h" x="20" y="106">Site by site</text>')
    a('<rect class="biz" x="150" y="122" width="260" height="50" rx="8"/><text class="t" x="280" y="153" text-anchor="middle">ERP</text>')
    xs = [20, 205, 390]
    for i, x in enumerate(xs):
        a(f'<rect class="neu" x="{x}" y="250" width="170" height="200" rx="8"/>')
        a(f'<text class="t" x="{x+85}" y="278" text-anchor="middle">Plant {"ABC"[i]}</text>')
        a(f'<rect class="white" x="{x+14}" y="292" width="142" height="62" rx="6"/>')
        a(f'<text class="x b" x="{x+85}" y="318" text-anchor="middle">MES server</text><text class="x" x="{x+85}" y="340" text-anchor="middle">and database</text>')
        a(f'<rect class="plant" x="{x+14}" y="366" width="142" height="70" rx="6"/>')
        a(f'<text class="x" x="{x+85}" y="396" text-anchor="middle">SCADA, PLCs</text><text class="x" x="{x+85}" y="418" text-anchor="middle">one plant\'s line</text>')
        a(f'<line class="ln" x1="{x+85}" y1="250" x2="{280 + (i-1)*70}" y2="176" marker-end="url(#a)"/>')
    a('<text class="x" x="20" y="482">Each plant runs its own copy, with its own schema version,</text>')
    a('<text class="x" x="20" y="502">master data and ERP interface. A cross-plant view is a separate</text>')
    a('<text class="x" x="20" y="522">project: export, warehouse, reconcile.</text>')
    # right
    a('<text class="h cv" x="620" y="106">One Fuuz enterprise</text>')
    a('<rect class="biz" x="1010" y="122" width="170" height="50" rx="8"/><text class="t" x="1095" y="153" text-anchor="middle">ERP</text>')
    a('<rect class="cloud" x="620" y="122" width="370" height="184" rx="10"/>')
    a('<text class="t cv" x="640" y="152">Fuuz enterprise</text>')
    a('<line class="lv" x1="990" y1="147" x2="1006" y2="147" marker-end="url(#av)"/>')
    a('<text class="x" x="1095" y="192" text-anchor="middle">integrated once</text>')
    apps = [("Shared data: products, reasons, standards", 166), ("Enterprise roll-up: OEE, scrap, andon by site", 206)]
    for t, y in apps:
        a(f'<rect class="white" x="640" y="{y}" width="330" height="32" rx="6"/><text class="x" x="652" y="{y+21}">{t}</text>')
    for i, x in enumerate([640, 752, 864]):
        a(f'<rect x="{x}" y="248" width="106" height="44" rx="6" fill="#4E25E2"/>')
        a(f'<text x="{x+53}" y="275" text-anchor="middle" style="fill:#FFFFFF;font-size:15px;font-weight:700">Plant {"ABC"[i]} app</text>')
    for i, x in enumerate([620, 805, 990]):
        a(f'<rect class="edge" x="{x}" y="372" width="170" height="50" rx="8"/>')
        a(f'<text class="x b ce" x="{x+85}" y="402" text-anchor="middle">Plant {"ABC"[i]} gateway</text>')
        tx = [693, 805, 917][i]
        a(f'<line x1="{x+85}" y1="372" x2="{tx}" y2="296" stroke="#B7791F" stroke-width="2.5" marker-end="url(#ae)"/>')
    a('<text class="x" x="620" y="462">Same models, flows and screens in every plant app, one ERP</text>')
    a('<text class="x" x="620" y="482">integration, events across plants. Gateways buffer through drops.</text>')
    a('<text class="x" x="620" y="502">Three-tier option: each plant runs its own enterprise, rolled up.</text>')
    a('<line class="dash" x1="590" y1="90" x2="590" y2="530"/>')
    return svg(1200, 548, "Site-by-site MES compared with one Fuuz enterprise", b)


def traceability():
    from xml.sax.saxutils import escape
    here = os.path.dirname(os.path.abspath(__file__))
    ex = os.path.join(here, "..", "docs", "course-1", "examples")
    gql = open(os.path.join(ex, "trace-finished-lot.graphql")).read().rstrip().split("\n")
    sql = open(os.path.join(ex, "trace-finished-lot.sql")).read().rstrip().split("\n")
    b = []
    a = b.append
    a('<text class="ttl" x="20" y="38">One traceability report, two ways</text>')
    a('<text class="x" x="20" y="62">Finished lot FG-1208-01, back to its work order, product, material lots and suppliers, operators, quality checks and downtime.</text>')
    lh = 15.5
    top = 150
    h = max(len(gql), len(sql)) * lh + 30
    cols = [(20, "Fuuz GraphQL", "cv", "cloud", gql, "No joins: 12 relations, followed by name"),
            (610, "PostgreSQL", "", "neu", sql, "12 joins, 3 lateral subqueries, JSON built by hand")]
    for x, head, hc, cls, lines, note in cols:
        a(f'<text class="h {hc}" x="{x}" y="100">{head}</text>')
        a(f'<text class="x b" x="{x}" y="124">{note}</text>')
        a(f'<rect class="{cls}" x="{x}" y="{top-18}" width="570" height="{h:.0f}" rx="8"/>')
        for i, ln in enumerate(lines):
            a(f'<text x="{x+14}" y="{top + 8 + i*lh:.1f}" xml:space="preserve" style="font-family:\'Courier New\',monospace;font-size:12.5px;fill:#0B0D2A">{escape(ln)}</text>')
    y = top - 18 + h + 30
    a(f'<text class="x" x="20" y="{y:.0f}">No joins. Each nested field follows a relation declared in the model, and the</text>')
    a(f'<text class="x" x="20" y="{y+20:.0f}">answer comes back already nested. It runs through the API every screen uses.</text>')
    a(f'<text class="x" x="610" y="{y:.0f}">Each one-to-many branch needs its own lateral subquery, or the joins multiply</text>')
    a(f'<text class="x" x="610" y="{y+20:.0f}">rows. You still have to build the endpoint that runs it, and the permissions.</text>')
    return svg(1200, int(y + 44), "A traceability report as a Fuuz GraphQL query and as PostgreSQL", b)


if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    out = os.path.join(root, "docs", "course-1", "images")
    os.makedirs(out, exist_ok=True)
    for name, fn in [("industrial-stack", stack), ("time-horizons", horizons), ("mes-context", context), ("data-layers", data_layers), ("enterprise", enterprise), ("traceability", traceability)]:
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote", name)
