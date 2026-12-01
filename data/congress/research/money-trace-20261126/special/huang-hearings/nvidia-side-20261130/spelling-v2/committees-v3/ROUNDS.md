# nvidia-side-20261130/spelling-v2/committees-v3: rounds

## Round 3 of spelling-v2 (2026-11-30, ended 2026-12-01T00:34:10Z; congress session d18de85a subagent)
Set out: the reader's finding that the earlier-years Warren figure covers her Senate committee only (Warren for President left out); build every
committee of the eight for 2020-2026; count both companies at the committees the measurement lacks, both periods; cards whose words are wider than
their scope. Read-only elsewhere.
Sources: lake fec_candidate_committee_linkages_2020-2026, fec_committee_master_2020-2026, fec_committee_transfers_2020-2024 (lake/);
lake fec_individual_contributions_2020/2022/2024 (strings and company lines at the added committees; 22Y refunds); FEC bulk indiv26 (cross-check);
the daily e-filing archive (SSD): every filing of the 36 added committees and every ActBlue/WinRed line naming one (tools/scan_raw_added.py on a
worker via wrun, watcher nvidia-committees-v3-scan, raw/).
Changed (all new, here only): tools/{ids.py, committees.py, early3.py, fuzzy_added.py, scan_raw_added.py, recount3.py, tables3.py, checks3.py,
summary3.py}; committees.tsv, added_lines.tsv, shared_context.tsv, refunds_v3.tsv, by_member_v3.tsv, cards_affected.tsv, READ_SUMMARY.txt,
CHECKS.txt (11 PASS, 0 FAIL, three runs on final bytes); work/SHA256SUMS.txt.
Result: instance verified (,377, 46 gifts, 24 people, Jan. 3 - Mar. 23, 2020); whole 2020 cycle at Warren for President $23,784 (190 lines,
37 people, from March 31, 2019); Warren 2020-24 $8,028 -> $31,812 (40 people); the eight 2020-24 Nvidia $16,328 -> $40,112. Nothing else moves;
2025-26 unchanged for both companies; Anthropic 2020-24 still nothing. Context: One Team Senate Majority (shared, Scott) holds $487,392.55 from 18
people who list Anthropic, no share on Scott's reports through Sept. 30, 2026.
Failed / tried: linkage and sponsor ids alone miss leadership PACs and joint committees (cand_id blank in the master): added name search and transfer
tables. The bulk carries no share memo lines for shared joint committees (limit stated). Cause class: none (design in round).
Next round must check first: Scott's post-general / year-end reports for One Team Senate Majority shares naming Anthropic givers (R38 would count
them); whether the session adopts wording (b) in all card 12 and banking card 1.
