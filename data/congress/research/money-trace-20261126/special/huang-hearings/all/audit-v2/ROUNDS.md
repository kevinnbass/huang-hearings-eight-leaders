# ROUNDS (audit-v2)

## Round 1 (2026-11-30T05:14:01Z): short re-read of v2 (16 cards)
- Set out to: check the 13 dispositions, the new card 10 (NRSC), the card 2 detail strip, the card 1, 7 and 16 claims,
  "hearings" and Dec. 1 wording, the fairness of every headline and a zoomed look at every PNG; run checks.py with a planted control.
- Changed (this folder only): findings.tsv (43 rows: 33 confirmed, 8 wording, 2 wrong), REPORT.md, checks_run/
  (checks_result.tsv, checks_run.log, cards_text_planted.tsv), DONE. Auditor scripts and PNG crops are in the session
  scratchpad (av2/), not here.
- Results: checks.py "checks: 18, FAIL 0" (exit 0, 05:10:05Z). Own check: PASS 0 on the build, FAIL 1 on the planted copy.
- Did not work: name matching in the NRSC rescan at first missed every line because the .fec fields are quoted and my column
  offsets were wrong; fixed by stripping quotes and using columns 7/8 (name), 19-21 (date, amount, aggregate).
- Cause classes of the two wrong findings: a defect (card 2 sideways dot shift up to ±34 days); a disposition applied to the
  docstring only (C11 label).
- Next round must check first: the dot placement on card 2 (the Scott lane against the June 10 star); the C11 label; the 8
  wording rows; the post-general reports due Dec. 3 (Khanna's Jandali lines; the Crawford and Scott joint committees).
