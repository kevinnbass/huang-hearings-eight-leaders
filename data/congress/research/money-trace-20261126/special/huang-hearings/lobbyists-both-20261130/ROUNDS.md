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
