# China-committee pair set (Moolenaar, chair; Khanna, ranking member): data

Folder: research/money-trace-20261126/special/huang-hearings/china. Built 2026-11-29 (local), round 1.
Run in order: `python3 -I tools/gather_pages.py` (copies saved pages, sha256 in pages/SOURCES.tsv), `python3 -I tools/nvidia_compare.py`
(on main), `python3 -I tools/build_tables.py`, `python3 -I tools/build_cards.py`, capture
(`/home/kevin/.venvs/memes/bin/python scripts/alt_member_dossier_x_capture.py build/jobs.json`), `python3 -I tools/checks.py` (last line `checks: 15, FAIL 0`).

| Table | One row is | From |
|---|---|---|
| tables/gifts.tsv | one counted gift (24) | M/donor_gifts.tsv (counted basis of rankings.tsv; filing pointers) |
| tables/givers.tsv | one giver (15), dollars to each, rank among Anthropic-filed givers by dollars to serving members (ties share) | donor_gifts.tsv, donors.tsv |
| tables/pair_summary.tsv | one member: post, counted $, rank, givers, gifts, dates, largest gift, Huang/Nvidia/chip post counts, bills named by Anthropic reports, Nvidia comparison | the tables here; READ BY the four-pair combined set |
| tables/bills.tsv | one bill (6): roles and dates (status XML), Anthropic reports own/companion/either, Nvidia reports (current filings), Nov. 12 release flag, GAIN AI Act title-only extras | M/bills/*, /home/kevin/nvidia/research/lobbying_filings.csv, pages/repo-lobbying_family_reports.csv |
| tables/anthropic_reports.tsv | one Anthropic LD-2 naming any of the 6 bills (9) | M/bills/anthropic_report_bills.tsv |
| tables/other_subject_bills.tsv | one AI/chip bill of a member that no Anthropic report names (11 + 12) | M/bills/member_subject_bills.tsv; titles lake.congress_bills (tables/lake_bill_titles.tsv) and lane XMLs |
| tables/posts.tsv | one post naming Huang/Nvidia or chips (text read; stance column never used) | research/posts-study-20261126/posts_all.tsv |
| tables/nvidia.tsv | Nvidia employees and lobbyists per member | shared builder functions nvidia_facts, lobbyist_rows (read-only import) |
| tables/repo_reconcile.tsv | the published three-chairmen repo figure for Moolenaar vs this count | pages/repo-nv13_numbers.csv |
| tables/lake_meeting_check.tsv | lake.congress_committee_meetings: max date, control hit (June 25, 2025), hits after Nov. 1, 2026 | lake-psql |
| tools/landmarks_manual.tsv | one dated landmark with the phrase that proves its date in a saved page | pages/ |
| tools/quotes.tsv | every quotation printed, with its source | pages/, tables/posts.tsv |
| build/timeline_marks.tsv, build/cards_text.tsv | every mark drawn; every card's visible text | build_cards.py |

## Added in v2 (2026-11-29)
- tables/not_counted.tsv: lines filed with Anthropic as employer that are not counted (reattribution memo lines; ruling audit-a5-27), with file and line number.
- tables/baseline.tsv: share of Anthropic-employee dollars dated after June 25, 2025, for all serving members and for this pair (not printed on a card).
- tables/anthropic_lobbyist_rows.tsv: every row in M/lobbyists/ (lob_named, lob_not_counted, lob_recipient_side) naming the pair, with status and reason; none counted.
- tables/nvidia.tsv: + nv_lob_searched, nv_lob_source (Khanna: not searched; nv_lob_usd blank).
- tables/pair_summary.tsv: + nvidia_lobbyists_searched, anthropic_lobbyist_rows_read_not_counted.
- tables/repo_reconcile.tsv: against repo v4 (commit 56d2478): $31,750 / 6 people, difference $0; the earlier $28,000 / 4 noted.
- build/timeline_placed.tsv: x, y, r of every mark drawn on card 2 (overlap check C22).
- audit/dispositions.tsv: one row per non-confirmed round-1 finding.

## Added in v4 (2026-11-30, cross-check X04/X05/X06/X12)
- tools/xcheck_pages.py: copies the primary files (pages/xc-*, ld2-b0e6f976...) with sha256 into pages/SOURCES.tsv; run before build_tables.py.
- tables/jfc.tsv: joint fundraising committees of the pair (committee master designation J), reports on file, Anthropic lines (0), ARI PAC gift.
- tables/nvidia_lobbyists_wider.tsv: every LD-203 item to Moolenaar from 2025 by a lobbyist at a firm filing for Nvidia; whether the firm filed for Nvidia that quarter and whether the lobbyist is named on those filings.
- tables/lobbyist_other_clients.tsv: Navigators items to Moolenaar and whether the lobbyist was named on the firm's ARI filing that quarter.
- tables/anthropic_reports.tsv: now on the companion rule (adds companion-only reports; columns senate_twins_only, basis).
