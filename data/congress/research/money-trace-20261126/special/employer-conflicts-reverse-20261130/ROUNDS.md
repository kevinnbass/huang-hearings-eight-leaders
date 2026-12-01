# ROUNDS: employer-conflicts-reverse-20261130

## Round 1 (2026-11-30, ended 2026-11-30T22:50:00Z)
- Set out to: measure, over all 1,424 counted lines (donor_gifts.tsv) and the Anthropic-listed earmarked lines of donor_other_federal.tsv, whether the
  receiving committee and the conduit that passed the gift on file the same employer; generalise the Markov/Meeks instance (hfac audit-r5, item C, v10).
- Sources: lake.fec_itcont_2026 first (stale: loaded 2026-04-08, to Feb. 2026; agrees on Markov's lines); FEC bulk indiv26 of 2026-11-22 (one 31 s
  grep pass by giver name, tools/bulk_grep.sh -> work/indiv26_givers.txt, 10,616 lines; SSD, no hdd-lock needed: `hdd-lock resolve` = solid state);
  lake 2022/2024 tables for pre-2025 givers; M/filings/<id>/*.fec for committee lines not in the bulk; raw e-filings of Democracy Engine, AIPAC PAC,
  Zinc, ARI PAC, AIPN PAC (tools/raw_conduits.py; none itemises the earmarks the committees attribute to them); a raw WinRed Q3 sample (C6, C7).
- Changed (all new, this folder only): tools/{names.py, bulk_grep.sh, measure.py, raw_conduits.py, checks.py, proposed_check.py, summary.py};
  outputs pairs.tsv e2ffde34, conflicts.tsv 9ed376a4, by_giver_employers.tsv d6de8da2, by_giver_switch_gifts.tsv, by_giver.tsv, top20_givers.tsv,
  by_member.tsv b7e88479, class_totals.tsv, markov.tsv, card_sentences.tsv 55d77eb3, READ_SUMMARY.txt 65819772, CHECKS.txt (8 PASS, 0 FAIL),
  controls/ (plant run in work/plant, proposed-check real run exit 1 with 24 unlisted, control listing exit 0).
- Result: committee Anthropic / conduit other: 20 counted lines, $83,750, 5 givers (Templeton 8 FACEBOOK, Markov 8 OPENAI, Evans 2 NOT EMPLOYED,
  Ziegler 1 MIT, Schmidt 1 STANFORD UNIVERSITY), 15 sets; none listed. Other direction 16 lines $74,887, 2 not in k2 list (Lai/wiener, Smith/kelly).
- Failed / tried: first pass mis-classed counted conduit rows whose bulk line was not located (fixed: counted row is the conduit side); exact-amount
  match missed conduit totals the committee splits (fixed: sum of the day, then nearest line flagged "amount differs"); pack rows carry no employer
  (fixed: committee line from the bulk by name/day/amount, else class "committee employer not read", 3 lines $19,000); 48-hour notices after Oct. 14,
  2026 (63 lines) are "not decidable yet" until the post-general conduit reports (due Dec. 3, 2026). Cause class: defect (own script), fixed in round.
- Next round must check first: rerun tools/measure.py after ActBlue/WinRed post-general reports land (63 notice lines + any October gifts);
  whether the session adopts the reverse direction in complete/k2/employer_conflicts.tsv and the proposed check; the 61 "no conduit line found"
  lines (mostly committees naming Democracy Engine / ARI PAC / AIPN / Zinc / WinRed where the named conduit files no line); identity caveat in the
  per-person view (name + ZIP5; LIN,TAO has a proven split, Ziegler's MIT lines share his Anthropic ZIP5).
