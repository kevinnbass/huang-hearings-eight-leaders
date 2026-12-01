# Banking pair (Scott, chair; Warren, ranking member): tables

Built by `python3 -I tools/build_tables.py` (writes only `tables/`). Cards: `python3 -I tools/build_cards.py`, then the project capture script on `build/jobs.json`. Checks: `python3 -I tools/checks.py` (writes only `build/checks/`).

| table | rows | what |
|---|---|---|
| `gifts.tsv` | 9 | Scott: each Schedule A line of the Tim Scott Victory Fund (C00776526) report 2026545 with employer filed as Anthropic (whole word): date, dollars, name, employer and occupation as filed, transaction id, WinRed earmark. No address column. |
| `fund_q3.tsv` | 1 | The fund's July–Sept. 2026 report: receipts, itemised individual total (= summary line 11ai, asserted), Anthropic share, transfers out, cash at close; cross-checked with dossier-scott/committee_status.tsv. |
| `fund_transfers_q3.tsv` | 2 | The fund's transfers out (SB22) in the quarter: both to the NRSC, Aug. 28, 2026. |
| `where_it_went.tsv` | 1 | Scott's row of the project's receiver-basis table (complete/k2/where_it_went_by_member.tsv): own $0, party $0, other $0, in no report yet $75,000. |
| `warren_zero_check.tsv` | 23 | Warren's $0: every report on disk of her campaign (C00500843), joint committee (C00916700) and leadership PAC (C00912543), Schedule A lines and lines naming Anthropic (whole word) = 0; plus the control row (same test on Scott's fund report: 9 lines, $75,000). |
| `senate_counted.tsv` | 100 | Serving senators' counted dollars and rank (rankings.tsv; candidates left out). |
| `bills.tsv` | 7 | Senate bills referred to Banking: 5 named in Anthropic lobbying reports and 2 chip-export bills not named; each member's role and date, actions after referral, Anthropic report counts (own/firm), House version and its committee or floor action. From the status files in pages/. |
| `anthropic_reports.tsv` | 13 | Report-by-bill rows (bills/anthropic_report_bills.tsv) for those bills. |
| `member_named_bills.tsv` | 6 | The project's named-bills rows for both members (all committees; adds KOSA for Warren). |
| `posts_on_topic.tsv` | 11 | Both members' posts in the window (Oct. 27–Nov. 26, 2026) whose own text names Huang/Jensen, Nvidia, chips/export controls or Anthropic/Amodei (rule RULE in build_tables.py; the stance column is never read). |
| `post_counts.tsv` | 2 | Counts per member: posts, own posts, own posts per tag. |
| `events.tsv` | 31 | Dated landmarks for the timeline, each with its saved page or table. |
| `quotes.tsv` | 11 | Quotations from saved pages, found word for word (asserted). |
| `facts.tsv` | 63 | Every figure the cards print, with its source. |
| `pair_summary.tsv` | 2 | One row per member for the later combined set (all four pairs). |

Build outputs: `build/banking-<n>.html/.png`, `build/cards_text.tsv` (visible text), `build/numbers.tsv` (every number printed with its source), `build/checks/checks_result.tsv`.

## v2 tables (audit applied, 2026-11-30)
| table | rows | what |
|---|---|---|
| `scott_all_reports_check.tsv` | 22 | The whole-word Anthropic test on all of Scott's reports on disk (campaign C00540302, joint committee C00776526, leadership PACs C00827519 and C00495887), Jan. 1, 2025 to Sept. 30, 2026: 9 lines, all in 2026545; substring count kept as a control. |
| `nrsc_jfc_attrib.tsv` | 13 | The NRSC's August 2026 report (filing 2014360): the memo lines under the two Aug. 28 transfers from the Tim Scott Victory Fund (surname, first name, date, dollars as filed; no address); `one_of_the_nine` = no for all. |
| `anthropic_reports_either.tsv` | 21 | Report-by-bill rows under the companion rule (a report counts when it names the Senate bill or its House version): companion_reports.tsv (Anthropic side) plus anthropic_report_bills.tsv. 10 distinct reports for the five named bills. |
| `blade_original.tsv` | 4 | S. 5252's sponsor and the cosponsors dated the introduction day, with party (status file). |
`bills.tsv` gains reports_either, in_house_either, outside_either, first_filed_either, house_only_reports; `warren_zero_check.tsv` gains covers_from, covers_to. v1 kept in tables-v1/, tools-v1/, build-v1/, story-v1.tsv.

