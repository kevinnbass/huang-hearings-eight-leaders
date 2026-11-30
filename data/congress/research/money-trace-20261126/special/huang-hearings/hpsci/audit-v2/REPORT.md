# Audit v2 re-read: hpsci pair set (Crawford, Himes)

Auditor: independent subagent; did not build or first audit the set. Scope: the 9 dispositions, every added sentence in
diff_v1_v2.tsv, a fairness read of every headline, a whole-card look at every PNG, and the 99.0% before/after test.
Cards judged: cards/SHA256SUMS as of 2026-11-30 04:36Z (hpsci-4.png da15b36b…, rebuilt under ruling R199; others unchanged).

findings.tsv: 26 rows. 23 confirmed, 3 wording, 0 wrong, 0 not supported, 0 cannot check.

## Dispositions (A10 A11 A14 A21 A22 A23 A29 A30 A33)
All nine true of the v2 card. A23 is superseded: per Kevin's ruling R199 (rulings.tsv) the builder moved the AnthroPAC
squares back to the PAC's own reported dates; checked after the builder's ROUNDS.md addendum appeared, against AnthroPAC's
Schedule B lines (2007147.fec 2026-07-07 $1,000; 2031402.fec 2026-09-25 $2,000) and the recipients' lines (Aug. 5, Sept. 30).
A33 checked in the republished chairmen repository itself (v4, commit 56d2478), not only in reconcile_chairmen_repo.tsv.

## Added sentences
Every number recomputed from tables/gifts.tsv (81.2%, $60,500, $14,000, $22,000); quotations L2 and T2 found word for word;
signers from the letter; H.R. 9624 date from the bill text; METR lines in 1919777.fec (SA11A.15872/15873, $6,000).

## Not confirmed
- V16 (card 4, wording): the L2 quotation stops mid-sentence with a period inside the quotation marks ("... concerns.");
  the letter goes on "regarding the PRC's access to sensitive U.S. technology and information" and is about Huang's dealings
  with a Megaspeed executive. "Cites news" leaves that out.
- V21 (card 7, wording): "every saved page ... in pages/SOURCES.tsv": two saved index pages (controls, uncited) and the .txt
  extracts have no row (the index pages are in SHA256SUMS).
- V25 (card 7, wording, unchanged from v1, outside scope): the Bills clause "the 80 saved reports ... for H.R. 9624 ..." has no verb.

## Fairness and the 99.0% test
Headlines state counts, a date window or the members' own words; card 4 now speaks of timing only. No line on any card frames
money as before or after an event. All 11 counted gifts are dated Aug. 28, 2025 or later, consistent with 99.0% of
Anthropic-employee dollars to serving members dated after June 25, 2025. Card 6 and all cards: no not-counted name, no address
word (scan with a planted control that matched).

## Checks
`python3 -I -B tools/checks.py` (after the R199 rebuild), exit 0, last line: "checks: 24, FAIL 0".

audit: complete
