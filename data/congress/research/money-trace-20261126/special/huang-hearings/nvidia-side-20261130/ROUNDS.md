# nvidia-side-20261130: rounds

## Round 1 (2026-11-30, 19:47Z - 20:06Z; congress session d18de85a subagent)
Set out: count, by the Anthropic rule, gifts from people who list Nvidia as employer to the eight Huang-hearing leaders; Nvidia's PAC and
trade-group PACs; controls; reconcile with what the hearing sets print.
Changed (all new, in this folder only; project read-only):
- tools/bulk_scan.py (raw byte scan of the e-filing archive: 21 ActBlue/WinRed report versions in force, 453 filings of the eight's
  committees and the NRSC; ran on worker2 via wrun, registered watcher nvidia-side-bulkscan, done marker raw/SCAN_DONE)
- tools/indiv26_grep.sh (FEC bulk indiv26 of 2026-11-22; watcher nvidia-side-indiv26, marker bulkfile/GREP_DONE)
- tools/count.py (fec_member_money.lines_for with WORD swapped; conduit earmarks; 48-hour notices), tools/pac_scan.py,
  tools/write_tables.py, tools/checks.py; lake/*.tsv (lake-psql, 2020-2026); nvpac/ (NVPAC Form 1 2009877, Q3 2022059, sha256 in work/)
- tables/: gifts_nvidia.tsv, by_member.tsv, by_giver.tsv, gifts_nvidia_2020_2024.tsv, control_anthropic.tsv, committees_read.tsv,
  pac_gifts.tsv, pac_reports_read.tsv, broad_hits_read.tsv; CHECKS.txt; READ_SUMMARY.txt; hashes work/SHA256SUMS.txt
Result: Nvidia-employer Khanna $22,760/22, Scott $82.95/2, Warren $709.50/5, others $0; Anthropic control exact for all eight;
CHECKS 0 FAIL three runs on final bytes.
Failed on the way (cause class: defect, fixed): conduit earmark id read from the wrong field for WinRed (purpose, not memo); a $7,000
earmark booked by the campaign as 2 x $3,500 was double counted (Meeks control 74,000) -> split matching within 3 days; K2 compared
2024 reports the ledger does not read -> window 2025 on; quoted NRSC fields. Each was caught by the Anthropic control or K2.
Found: NVPAC exists (Aug. 27, 2026; the all set's "no committee ... (list of May 15, 2026)" is stale); conduit-only and notice-only
lines change banking's Scott $0 / Warren $54 and china's Khanna $18,069/9 like-for-like; SIA PAC -> Meeks $2,500 (new).
Next round must check first: post-general reports (due Dec. 3, 2026) of the 22 committees, NVPAC's post-general/year-end report,
ActBlue/WinRed reports after Oct. 14; rerun `python3 -I tools/bulk_scan.py raw` (skips done members; delete nothing: move old raw
files aside), then count.py, write_tables.py, checks.py.