## v3 tables (2026-11-30)
| table | rows | what |
|---|---|---|
| `nrsc_direct.tsv` | 6 | Gifts straight to the NRSC (which Scott chairs) in its 2026 reports on disk (Jan. 1 to Oct. 14), by the nine (Ziegler, Lofgren x2, Markov x2; $118,600) and by AnthroPAC ($15,000): date used (AnthroPAC: its own sending date, R199; individuals: the NRSC's date), the NRSC's date, line, file, transaction id. Separate from the $75,000. |
| `nrsc_direct_agreement.tsv` | 6 | Each line against donor_other_federal.tsv (individuals) and network/anthropac_gifts.tsv (AnthroPAC), and the reverse search for rows of the nine at the NRSC missing from ours: all agree. |
Cards now carry a stable key (build/cards_text.tsv column `key`); the NRSC card is card 4, and cards 4–8 of v2 are 5–9. v2 kept in build-v2/, tools-v2/, tables-v2/, story-v2.tsv.

## v4 tables (2026-11-30)
- tables/nrsc_nine_via_other_jfc.tsv: the nine's gifts that reached the NRSC as memo lines (SA12/SA17, "JFC ATTRIB") under transfers from other joint committees, 2026 reports; name as filed, the one of the nine matched, date, usd, memo text, parent transaction and committee, NRSC file and transaction id. 17 rows, 5 people, $292,486.63; no parent from C00776526.
- tables/nrsc_direct.tsv gains how_filed (directly / through WinRed, from the earmark field).
- facts: nrsc_via_jfc_lines, nrsc_via_jfc_people, nrsc_via_jfc_usd, nrsc_via_jfc_names, nrsc_via_jfc_committees, nrsc_rest_lines.

## v6 tables (2026-11-30, audit r3 and the session's rulings)
| table | rows | what |
|---|---|---|
| `nvidia_reports_bills.tsv` | 7 | For each Banking bill on the cards: Anthropic's report count (companion rule) beside Nvidia's, from pages/lda-api-nvidia-2025/2026.json (copied from the huang-three-chairmen-ties repository's raw LDA files; whole lists), 2025 Q4 to 2026 Q3, one report per registrant and period (latest version); S. 5252 also searched by "BLADE" and "distillation" (0). Control: S. 1705 / H.R. 3447 seen in 8. |
| `nvidia_employer_gifts.tsv` | 13 | Lines whose employer or occupation field names Nvidia (whole word) in Scott's 22 reports (0), Warren's 22 ($54, 2 people, 9 gifts) and the NRSC's 2026 reports ($226.82, 1 person, 4 gifts); no address. Control: the same reading finds the nine's 9 lines in Scott's reports. |
| `nrsc_other_people_lines.tsv` | 14 | The other Anthropic-named NRSC lines (people not among the nine): 12 memo lines and 2 direct gifts (one through WinRed); name as filed, line, date, dollars; no address. |
| `anthropac_same_day.tsv` | 17 | AnthroPAC's own report (filing 2013792): every gift dated Aug. 6, 2026, the day it sent the NRSC's $15,000 (ruling 2); includes $15,000 to the DSCC. |
facts gain nv_* (Nvidia side), nrsc_rest_memo, nrsc_rest_direct, anthropac_sameday_n, anthropac_sameday_dscc_usd, fund_transfer_memo_cover. pages/SOURCES.tsv re-hashed by tools/refresh_sources.py (rankings.tsv, donor_other_federal.tsv) and gains the two Nvidia LDA pages (120 rows). v5 kept in build-v5/, tools-v5/, tables-v5/, story-v5.tsv.

## v8 tables (2026-11-30)
- tables/lobbyists_by_member.tsv: Scott's and Warren's rows of lobbyists-both-20261130/tables/by_member.tsv (both companies, named / other / firm PAC).
- tables/lobbyist_gifts.tsv: every lobbyist gift that measurement read for Scott and Warren, counted or not, with LD-203 and FEC pointers (no addresses).
- tables/lobbyist_lines_confirmed.tsv: each counted line with an e-filing pointer re-read on the committee's own report (9 confirmed, 1 bulk-file pointer: Savary Taylor 2023).
- tables/nvidia_reports_bills.tsv: now all Nvidia reports on file (2025 Q1-2026 Q3, 36); the v7 window kept in nvidia_reports_oct2025_sep2026.
- facts.tsv: nv_scott_* / nv_warren_* now the like-for-like figures (82.95, 709.50); the committees'-own-reports reading under nvown_*; lb_* lobbyist facts.
- pair_summary.tsv: adds nvidia_employer_* and lobbyists_{anthropic,nvidia}_firms_* columns and lobbyists_basis.

## v9 (2026-11-30): measurement v2, reader round 5
- tables/lobbyist_gifts.tsv, lobbyists_by_member.tsv: now from the corrected measurement (v2 schema: counted yes/no, item_class, gift_date by rule R199, on_lobbyist_report, from_2024).
- tables/lobbyist_coverage.tsv: Scott's and Warren's rows of lobbyists-both-20261130/tables/coverage.tsv (every report and 48-hour notice on file, per committee).
- tables/employer_source_pairs.tsv, employer_source_summary.tsv (tools/employer_sources.py, run before build_tables.py): every counted gift found in both a platform's (ActBlue, WinRed) and the committee's report, both employers; 8 Anthropic side, 14 Nvidia side, 0 differ. employer_source_lake_2020_2024.txt caches the lake's answer keyed by the query's sha256.
- facts.tsv: lb_*_from2024_usd, lb_*_from2024_ld203_usd, lb_*_cov_*, lb_scott_firmpac_date, fund_q3_*, tg_* (trade-group PACs), es_* (employer source).
- pair_summary.tsv: adds lobbyists_*_firms_from2024_usd, _from2024_ld203_usd, lobbyists_own_reports_only_note, lobbyists_coverage, trade_group_pacs_to_member, employer_source_pairs.

## v10 (2026-11-30): reader round 6, chip-export bills, Nvidia spelling and refunds
- tables/chip_bills_banking.tsv: Senate chip-export measures (special/chip-bills-gap-20261130 bills.tsv, class in) sent to Banking: report counts both companies, Warren's role, Senate passage date; drives card 6's "also sent to Banking" note.
- tables/nvidia_side_gifts.tsv gains Warren's two first-filed lines (note column: first-filed rule R11); tables/nvidia_side_2020_2024.tsv gains five misspelt 2020-21 lines and one refund row (negative amount, kind "counted (refund of the gift of ...)"). Source: nvidia-side-20261130/spelling-v2.
- facts: nv7_<who>_early_refund_usd/_n, nv7_<who>_firstfiled_n/_usd, lb_<who>_<side>_cmte_only_n/_lobbyist_usd/_lobbyist_n/_firmpac_usd, cb_*. nvown_* (latest versions, word NVIDIA only) is not the counted figure.
- pair_summary.tsv gains nvidia_employer_own_reports_usd, _conduit_only_usd, _2020_2024_usd, _2020_2024_refunds_netted_usd, _first_filed_lines, _basis, lobbyists_<side>_firms_cmte_only_lobbyist_usd / _cmte_only_firmpac_usd.

## v11 (2026-12-01): lobbyists v3, committees v3, the shared joint committee
- tables/shared_jfc_context.tsv: One Team Senate Majority (C00897918) lines naming Anthropic (26; from its own report 2024256): date, amount, name/employer/occupation as filed, earmark memo, whether among the nine (and their Victory Fund dates), share on Scott's reports (none through Sept. 30, 2026), counted (no, R38). No street addresses. Written by tools/shared_jfc.py.
- tables/shared_jfc_participants.tsv (64, from its Form 1A of Sept. 4, 2026), shared_jfc_transfers.tsv (every transfer out, 2025-26), shared_jfc_scott_shares.tsv (its transfers and share memos on Scott's reports).
- facts: nv11_* (Warren 2020-24 over every committee: $31,812 = $8,028 Senate + $23,784 Warren for President), lb3_in_doubt_*, sj_*. pair_summary gains nvidia_employer_2020_2024_all_committees_usd, _basis, shared_jfc_context.
