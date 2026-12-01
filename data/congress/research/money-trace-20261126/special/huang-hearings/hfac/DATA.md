# hfac: Mast and Meeks (House Foreign Affairs), Huang's Dec. 1 interview: tables

Built 2026-11-29 by tools/build_tables.py, tools/landmarks.py, tools/facts.py (all read-only on the project; inputs and sha256 in tables/inputs.tsv).

| table | one row is | from |
|---|---|---|
| gifts.tsv | one counted gift (21) | members.sqlite gifts_card |
| anthropac.tsv | AnthroPAC payment (2) | members.sqlite pac_gifts_pack |
| jfc_shares.tsv | one recipient's share of a joint-committee gift | M/jfc_all/jfc_member_shares.tsv (memo lines) |
| where_ended.tsv | member x recipient committee, dollars | gifts.tsv + jfc_shares.tsv |
| ranks.tsv | member's counted total and rank | M/rankings.tsv |
| givers.tsv | one giver (13): to Mast, to Meeks, other hearing leaders given to | members.sqlite donor_member |
| committee_posts.tsv | member's HFAC post | pages/cl-committee-membership-current.html |
| bills.tsv | bill approved by HFAC or Meeks's own chip bill | tables/committee_approved_chip_bills.tsv, member_subject_bills.tsv |
| committee_approved_chip_bills.tsv | v11: the seven chip-export bills HFAC approved (the shared M/bills table's four plus H.R. 6322, 6058, 8287 of April 22, 2026), report counts, Mast/Meeks roles | M/bills/committee_approved_chip_bills.tsv; special/chip-bills-gap-20261130 bills.tsv, leaders.tsv; pages/BILLSTATUS-119<code>.xml |
| committee_votes.tsv | committee's recorded vote | pages/BILLSTATUS-119<code>.xml |
| bill_reports.tsv | bill x company: lobbying reports listing it by own number | /home/kevin/nvidia/research/lobbying_bill_reports.csv |
| hr6875_report_dates.tsv | Anthropic report naming H.R. 6875 (8) | M/bills/anthropic_report_bills.tsv |
| hr6875_roles.tsv / hr6875_reports.tsv | member's role; report uuids | M/bills/member_named_bills.tsv |
| posts_huang.tsv | post naming Huang/Nvidia/chips (text match; "Jensen Beach" is the control and is excluded) | posts_all.tsv |
| posts_span.tsv | first/last date of each member's posts in the collection | posts_all.tsv |
| landmarks.tsv | dated landmark with page and passage (13) | pages/ |
| quotes.tsv | quotation printed on a card | pages/, posts_all.tsv |
| pfa_ad_mast.tsv | Public First Action's Google ad aimed at FL-21 zip codes | pages/repo-google-political-ads-pfa-20260916.csv (three-chairmen repository) |
| pfa_tv_mast.tsv | Public First Action's broadcast TV orders and aired spots in Mast's market (v5) | pages/fcc-*.txt (stations' FCC political files, via the three-chairmen repository) |
| reconcile_repo.tsv | Mast total: repository vs this set, and the 4 lines only here (fields swapped) | pages/repo-employee_gifts.csv, members.sqlite donor_gifts |
| anthropac.tsv (v2) | date = the day AnthroPAC reported sending it (ruling R199); receipt_date = the campaign's Schedule A date | members.sqlite anthropac_two_sides |
| facts.tsv | every number the cards print, with how | tools/facts.py |
| pair_summary.tsv | one row per member for the combined four-pair set | facts |

Date rule (ruling R199, Kevin, 2026-11-30): PAC gifts are dated the day the PAC reported sending them; individuals' gifts the day the committee reported receiving them.
Superseded (A089): reconcile_repo.tsv and pages/repo-employee_gifts.csv record the three-chairmen repository's earlier version ($43,000 / 5); its v4 (56d2478) gives $57,000 / 7.
| ranks.tsv (v6) | + rank_text_counted: "#<rank_counted> of all 433 House members" ("(tied)" when shared); the cards print rank_counted, never printed_rank_text (R200) | M/rankings.tsv |
| pfa_ad_zips_cd.tsv (v6) | one zip code of the Google entry: the 119th-Congress districts it touches, FL-21 land share, in / wholly in FL-21 | pages/census-tab20_cd11920_zcta520_natl.txt |
| pfa_release_list.tsv (v6) | one name listed in Public First Action's July 17 release, with the count the release states (12; it lists 11) | pages/txt/pfa-consensus-20260717.html.txt |
| audit-r200/findings.tsv, dispositions.tsv (v6) | card 6 ads row re-read element by element; one disposition per changed element | |
| window_house.tsv (v7) | House members (chamber H in M/rankings.tsv) with gifts dated April 29 to May 11, 2026, counted basis; card 2's comparison | window_members.tsv; M/rankings.tsv |
| anthropac_jun29.tsv (v7) | every gift AnthroPAC's own June 2026 report dates June 29, 2026 (13): recipient as filed, entity, amount, member or other committee | pages/anthropac-1999114.fec |
| nrcc_memo_mast.tsv (v7) | the NRCC's memo line naming the $3,000 share of Rishi Gupta's gift through Mast Victory Committee, with the file's sha256 | M/filings/C00075820/2000696.fec |
| nvidia_gifts_check.tsv (v7) | Schedule A lines naming Nvidia (and, as control, Anthropic) in the six committees' filings on file | M/filings/<committee>/*.fec |
| nvidia_bill_reports.tsv (v7) | Nvidia's lobbying reports naming each bill or its Senate companion (in-house, outside, companion only) | the nvidia session's reports_naming_bills.tsv (sha256 in nvidia_session_input.tsv) |
| audit-r3/dispositions.tsv, card6_reverify.tsv (v7) | one disposition per non-confirmed r3 finding and planted control; every card 6 number re-read from its primary file | |
| nvidia_side.tsv (v8) | member: Nvidia-employer gifts by the Anthropic rule (N by_member.tsv), N's Anthropic control against this set's totals, committees and reports read | nvidia-side-20261130/tables (sha256 in pages/SOURCES.tsv) |
| nvidia_side_rows.tsv (v8) | N's gifts_nvidia.tsv rows for Mast and Meeks (summary rows: reports read, nothing counted) | nvidia-side-20261130/tables/gifts_nvidia.tsv |
| conduit_reports.tsv (v8) | ActBlue's and WinRed's report versions in force (latest file per coverage), Jan. 2025 to Oct. 14, 2026 | M/fec-efile-bulk/index.tsv |
| trade_pac_gifts.tsv (v8) | one gift from a trade group's PAC to Mast or Meeks: the PAC's own SB23 line re-read in pages/fec-<pac>pac-<file>.fec (= archive copy), the campaign's SA11C receipt | N pac_gifts.tsv; pages/ |
| trade_groups.tsv (v8) | SIA, ITI, TechNet, NVPAC: reports read, lines seen, gifts to each member, member list (Nvidia/Anthropic listed) | N pac_reports_read.tsv; pages/<group>-members.txt |
| nvpac.tsv (v8) | Nvidia's PAC: Form 1 date, its one report's coverage, Schedule B lines by kind | pages/fec-nvpac-2009877.fec, fec-nvpac-2022059.fec |
| letter_image_read.tsv (v8) | each quoted phrase of the Nov. 12 letter, read against the scan's image | pages/hfac-letter-huang-20261112.pdf |
| lobbyists.tsv (v9) | lobbyist measurement's by_member rows for Mast, Meeks and the eight summed (both companies: named, other, firm PAC, LD-203 through June 2026, committee-report-only, doubt) | L = lobbyists-both-20261130/tables/by_member.tsv |
| lobbyists_rows.tsv (v9) | L's gifts.tsv rows for Mast and Meeks, every status (counted, not counted, shown apart), with LD-203 uuids and FEC file/line pointers | L tables/gifts.tsv |
| lobbyists_firms.tsv (v9) | counted rows by member, company and firm: gifts, lobbyists, named / other / firm PAC dollars, first and last date, LD-203 and doubt dollars | lobbyists_rows.tsv |
| lobbyists_firm_reg.tsv (v9) | each firm's registration for the company (effective date, termination) | L tables/roster.tsv |
| lobbyists_confirm.tsv (v9) | every counted lobbyist gift re-read: the committee's FEC line (M/filings) and the lobbyist's LD-203 item (L raw/ld203) | M/filings; L raw/ld203 |
| fec_rule.tsv (v9) | each part of the small-gift sentence, found on a saved FEC or eCFR page (sha256) | pages/fec-help-*.html, pages/ecfr-11cfr104.3.html |
| window_house_candidates.tsv (v9) | House candidates (rankings.tsv is_candidate=yes) with gifts in Mast's 13 days, listed apart from the 433 | window_members.tsv; M/rankings.tsv |
| lobbyists*.tsv (v10) | rebuilt from the corrected lobbyist measurement (L v2: gifts.tsv counted/bucket/gift_date by R199; by_member.tsv every basis); doubt columns are 0 in v2; firm dates are L's gift_date | L v2 tables |
| employer_sources.tsv, employer_sources_summary.tsv (v10) | every counted Anthropic gift: employer on the committee's line vs. on each ActBlue/WinRed earmark of it; Nvidia lines by either source; rule R10/R36 applied to both companies | M/filings; nvidia-side raw conduit scan; conduit_giver_lines.tsv |
| conduit_giver_lines.tsv (v10) | every ActBlue/WinRed earmark line (any employer) to Mast's or Meeks's committees from a counted giver's surname, in the conduit report versions in force for the gift dates | M/fec-efile-bulk (tools/conduit_scan_givers.py) |
