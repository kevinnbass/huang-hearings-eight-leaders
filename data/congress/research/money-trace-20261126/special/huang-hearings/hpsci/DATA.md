# hpsci pair set (House Intelligence: Crawford, chair; Himes, ranking member) — data

Start here: `tables/pair_summary.tsv` (one row per member; read by the combined four-pair set). Run order, from this folder:
`python3 -I tools/collect.py` (copies cited pages into pages/, writes pages/SOURCES.tsv with sha256) ->
`python3 -I tools/build_tables.py` (tables/) -> `python3 -I tools/build_cards.py` (build/) ->
`/home/kevin/.venvs/memes/bin/python <congress>/scripts/alt_member_dossier_x_capture.py build/jobs.json` (PNGs) ->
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
