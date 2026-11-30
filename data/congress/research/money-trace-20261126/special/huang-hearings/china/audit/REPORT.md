# Audit of the China-committee pair set, v1 (Moolenaar, Khanna)

Auditor: independent inline subagent (did not build the set). Read-only outside audit/. Finished 2026-11-30T04:31Z.
Findings: findings.tsv, 70 rows. Verdicts: confirmed 55, wording 11, not supported 2, cannot check 2, wrong 0.

## Money (step 3)
All 24 counted gifts reopened at their .fec line (bulk conduit line by pointer): totals $31,750 / $48,800, givers 6 / 12 (15 distinct),
gifts 7 / 17, dates, largest gifts, ranks #51 / #17 (rankings.tsv) and all 15 giver ranks (recomputed from donor_gifts.tsv, serving
members, competition rank) match. Bursts on card 2 and "$21,000 ... 6 gifts after Aug. 10" on card 7 match. Nvidia employees
$18,069 / 9 people recomputed from the committee's own itemised lines.

Not counted, on the record: Khanna's Q2 2025 report (C00503185/1901934.fec:584-587) reattributes $7,000 to Kate Jensen, employer
Anthropic, dated 2025-05-14, from her spouse's 2025-03-14 receipt. The pack ruled memo reattributions are not gifts (audit-a5-27).

## Bills (step 4)
Roles and dates for all six bills match the status XMLs. Every Anthropic report count (own, in-house/outside, Senate twin only,
first/last filed) and every Nvidia count (current filings) matches. The four bills of the Nov. 12 release and the GAIN AI Act extras
(2 + 2) match the release, the family table and both LD-2 pages. Side note: H.R. 2683 is missing from Moolenaar's rows in
M/bills/member_subject_bills.tsv (subject-rule miss; no card effect).

## Quotations (step 5)
All 20 rows of quotes.tsv match word for word (transcript after stripping line numbers). The counter-facts the folder holds are on
the cards: the Stanford stage (card 6), Moolenaar's "Nvidia should succeed" (card 6), Anthropic's PFA restriction (card 2).

## Dec. 1 (step 6)
"Transcribed interview" and "before their committee and the Foreign Affairs and Intelligence committees" are supported (Nov. 17 release).
"Closed-door" for the interview is NOT supported: only the Nov. 4 briefing request says closed-door (card 2 list row, card 9).
The Dec. 1 mark is a separate open triangle "interview (to come)". It is not drawn as a hearing.

## Figures (step 7)
Every mark kind has its own shape and a legend entry. Defects: the Anthropic-reports lane shows 6 icons for 9 reports. The Nov./Dec.
committee marks overlap into one clump. A ring on some gift dots has no legend entry. The legend calls Moolenaar's 7 reposts "His posts".

## Fairness (step 8 and the four questions asked)
- Card 2 headline: true on the counted basis, but it fails under some readings. (a) The reattribution reading puts $7,300 before the
  hearing. (b) "After" implies a sequence that is not distinctive: 99.0% of all Anthropic-employee dollars to all serving members
  (98.9% House) are dated after June 25, 2025, against 98.4% for this pair. Recommend dropping the after-framing or printing the baseline.
- Card 6 pairing: both labels are accurate, but it is lopsided. Khanna's sharpest own words are set against a scheduling line
  Moolenaar only reposted, while his own Nvidia words are on the same card. Use own words for both.
- Card 7 headline: drops "once we are in the majority" and the 23 co-signers. The "$21,000 after the letter" line sets gifts beside
  pressure, and the same baseline applies.
- Card 4 headline: "the chip bill Moolenaar sponsors". He also sponsors H.R. 8306 (SCALE Act, chip exports), listed on the same card.
- Card 8, 15 rows: one over the guide, and it reads cleanly. If trimmed, fold the three gifts under $300 into one row
  ("3 more people, $550"), which keeps the 15-people total.
- Sihao Huang: printed as filed with no note, a $250 gift to the chairman in a set about Jensen Huang. That invites a confusion.
  Add "(an Anthropic employee; the record shows no tie to Jensen Huang)" or fold him into the small-gifts row.
- Cannot check: Anthropic's and Nvidia's lobbyist sums (shared builder function). Khanna's Nvidia-lobbyist $0 may be unsearched (PREP q.2).

## Checks and control (step 9)
python3 -I ../tools/checks.py --out audit/checks_run gave the last line "checks: 15, FAIL 0" (audit/checks_run.txt).
Control: in audit/control_build/cards_text.tsv, "from 15 people" was changed to "from 16 people". checks.py --build on that copy gave
"checks: 15, FAIL 1" (C5: card 1: 16). The auditor's own recount script also flagged MISMATCH on the copy and ok on the real file.
SOURCES.tsv: 29 of 29 sha256 match. Lake control: the meetings table holds the June 25, 2025 hearing row and nothing after Apr. 27, 2026.

audit: complete
