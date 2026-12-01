# lobbyists-both-20261130: rounds

## Round 1 (2026-11-30; congress session d18de85a subagent)
Set out: lobbyists' and lobbying firms' gifts to the eight Huang-hearing leaders, one rule for Anthropic's and Nvidia's firms
(the china set searched Nvidia's lobbyists for Moolenaar only; banking for neither).
Changed (all new, this folder only): tools/fetch.py (lda.gov API, >=2.1 s apart, sha256 in raw/MANIFEST.tsv, 197 responses),
tools/roster.py, tools/gifts.py (LD-203 basis; --plant control), tools/fec_lines.py (22 committees: project e-filings via
fec_dossier.load_committee, read-only; lake bulk 2023-24), tools/recipient.py (committee-side, R14), tools/combine.py, tools/checks.py;
lake/ld203_lake.tsv (lake.lda_contributions 2023-25, 1,828 reports); tables/ roster, gifts, gifts_ld203, by_member, by_member_ld203,
recipient_side, not_found; READ_SUMMARY.txt; work/SHA256SUMS.txt.
Result: Nvidia's firms $39,123.31 by LD-203 to June 2026, $64,123.31 with committee lines to Oct. 14 (Scott $28,000, Mast $15,125,
Meeks $14,623.31); Anthropic's $7,000 / $10,000; Khanna and Warren $0 both. Repository controls exact item by item.
Failed on the way (cause class: defect, fixed): first-name match MATT/MATTHEW, ANDY/ANDREW (initials now); a $2,500 gift booked as
$2,000+$500; LLC contributions attributed to members (BGR, memo lines) counted once; nickname in the middle-name field ("RANDI");
Khanna bound to "Lisa Vedernikova Khanna"; the second reading's substring match (PEGUERO FOR CONGRESS ~ RO FOR CONGRESS) -
caught by checks.py, which is the control that the re-derivation can fail.
Not tried: 48-hour notices; LD-203 by lobbyist id across other registrants (lake shows none of the 92 filed elsewhere 2023-25).
Next round must check first: LD-203 year-end 2026 (due Jan. 30, 2027) and Q4 2026 LD-2s (Jan. 20, 2027): rerun
`python3 -I tools/fetch.py` for reg*-2026 (move old pages aside first; fetch skips saved pages), then roster, gifts, fec_lines (after the
post-general reports, due Dec. 3), recipient, combine, checks. Keelen's $1,000 (doubt) needs his amended LD-203 or the committee's.
The data register (/home/kevin/nvidia/research/REGISTER) has no line for this folder: the brief kept writes to this folder.

## Round 2 (2026-11-30; congress session d18de85a subagent): correction after the card-set readers
Set out: six faults traced to round 1 (BGR $973.31 to Meeks; Keelen to Mast; uneven committee coverage, no 48-hour notices; typed
summary total; 2023 vs 2024 start; PAC dates by ruling R199), each fixed and checked for being general.
Changed (all in this folder): tables-v1/ (round-1 tables and READ_SUMMARY_v1.txt, kept); new tools beside the old: fec_fetch2.py
(FEC /filings/ listing for the 22 committees, 2023 on; 207 Form 6 notices fetched from docquery), fec_schedb2.py, fec_pacfiles2.py
(BGR PAC, BHFS-E PC PAC, AnthroPAC own reports), fec_lines2.py (reads every current report and notice from the .fec file itself;
coverage.tsv), gifts2.py and recipient2.py (v1 logic on the v2 lines), combine2.py (classes, R199 dates, paid-back search,
other-name lines, non-FECA items; --plant), changes2.py, summary2.py (READ_SUMMARY.txt by script, figures recorded in
work/summary_numbers.tsv), checks2.py (44 PASS x3: work/checks2_run{1,2,3}.out). fec/ holds FEC pages and files with sha256 (fec/MANIFEST.tsv).
Result: Anthropic's firms $9,500 (LD-203 basis $7,000), unchanged; Nvidia's $63,150 (LD-203 basis $37,150), was $64,123.31/$39,123.31:
- BGR $973.31 out (BGR PAC in-kind event costs of Apr. 17, 2026, reimbursed: Meeks paid BGR PAC $973 on June 30, 2026);
- Keelen $1,000 out (committee dates it Aug. 4, 2025, a day before Vogel's Nvidia registration);
- BHFS-E PC PAC $1,000 to Meeks in (PAC report Sept. 24, 2026; committee's 48-hour notice Oct. 26);
- 10 PAC rows re-dated by the PAC's own report; none crosses a registration date or the window.
Failed on the way (cause class: defect, fixed): str.splitlines() splits .fec lines on \x1c (fixed: split on \n only); street index 10 vs 12;
lake bulk lines share an image number (pick by name, amount, date); v1's token match tied a Brownstein LD-203 item to a PNC PAC line
(org items now matched by the giver's name; out of window either way); an uncashed-void line attached to the wrong PAC gift (now by the date
it names); a planted refund netted two gifts (now only the latest prior gift); summary check scanned figures from quoted filing text.
Tried and stopped: an unnarrowed Schedule B pull by recipient (all givers, conduit memos) - too large; its 19+ saved pages stay listed in fec/MANIFEST.tsv, unused.
Cause found for v1's Fight and Win gap: fec_dossier.load_committee reads SA lines only from files in the project's saved report list (stale
for C00916700), and the project's notice list omits Form 6; v2 reads the FEC listing fresh.
Old tools/checks.py and combine.py are round-1 only (they read v1 columns); use checks2.py.
Next round must check first: Dec. 3, 2026 post-general reports (House committees and BHFS-E PC PAC: does it show a second $1,000 to Meeks
in Oct. 15-Nov. 23, or only the Sept. 24 check?); Jan. 20/30, 2027 LD-2s and LD-203s; Senators' year-end reports Jan. 31, 2027. Rerun:
fec_fetch2.py files (move fec/api/*-filings-* aside first to refresh), fec_pacfiles2.py (likewise), fec_lines2.py, gifts2, recipient2,
combine2, changes2, summary2, checks2 x3.
