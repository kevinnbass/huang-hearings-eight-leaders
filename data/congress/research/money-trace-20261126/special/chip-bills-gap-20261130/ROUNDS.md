# chip-bills-gap-20261130 ROUNDS

## Round 1 (2026-11-30, inline subagent of congress session d18de85a)
- Set out to: measure the general gap behind the H.R. 6322 instance (Crawford "all four chip-export bills"): define the class from the project's
  rule, build the 119th list independently, compare with the table and five hearing sets, the eight leaders, the contradicted sentences, all members.
- Inputs: lake (congress_bills / cosponsors end 2026-06-18); govinfo bulk zips saved by lane mt6-allen (20,220 records, to 2026-11-26; sha256 in
  inputs.tsv); 27 status files fetched fresh 2026-11-30 22:53-22:54Z (pages/SOURCES.tsv, no change); LD-2 JSONs in the nvidia nv13_v4 raw/lda.
- Changed (this folder only): tools/{scan_bulk,candidates,project_rule,proposed_rule,dump,analyze,cards_scan,check_chip_bills,controls}.py,
  tools/classes.tsv; outputs bills.tsv, leaders.tsv, leaders_borderline.tsv, report_hits.tsv, contradictions.tsv, members_affected.tsv,
  cards_printed_counts.tsv, chip_export_reference.tsv, controls.tsv, inputs.tsv, PROPOSED_FIX.txt, READ_SUMMARY.txt. Work files in
  /mnt/work/congress/chip-bills-gap-20261130 (scan jsonl, candidate tables, planted copies).
- Failed / fixed: C1 control first FAILED (broad filter missed S. 3519: no summary, no subjects, no chip word in title); cause class defect in my
  filter; fixed by a title-level export-control term branch; rerun all, controls pass. Card-count scan first counted S.Res. 598 as a bill and the
  "named" count on Moolenaar's lead as a denominator; fixed (resolution apart; named counts unaffected).
- Did not work: one-sentence regex alone cannot find H.R. 9546 (status record silent); found only via the saved sponsor release.
- Next round must check first: whether the owner applied PROPOSED_FIX (rerun tools/check_chip_bills.py against bills/member_subject_bills.tsv);
  newer status files after 2026-11-30; summaries added to the 13,808 summary-less records; the posted Warner set is not to be changed.
