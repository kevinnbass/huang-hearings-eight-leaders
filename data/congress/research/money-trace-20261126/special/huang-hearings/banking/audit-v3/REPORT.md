# Audit v3: Senate Banking hearing cards (Scott, Warren)

Auditor: independent subagent (did not build v1-v3 or audit them). Read 2026-11-30 (UTC), no web, no agents.
Cards: /home/kevin/Downloads/huang-hearing-banking-cards-v3/banking-1..9.png (sha256 identical to build/), build/cards_text.tsv.

## Method
- SOURCES.tsv: 110 of 110 sha256 recomputed and matching; control (one byte added) fails the match.
- Card 4 re-derived from the filings themselves, not from the project tables: all 10 NRSC 2026 reports
  (M2 to 12G, Jan. 1-Oct. 14, contiguous) scanned in full (562,773 Schedule A lines) by name for each of the
  nine, any employer; and by whole-word ANTHROPIC. AnthroPAC's 7 reports read for NRSC lines. 2025 NRSC
  reports (12) scanned as a control on the window: 0 hits.
- Card 3: TSVF transfers and their memo lines in every 2026 NRSC report.
- Card 7: quotation compared with pages/axios-amodei-banking-rendered.txt.
- v2 dispositions compared v2 against v3 text. All nine PNGs looked at whole.

## Results
29 rows: 23 confirmed, 5 wording, 1 not supported, 0 wrong.
- Card 4 numbers, dates, names, the $118,600 sum, the 31 other lines and completeness (exactly 5 direct lines by
  3 of the nine) all confirmed; R199 applied correctly.
- Wording: BK3-14 ('straight' though one gift came via WinRed), BK3-16 (card 4 does not say what the NRSC is),
  BK3-18 (AnthroPAC report cited on card 3 though unused), BK3-21 ('Axios adds' should be Warren added, per Axios),
  BK3-27 (method card does not describe card 4's source).
- Not supported: BK3-26, footer 'Independently audited; v3.' printed before any audit of v3.
- Note for the session (BK3-13): 17 of the 31 unshown lines are five of the nine giving to the NRSC through other
  joint committees; counted correctly, but not visible.

audit: complete
