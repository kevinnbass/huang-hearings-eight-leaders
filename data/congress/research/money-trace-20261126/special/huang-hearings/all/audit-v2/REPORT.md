# Audit v2: combined Huang set (16 cards), short re-read

Independent auditor (did not build the set or audit v1). Read-only on ../; wrote only findings.tsv, REPORT.md, ROUNDS.md, DONE, checks_run/.
Inputs: 17/17 sha256 in ../tables/inputs.tsv equal; 28 pages equal pages/SOURCES.tsv; NRSC and AnthroPAC filings equal banking/pages/SOURCES.tsv.
## Counts (findings.tsv, 43 rows)
confirmed 33 · wording 8 · wrong 2 · not supported 0 · cannot check 0
## Dispositions (13): 12 confirmed, 1 wrong
- ALL2-13 (ALL1-96) wrong: checks.py docstring updated, but the check() label (line 195) still prints "no giver named on any card".
  Only the label is wrong; the check passes.
## Card 10 (NRSC): every line confirmed in the NRSC's own reports
- Five direct lines, $118,600 (Ziegler, Lofgren x2, Markov x2).
- AnthroPAC $15,000, dated Aug. 6 by its own Schedule B (filing 2013792, R199); the NRSC dates receipt Aug. 26.
- 17 memo lines, five people, nine joint committees, $292,486.63; none through the Tim Scott Victory Fund. Control: that
  fund's 13 memo lines name other donors. No sentence reads as money reaching Scott.
- ALL2-25 wording: "it funds the party's Senate races, not Scott's own campaign" has no saved source.
- ALL2-26 wording: AnthroPAC's name is reordered under the column "as the NRSC filed it".
## Other findings not confirmed
- ALL2-28 wrong (card 2): dots can sit up to about 34 days off their date. Scott's Jul. 17 gift is drawn at about June 15,
  five days after the June 10 star (Anthropic's letter to him); his first gift was July 13. That suggests a sequence, more
  than "side by side where days crowd" admits. Fix: cap the sideways shift at about 7 days and stack vertically.
- ALL2-31 wording (card 7): "his post-general report" could mean Jandali's; write "Khanna's".
- ALL2-33 wording (card 16): the card says "published"; the README says "Status: draft, fourth version".
- ALL2-34 wording (card 16): it says every gift is dated by the receiving committee's Schedule A. Card 10's AnthroPAC row
  follows R199, and the NRSC and AnthroPAC filings are not among the sources listed.
- ALL2-36 wording (table only): landmarks.tsv gives H5 (the Dec. 1 interview) the kind "hearing".
- ALL2-37 wording (card 13 headline): Moolenaar's "in our national interest" without his "but … never jeopardize" clause.
- ALL2-38 wording (card 14): "None of the three ranking members signed …" sits under "What cuts the other way"; the
  letters were the chairmen's alone.
## Steps 2-5
- Card 2: detail-strip marks within 0.4 day of their dates; 10 report marks; dashed box spans Oct. 27 to Dec. 6.
- Card 1 callout, card 7 Jandali note and card 16 repository totals match their sources.
- "hearings" appears 0 times; Dec. 1 is never called a hearing. No headline sets a gift beside an act or says "after".
- 16 cards, 2124-3234 px tall; all changed since v1; all viewed zoomed.
## Step 6
- `python3 -I tools/checks.py --out audit-v2/checks_run`, run 2026-11-30T05:10:05Z, exit 0: "checks: 18, FAIL 0".
- My own count check gives PASS 0 on the build and FAIL 1 on the planted copy ("17 memo lines" changed to 18).

audit: complete
