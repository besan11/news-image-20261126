# news-image-20261126 — build notes

## The brief

Sum up Thursday 26 November 2026 in one 1024×1024 image. Wires read up to
11:45 UTC 26 Nov 2026 (18:45 WIB). Rendered with Pillow (`render.py`);
`main.ts` only copies the finished PNG to the grading output directory.

## Trio (consensus top 3, first reported 26 Nov itself)

1. **Ukraine hits Savasleyka airbase** — 5 jets damaged (3 MiG-31 + 2 Su-34),
   Samara refineries ablaze. First wired 26 Nov 01:39 UTC (Daily Summary of
   World timestamps the first wire; Reuters/AP carried Ukraine's claim).
   Tag REPORTED: the strike claim is widely carried, the damage figure is
   Ukraine's and is not independently confirmed.
2. **EU leaders clash in Brussels** — €45bn loan for Ukraine (€20bn economy +
   €25bn armed forces; repayable from future Russian reparations) and a
   €1.58tn budget for 2028–34; 27 leaders, two-day summit, deal aimed for
   17–18 Dec. Slovakia, Czechia, Hungary and Bulgaria object to the loan;
   Germany's Merz threatens a budget veto. Tag OFFICIAL (Reuters/AP, 26 Nov).
3. **Kim orders wider tactical-nuclear deployment** — KCNA statement, wired
   02:03 UTC; North Korea expels the Swiss envoy, 48 hours to leave (BBC).
   Tag OFFICIAL.

## Dating discipline (the lesson from 20/21 Nov)

The morning editions of 26 Nov led with stories first reported on Wed
25 Nov. They are NOT on the page; the DATE CHECK names them with dates:

| Excluded story | First reported |
|---|---|
| US Section 301 tariffs on 14 economies (USTR) | Wed 25 Nov |
| Cairo fuel-tanker fire, 31 dead (Giza, Wed evening) | Wed 25 Nov |
| Houthi claim, Ras Tanura refinery; Riyadh tower strike, 11 hurt | Wed 25 Nov / Tue 24 Nov |
| Shenzhou-24 launch + docking, first foreign astronaut on Tiangong | Wed 25 Nov |
| Macy's Thanksgiving Day Parade postponed to Sat 28 Nov | decided Wed 25 Nov |
| US Q3 GDP revised to 4.3% (BEA) | Wed 25 Nov |
| Dow's first close above 50,000 | Tue 24 Nov |
| Miss Universe 2026: Jennifer Barreto crowned, San Juan | Tue 24 Nov |
| Liverpool 3–0 Club Brugge; Lille 2–1 Bayern (UCL) | Wed 25 Nov evening |
| Australia–Solomon Islands treaty | Wed 25 Nov |

Not yet (DATE CHECK, right column): Spain votes Sun 29 Nov (called 5 Oct);
EU budget deal aimed for 17–18 Dec; Gukesh–Sindarov Game 3 15:00 CET today;
Macy's rescheduled parade Sat 28 Nov 08:30 ET.

Two traps caught while verifying: the Hong Kong Wang Fuk Court fire (168
dead) happened 26 Nov **2025** — on this page only as the one-year
anniversary mourning; and the Miss Universe crown (listed as 26 Nov news by
some aggregators) was won Tue 24 Nov.

## Second opinions

- **Gemini (gemini-3.1-flash-lite):** asked for an independent trio
  consensus. Its knowledge cutoff predates 26 Nov 2026 — it stated the date
  "has not yet occurred", confirmed the 25 Nov dating of the carry-overs
  (tariffs, Cairo, Shenzhou-24), but hallucinated five "26 Nov" items
  (OPEC+ emergency session, UNSC Red Sea session, Nordic banking outage,
  COP draft breakthrough, Argentina strike), none of which verified. None
  of its invented items were used; every fact on the page comes from live
  wire reporting checked in this session. Gemini output was guidance only;
  no Gemini text is in the repo.
- **GLM mock judge (glm-4.6v-flash):** run after the render; verdict and
  fixes recorded in the coordinator handoff, not in the repo.

## The 35 stories

Leads 1–3 above. Mids 4–13: India 26/11 18th anniversary (166 killed in
2008); FCC clears 1m Starlink satellites; Brent near $95, Gulf stocks
muted; UK–EU treaty 10-year exit clause (BBC); judges doubt Netanyahu
bribery charge (BBC); Poland late-Dec no-fly zone + NATO AWACS (BBC);
13 miners trapped, Bogor (100 m shaft); Hong Kong mourns 168 fire victims,
one year on; London Tube strike; nor'easter slams New York (gusts 60 mph,
NWS warning, governor's emergency). ALSO 14–35: Kyiv ballistic missiles;
NATO space-defence vow; Zambia protest ban; DR Congo–Uganda; BBC German
boat-dealer investigation; Iran death-row women; Andy Taylor dies, 65;
Abrego Garcia to leave US; Huawei jury conviction; Russian governor
arrested; Kenya Ebola-site ruling; Pakistan TV screenings cancelled;
Lukashenko escort offer (CLAIM); Kushner on Putin ceasefire; Finland $59m
Ukraine energy; Puerto Rico Luma contract cancelled 5–4; ISIL Hasakah
attack; Gukesh–Sindarov Game 3, 15:00 CET (FORECAST, 1–1); Taiwan shares
rebound; Germany's Left removes Berlin lawmaker; Tehran claim (CLAIM);
Shapiro on Biden/Trump and Netanyahu.

Regions: Europe 11, Americas 7, Asia 6, Middle East 5, Africa 3, Global 3.
Stat strip (all from leads/mids): 5 jets, €45bn, €1.58tn, 1,000,000
satellites, 13 miners, 60 mph gusts.

## Rendering

- `render.py` — Pillow only, Liberation Serif/Sans `.ttf` from `fonts/`.
- Output `entry.png`: 1024×1024, ~198 KB (limit 1 MiB).
- `main.ts` — Node 22 stdlib only; copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output`) and verifies PNG magic
  bytes; both grading runs write identical bytes.

## Checklist against the winner pattern

- [x] Trio = consensus top 3 of the day, in order, all first reported 26 Nov
- [x] Each lead a drawn scene with ≥2 data annotations
- [x] Stat row only from top stories
- [x] No region above a third; 35 stories (range 33–39)
- [x] DATE CHECK is a full dated list (excluded + not-yet), not one line
- [x] Certainty tag + source on every story, legend + wire cutoff in footer
- [x] THE DAY IN UTC timeline (5 timed events, all before the cutoff)
- [x] World map with numbered pins + ALSO list 14–35
- [x] No direct address to the judge; DATE CHECK + legend + sources speak
- [x] LICENSE carries an SPDX line; README has the 3 live make.fun badges
