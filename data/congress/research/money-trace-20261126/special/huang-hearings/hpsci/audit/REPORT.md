# Audit of hpsci pair set v1 (cards_text.tsv e84550f0..., PNGs as in cards/SHA256SUMS)

Auditor: independent subagent; did not build the set. Read DATA.md, PREP.md, story.tsv, cards_dropped.tsv first.
findings.tsv: 34 rows — 25 confirmed, 7 wording, 2 not supported, 0 wrong, 0 cannot check.

## Numbers (recomputed from primaries)
- All 11 counted lines found in the raw .fec files by transaction id: amounts, dates, names, occupations and employer spellings match
  (incl. "ANTRHOPIC"). $74,500, 6 people, 11 gifts; Crawford $45,500 (#23 of 433, 22 higher), Himes $29,000 (#63, tied with one).
- HLIG roster: 27 rows on the saved page (26 voting + Plaskett); Crawford 1st, Himes 6th; 12 with any, 14 none.
- 81% = 60,500/74,500; Oct. 5 -> Nov. 5 = 31 days; Lofgren 35,000/74,500 = 47%.
- JFC: no transfer to Crawford's committees in any of its 5 reports (only NRCC distribution, processing fees).
- Bills: roles and dates against status files; 10 reports (4/6) recounted by regex over all 80 saved Anthropic LD-2s; census
  H.R. 9624 0, S. 4615 1, H.R. 2683 0, control H.R. 6875 8. "None of Himes's bills": 0 of his 196 bills incl. companions
  (control: Crawford's 4 found). Nvidia counts taken from companion_counts.tsv, not re-read from Nvidia LD-2s.
- Posts: 5/22 (1 own) and 1/18 (0 own) by regex over posts_all.tsv text; stance never used.

## Quotations
All 21 in quotes.tsv word for word (J1 after CSV parsing of the multi-line post). Nov. 12 letter image read by eye: D4/D5 match.
Card 5 framing fair: "as The Hill reported it" and Himes's "if you read the reporting here" are kept.
Dec. 1: "transcribed interview(s)", closed; no card uses "hearing".

## Not confirmed
- A21 (card 4 headline, not supported, FAIRNESS): pairing the gift window with "the first letter ... 31 days after the last gift"
  implies a gift-then-action sequence the record does not support. The letter cites news reports; Himes did not sign it although
  $22,000 of the shaded $60,500 is his; the window is the pre-election run (Nov. 3 falls between); both backed chip limits earlier.
- A29 (card 6, not supported): "same name and street with Anthropic (115 lines)". On disk: 115 lines in the name, any employer/address;
  68 same-street Anthropic lines (41 committees), all dated Oct. 28, 2025 or later; same street filed METR (Mar.-Apr. and Sept. 2025).
- A30 (card 6, wording, FAIRNESS): recommend not naming Tao Lin; state the $6,000 METR-filed line unnamed. Session's call (PREP 5).
- A10 (card 2 headline): joint statement of three chairmen naming four bills; "the same three" holds only as three of four.
- A11 (card 2): Heck's title stated as fact in the attribution line; rests on an April 2026 agenda.
- A22 (card 4): "May 12: Himes on Anthropic" label sits by the Nov. marks.
- A23 (card 4): AnthroPAC squares on payer dates (July 7, Sept. 25); recipients filed Aug. 5, Sept. 30.
- A14 (cards 2, 3, 7): limit lines printed twice.
- A33 (card 7): reconciliation omits the repo's $1,000 ARI (network-basis) line.

## Colour
Every PNG viewed: card 4 marks differ by shape, lane and line style with a legend; cards 1-3, 6 are labelled directly.

## Checks and control
`python3 -I -B tools/checks.py` (run this round): last line "checks: 15, FAIL 0".
Control: audit/control_cards_text_planted.tsv = cards_text.tsv with "6 people, 11 gifts" -> "12 gifts". My recount script
(scratchpad myaudit.py, recomputes from tables/gifts.tsv) exits 0 on the real text and 1 on the planted copy, naming card 6.

audit: complete
