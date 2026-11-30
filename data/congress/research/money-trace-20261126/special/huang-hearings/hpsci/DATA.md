# hpsci pair set (House Intelligence: Crawford, chair; Himes, ranking member) — data

Start here: `tables/pair_summary.tsv` (one row per member; read by the combined four-pair set). Run order, from this folder:
`python3 -I tools/collect.py` (copies cited pages into pages/, writes pages/SOURCES.tsv with sha256) ->
`python3 -I tools/build_tables.py` (tables/) -> `python3 -I tools/build_cards.py` (build/) ->
`<owner's machine>/python <congress>/scripts/alt_member_dossier_x_capture.py build/jobs.json` (PNGs) ->
`python3 -I -B tools/checks.py` (build/checks/checks.tsv; last line "checks: 15, FAIL 0").

| table | one row is | built from |
|---|---|---|
| member_<key>.json | the member's whole record | scripts/member_db.py --member (members.sqlite, read only) |
| gifts.tsv | one counted FEC line (employer Anthropic as filed) | member record gifts_on_card; sums equal rankings.tsv counted |
| gifts_employer_as_filed.tsv | the employer string of each counted line | member record gifts_in_filings |
| other_money.tsv | AnthroPAC gift or LD-203 gift by a lobbyist named for Anthropic | member record (not in totals) |
| not_counted.tsv | a line the card does not count, with why | member record gk_other_employer_all |
| jfc.tsv | Crawford Victory Committee: given vs reported passed on | member record jfc_share (+ FEC filings list checked 2026-11-29) |
| ranks.tsv | rankings.tsv row, both members | rankings.tsv |
| committee_members.tsv | HLIG member (27: 26 voting, 1 delegate) with counted $ | pages/cl-committee-membership-current.html + rankings.tsv |
| house_counted.tsv | House members (433, candidate set excluded), with any | rankings.tsv |
| bills.tsv | Crawford's chip-export bill named by Anthropic reports (own number or Senate companion) | bills/companion_counts.tsv, member_named_bills.tsv |
| reports.tsv | an Anthropic LD-2 naming one of them | bills/anthropic_report_bills.tsv |
| subject_bills.tsv | the members' AI / chip bills (named or not) | bills/member_subject_bills.tsv |
| ld2_census.tsv | each of the 80 saved Anthropic LD-2s, flags for H.R. 9624, H.R. 5167, S. 4615, H.R. 2683 (+ H.R. 6875 control) | lanes/mt6-crawford/pages/ld2-*.html |
| quotes.tsv | a quotation, checked word for word against its source | tools/quotes_spec.tsv + pages/ + posts_all.tsv |
| posts_matched.tsv / posts_span.tsv | posts naming Huang, Nvidia, chips, export controls, Megaspeed or Lutnick (regex on text) / collection span | posts_all.tsv (stance never used) |
| hearing_sources.tsv | the documents for the Dec. 1 interview | pages/ |
| reconcile_chairmen_repo.tsv | a figure of the published chairmen report vs this set, with reason | /home/kevin/code/huang-three-chairmen-ties/research (read only) |
| pair_summary.tsv | one row per member for the combined set | build_cards.py |

v7 tables (audit-r3 fix round, 2026-11-30):

| table | one row is | built from |
|---|---|---|
| lda_on_file.tsv | one company: filings in the saved LDA listing and the last posted (Anthropic: Oct. 21, 2026, 7b077098) | pages/lda-api-*.json |
| chairmen_four_both_sides.tsv | one of the chairmen's four bills (Nov. 12): reports filed for Anthropic and for Nvidia naming it, first posted | pages/lda-api-*.json (latest version per report) |
| himes_bills_vs_nvidia.tsv | one Himes bill: Nvidia filings naming it or a related bill (+ control row: Crawford's four) | himes_bills_vs_reports.tsv, pages/lda-api-nvidia-*.json |
| anthropac_same_day.tsv | one AnthroPAC gift: members of Congress it gave to that day, receipt date | research/hard_money.csv (pack table, read only) |
| terms.tsv | one plain-words definition or name on a card, with the page and phrase it rests on | pages/ |
| other_money.tsv (changed) | lobbyist gift now dated by the receiving committee (FEC 1976862, Apr. 14); LD-203 date in ld203_date | pages/fec-1976862.fec |

## v8 tables (Nvidia's side; AnthroPAC's same-day counts), 2026-11-30
- tables/nvidia_side.tsv: per member, gifts from people who list Nvidia as their employer (rows copied from special/huang-hearings/nvidia-side-20261130/tables/by_member.tsv; pages/nvidia-side-*.tsv), with this round's own read of the filings.
- tables/nvidia_confirm.tsv, nvidia_confirm_lines.tsv: every filing of Crawford's and Himes's five committees in fec-efile-bulk (113), Nvidia lines 0, Anthropic lines (control) 27; conduit lines from the measurement's raw scan (0 Nvidia, 6 Anthropic). Built by tools/nvidia_confirm.py.
- tables/nvpac.tsv: NVIDIA Corporation Employees Federal PAC, Form 1 Aug. 27, 2026; its one report (Aug. 17-Sept. 30, 2026) has no gift line.
- tables/trade_pacs.tsv: SIA, ITI and TechNet PACs' gifts to the two (none; not printed on the cards).
- tables/anthropac_days.tsv, anthropac_days_summary.tsv: AnthroPAC's Schedule B lines of July 7 and Sept. 25, 2026, each mapped to a serving member (candidate id or leadership-PAC sponsor) or marked as another committee. Replaces anthropac_same_day.tsv (from research/hard_money.csv, which holds duplicate rows) on card 5.
