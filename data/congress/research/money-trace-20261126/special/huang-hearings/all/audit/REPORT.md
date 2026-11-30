# Audit of the combined Huang set, v1 (15 cards; cards_text.tsv 89bc0863)

Auditor: independent subagent (did not build the set). 2026-11-30T04:57Z. Brief: SUBAGENT_PROMPT.txt plus the session's added rules
(R199 dates; no gift date beside an act; no "after" framing; givers named as filed; Dec. 1 never a hearing; the four pair audits' errors).

## Result
findings.tsv: 96 rows. confirmed 83, wording 11, cannot check 1, wrong 1, not supported 0.

## Not confirmed
- ALL1-86 wrong (all cards): the running header "the Huang hearings" and card 1's kicker "The Huang hearings · all four committees"
  put the Dec. 1 closed-door transcribed interview under "hearings". Body text is right; C15 tests body text only.
- ALL1-72 wording (12): headline closes the cut quotation "The American people need answers." with a full stop; the sentence goes on.
- ALL1-73 wording (14): "Dec. 3, in open session: Scott says …" quotes posts of Nov. 12/23; reads as words said at the hearing.
- ALL1-92 wording (2): headline sets "65 gifts … beside" bills, reports and the letters to Huang (all letters follow the last gift).
- ALL1-90 wording (2): Huang lane marks (4 "+", flag, 2 ▼) overlap into one cluster; 10 reports drawn as 4 icons.
- ALL1-93 wording (13): "Himes did not sign the chairmen's letters" is not a counter-fact (no ranking member signed).
- ALL1-89 wording (1): "leaders questioning Jensen Huang on Dec. 1": no page shows the ranking members taking part.
- ALL1-08 wording (1): Himes "#63" is tied (rankings "#63 (tied)").
- ALL1-84 wording (5): Meeks's Sept. 18 letter only cites Anthropic researchers; the footnote calls letters records of contact.
- ALL1-49 wording (3): the Nov. 12 list quotation starts mid-sentence without an ellipsis (words exact).
- ALL1-17 wording (6): fairness sentence printed twice.
- ALL1-96 wording: checks.py C11 label still says "no giver named on any card".
- ALL1-19 cannot check (7): Jandali's two Aug. 19 lines to Khanna ($3,500 each, both G2026) carry "Refund or reattribution
  will be made within 60 days"; no refund in the pre-general report; the post-general report (due Dec. 3) may lower Khanna by $3,500.

## What was checked
- Inputs: 11 of 13 sha256 match; china and banking pair_summary.tsv changed after the build. No card number reads them; totals still agree.
- Money recomputed from members.sqlite gifts_card and rankings.tsv: all eight totals, people, gifts, ranks (1 + members above), 433/100,
  283 and 38 with none, $340,050, 29 givers, 8 multi-givers, top three $134,500 = 39.55%, $117,550, Khanna 12/8, other singles 13/$90,250,
  receiver-ledger split, the Foreign Affairs further split, committee and party sums. Warren $0 rests on banking's zero check (with control).
- Givers: all 26 at $300+ named; names, occupations, employers equal donor_gifts.tsv as filed; 3 under $300 folded; METR lines unnamed.
- Dates (R199): all 65 gifts dated by the receiving committee's Schedule A (filing committee = receiver); seeded sample of 8 lines found
  in the .fec files at that date and amount. No PAC gift is drawn.
- Bills: 13 BILLSTATUS files parsed; every role and date right, no withdrawals. Report counts recounted on the either-chamber rule
  (8, 5, 5, 0, 2; own number 1, 1, 1); 10 reports; GAIN's 2 reports without a number; Nov. 12 list of four; Heck names three.
- Words: 22 quotations word for word against saved pages or posts_all.tsv (urls in findings); reposts labelled; post counts recounted.
  Pair-audit recurrence: Moolenaar's @ChinaSelect reposts (15, 7 naming Huang/Nvidia) agree with "0 own, 7 reposted"; no "nothing found"
  wording; Scott's joint committee shown as not yet placed, the NRSC transfer never named or implied.
- Contacts: 10 events against their pages; Khanna's letter has 24 signers (23 others).
- PNGs viewed zoomed (cards 1, 2, 4, 6, 9, 10, 11): marks differ by shape, pattern or direct label, with legends.

## Builder checks and control
`python3 -I tools/checks.py --out audit/checks_run` last line: "checks: 17, FAIL 0" (exit 0).
Own procedure (audit/work/mycheck.py: 36 strings computed from gifts_card/rankings, looked up in cards_text.tsv): 0 missing on the
build. Control: a copy with "Twelve people gave to Khanna" changed to "Eleven" (audit/work/cards_text_planted.tsv) gave 1 missing,
exit 1. The procedure finds a wrong count.

audit: complete
