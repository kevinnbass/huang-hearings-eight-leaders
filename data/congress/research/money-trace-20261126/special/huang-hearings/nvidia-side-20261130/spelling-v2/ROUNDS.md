# nvidia-side-20261130/spelling-v2: rounds

## Round 1 (2026-11-30, ended 2026-11-30T23:18:01Z; congress session d18de85a subagent)
Set out: verify the Warren "Nuidiacarp"/"NUIDIA CORP" instance; find every Nvidia (and, as control, Anthropic) misspelling on lines to or
earmarked for the eight leaders' 22 committees, 2019-2026; per-person context; refunds netted for every counted Nvidia line, both periods
(coordinator's addition); recompute by member and by giver; cards affected. Read-only except this folder.
Sources: lake fec_individual_contributions_2020/2022/2024 (loaded 2026-04-10; full extracts of the 22 committees and conduit earmarks, lake/);
FEC bulk indiv26 of 2026-11-22 (bulk/; lacks Warren's Q3 2026 and most small ActBlue earmarks, so not the main source); the daily e-filing
archive (SSD, `hdd-lock resolve` = solid state): every version of the 22 committees' filings and every ActBlue/WinRed report in force, every line
kept (tools/scan_raw.py on worker2 via wrun, watcher nvidia-spelling-v2-scan, raw/, 527 MB).
Changed (all new, here only): tools/{bulk_eight.sh, scan_raw.py, strings.py, patterns.py, recount.py, tables.py, checks.py, summary.py};
outputs candidates.tsv, new_lines.tsv, refunds.tsv, first_filed.tsv, context_lines.tsv, mellanox_lines.tsv, by_member_v2.tsv, by_giver_v2.tsv,
cards_affected.tsv, spelling_patch.diff (not applied), CHECKS.txt (16 PASS, 0 FAIL, three runs on final bytes), READ_SUMMARY.txt; work/SHA256SUMS.txt.
Result: two strings added (NUIDIA CORP, NUIDIACARP; one giver). Warren 2025-26 709.50 -> 1,959.50 (6 people, 59 gifts); the eight
23,552.45 -> 24,802.45 (30 people). 2020-24: Warren 6,560 -> 8,028 (+2,143 misspelt, -675 refund of 2024-07-02, file 1812571); Khanna 8,250 and
Scott 50 unchanged. No 2025-26 refund to any counted Nvidia giver. Anthropic: no new spelling; control reproduces rankings.tsv for all eight.
R11 (first filed decides): the two 2026 lines were first filed "Nvidia" (2024347), so they count under R11 even without the new spelling.
Mellanox $335 to Khanna (one person) listed apart.
Failed / tried: the bulk file as primary source (it omits Warren's Q3 2026 and most sub-$200 conduit lines): replaced by the raw scan. Cause class: none
(design choice in round).
Next round must check first: post-general reports (due Dec. 3, 2026) and ActBlue/WinRed after Oct. 14 (rerun scan_raw.py: skips done files;
then recount.py, recount.py --plant, tables.py, checks.py, summary.py); whether the session applies spelling_patch.diff to the measurement and the
16 wording changes in cards_affected.tsv (all and banking sets); first-filed versions of 2020-21 amendments (before the archive) were not read.

## Round 2 (2026-11-30; refunds, coordinator's addition): recorded in round 1's entry above (refunds.tsv, CHECKS C4/C7).

## Round 3 (2026-11-30, ended 2026-12-01T00:34:10Z): committees the measurement's list lacks. Entry, files and results: committees-v3/ROUNDS.md.
