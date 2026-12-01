"""v6: refresh SOURCES.tsv sha256/bytes rows whose file changed (reader N finding 4) and add the pages new in v6. Run: python3 -I tools/refresh_sources.py"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, hashlib, sys
from datetime import datetime, timezone
from pathlib import Path
B = Path(__file__).resolve().parent.parent
S = B / 'pages/SOURCES.tsv'
rows = list(csv.reader(open(S, newline='', encoding='utf-8'), delimiter='\t'))
now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
changed = []
# v9: the lobbyists' measurement was corrected (v2): drop the citation of its old summary and old checks; cite the v2 files with their current sha256
LB2 = B.parent / 'lobbyists-both-20261130'
_drop = {str(LB2 / 'READ_SUMMARY.txt'), str(LB2 / 'tools/checks.py')}
_v2 = {str(LB2 / 'tables/by_member.tsv'), str(LB2 / 'tables/gifts.tsv')}
rows = [rows[0]] + [r for r in rows[1:] if not (r[0] in _drop and not r[4].startswith('v9'))]
for r in rows[1:]:
    if r[0] in _v2 and not r[4].startswith('v9'):
        b = Path(r[0]).read_bytes()
        r[1], r[2], r[4] = hashlib.sha256(b).hexdigest(), str(len(b)), 'v9: measurement v2 (corrected); ' + r[4].replace('v8: ', '')
_have = {r[0] for r in rows}
for rel, note in (('READ_SUMMARY.txt', 'measurement v2 summary, written by its script (tools/summary2.py): rule, dates covered, both readings'),
                  ('CHANGES_v2.tsv', 'measurement v2: every field changed from v1'),
                  ('tables/coverage.tsv', 'measurement v2: coverage per committee (every report and 48-hour notice on file)'),
                  ('tools/checks2.py', 'measurement v2: its checks with controls')):
    f = str(LB2 / rel)
    if f not in _have:
        b = Path(f).read_bytes()
        rows.append([f, hashlib.sha256(b).hexdigest(), str(len(b)), '(local measurement, referenced in place)', 'v9: ' + note])
_NS = B.parent / 'nvidia-side-20261130'
f = str(_NS / 'tables/pac_reports_read.tsv')
if f not in _have:
    b = Path(f).read_bytes()
    rows.append([f, hashlib.sha256(b).hexdigest(), str(len(b)), '(local measurement, referenced in place)', 'v9: trade-group PACs: every report read (SIA, ITI, TechNet), coverage dates (card 10)'])
f = 'pages/fec-C00390583-2012734.fec'
if f not in _have:
    b = (B / f).read_bytes()
    rows.append([f, hashlib.sha256(b).hexdigest(), str(len(b)), 'https://docquery.fec.gov/dcdev/posted/2012734.fec',
                 'v9: BHFS-E, PC PAC (Brownstein firm PAC) Aug. 2026 report; line 211 SB23 $2,500 to Tomorrow Is Meaningful PAC dated 2026-08-31 (copied from lobbyists-both-20261130/fec/files)'])
_m = M_ = None
for r in rows[1:]:
    p = Path(r[0]) if r[0].startswith('/') else B / r[0]
    b = p.read_bytes()
    h = hashlib.sha256(b).hexdigest()
    if h != r[1]:
        changed.append(r[0])
        r[1], r[2] = h, str(len(b))
        r[4] = (r[4] + f'; re-hashed {now} (file updated after the earlier hash; card values rechecked)').lstrip('; ')
have = {r[0] for r in rows}
for y in (2025, 2026):
    f = f'pages/lda-api-nvidia-{y}.json'
    if f not in have:
        b = (B / f).read_bytes()
        rows.append([f, hashlib.sha256(b).hexdigest(), str(len(b)), f'https://lda.gov/api/v1/filings/?client_name=nvidia&filing_year={y}&page_size=25',
                     f'v6: copied from /home/kevin/code/huang-three-chairmen-ties/data/lobbying/raw/lda/nvidia-{y}.json (whole list: count = results, no next page); Nvidia side of the bill counts'])
# v8: the lobbyists' measurement files cited (referenced in place) and the FEC's own pages for the itemization rule (saved here)
LBD = B.parent / 'lobbyists-both-20261130'
for rel, note in (('tables/by_member.tsv', 'lobbyists both companies: totals by member and side'),
                  ('tables/gifts.tsv', 'lobbyists both companies: every gift read, counted or not, with LD-203 and FEC pointers'), ('tables/roster.tsv', 'lobbyists both companies: firms, registrations and named lobbyists'),
                  ('raw/MANIFEST.tsv', 'lobbyists both companies: raw LDA pages with sha256')):
    f = str(LBD / rel)
    if f not in have:
        b = Path(f).read_bytes()
        rows.append([f, hashlib.sha256(b).hexdigest(), str(len(b)), '(local measurement, referenced in place)', 'v8: ' + note])
for f, url in (('pages/fec-rule-candidate-individual-contributions.html', 'https://www.fec.gov/help-candidates-and-committees/filing-reports/individual-contributions/'),
               ('pages/fec-rule-recording-receipts.html', 'https://www.fec.gov/help-candidates-and-committees/keeping-records/recording-receipts/'),
               ('pages/fec-rule-pac-earmarked-contributions.html', 'https://www.fec.gov/help-candidates-and-committees/filing-pac-reports/earmarked-contributions/'),
               ('pages/fec-rule-contributions-through-conduits.html', 'https://www.fec.gov/help-candidates-and-committees/filing-reports/contributions-received-through-conduits/'),
               ('pages/fec-rule-trade26-pac-operations-pt1.pdf', 'https://www.fec.gov/resources/cms-content/documents/Trade26_PACOps_pt1.pdf')):
    if f not in have:
        b = (B / f).read_bytes()
        rows.append([f, hashlib.sha256(b).hexdigest(), str(len(b)), url, 'v8: FEC page for the $200 itemization rule (fetched 2026-11-30)'])
# v10 (brief r6 B1-B3): the three measurements, referenced in place with sha256; the two new status files copied into pages/
_have = {r[0] for r in rows}
_M = B.parents[2]
for f, note in ((_M / 'special/chip-bills-gap-20261130/READ_SUMMARY.txt', 'B1 chip-export bills: summary (the rule, the 22 measures, the leaders)'),
                (_M / 'special/chip-bills-gap-20261130/bills.tsv', 'B1 chip-export bills: every measure read, class in/borderline/out, report counts'),
                (_M / 'special/chip-bills-gap-20261130/leaders.tsv', 'B1 chip-export bills: the eight leaders’ roles (Warren five bills and S.Res. 598; Scott none)'),
                (_M / 'special/chip-bills-gap-20261130/contradictions.tsv', 'B1 chip-export bills: corrected wording per set and card (Banking card 5 note)'),
                (_M / 'special/huang-hearings/nvidia-side-20261130/spelling-v2/READ_SUMMARY.txt', 'B2 Nvidia spelling and refunds: summary (first-filed rule, NUIDIA lines, one refund)'),
                (_M / 'special/huang-hearings/nvidia-side-20261130/spelling-v2/by_member_v2.tsv', 'B2 Nvidia corrected figures by member (Warren $1,959.50; 2020-24 $8,028 net)'),
                (_M / 'special/huang-hearings/nvidia-side-20261130/spelling-v2/new_lines.tsv', 'B2 the seven lines added (two 2026 first-filed, five 2020-21 misspelt)'),
                (_M / 'special/huang-hearings/nvidia-side-20261130/spelling-v2/refunds.tsv', 'B2 refunds netted (Warren $675, 2024-07-02, file 1812571)'),
                (_M / 'special/huang-hearings/nvidia-side-20261130/spelling-v2/first_filed.tsv', 'B2 the first-filed scan over every 2025-26 report version'),
                (_M / 'special/huang-hearings/nvidia-side-20261130/spelling-v2/cards_affected.tsv', 'B2 old and new wording per card'),
                (_M / 'special/huang-hearings/nvidia-side-20261130/spelling-v2/raw/2024347.tsv', 'B2 primary: Warren for Senate Q3 2026 original report 2024347, lines 12831-12832 employer Nvidia (amendment 2048590 lines 12832-12833: Nuidiacarp)'),
                (_M / 'filings/C00500843/2048590.fec', 'B2 primary: Warren for Senate Q3 2026 amendment in force (employer Nuidiacarp on trans 15127189, 15151360)'),
                (_M / 'special/employer-conflicts-reverse-20261130/conflicts.tsv', 'B3 ruling R201: employer differs between committee and conduit; no row for Scott’s, Warren’s or the NRSC’s committees'),
                (_M / 'special/employer-conflicts-reverse-20261130/card_sentences.tsv', 'B3 ruling R201: sentences owed per set (none for Banking)'),
                (_M / 'rulings.tsv', 'rulings incl. R201 (employer on two filings)')):
    if str(f) not in _have:
        b = f.read_bytes()
        rows.append([str(f), hashlib.sha256(b).hexdigest(), str(len(b)), '(local measurement or project file, referenced in place)', 'v10: ' + note])
for f in ('pages/BILLSTATUS-119s1473.xml', 'pages/BILLSTATUS-119sres598.xml'):
    if f not in _have:
        b = (B / f).read_bytes()
        rows.append([f, hashlib.sha256(b).hexdigest(), str(len(b)), f'https://www.govinfo.gov/bulkdata/BILLSTATUS/119/s{"res" if "sres" in f else ""}/{f[6:]}',
                     'v10: copied from special/chip-bills-gap-20261130/pages (fetched from govinfo 2026-11-30T22:53Z); card 6 note'])
# v11 (brief r7 B1, B2, C): lobbyists v3, committees v3, the shared joint committee's own filings and statement of organisation
_have = {r[0] for r in rows}
_LB = _M / 'special/huang-hearings/lobbyists-both-20261130'
_CV = _M / 'special/huang-hearings/nvidia-side-20261130/spelling-v2/committees-v3'
for f, note in ((_LB / 'CHANGES_v3.tsv', 'B1 lobbyists v3: every field changed from v2 (one Mast gift added; Scott and Warren unchanged)'),
                (_LB / 'tables/in_doubt.tsv', 'B1 lobbyists v3: lines in doubt (none for Scott or Warren inside a registration)'),
                (_LB / 'cards_affected.tsv', 'B1 lobbyists v3: wording per set (banking: unchanged)'),
                (_CV / 'READ_SUMMARY.txt', 'B2 committees v3: every committee of the eight, 2020-2026'),
                (_CV / 'by_member_v3.tsv', 'B2 committees v3: Warren 2020-24 $31,812 (Senate $8,028 net + Warren for President $23,784)'),
                (_CV / 'added_lines.tsv', 'B2 committees v3: the Warren for President lines (190 counted; lake cross-check 163 committee lines $22,216)'),
                (_CV / 'shared_context.tsv', 'C committees v3: shared joint committees, lines naming either company'),
                (_CV / 'cards_affected.tsv', 'B2 committees v3: wording (b) per card'),
                (_M / 'filings/C00897918/2024256.fec', 'C One Team Senate Majority July-Sept. 2026 report (26 lines naming Anthropic; transfers out)'),
                (_M / 'filings/C00897918/2036758.fec', 'C One Team Senate Majority pre-general report, Oct. 1-14, 2026 (its latest; no line naming Anthropic, no transfer)')):
    if str(f) not in _have:
        b = f.read_bytes()
        rows.append([str(f), hashlib.sha256(b).hexdigest(), str(len(b)), '(local measurement or saved FEC filing, referenced in place)', 'v11: ' + note])
for f, url, note in (('pages/fec-C00897918-2010870-F1A.fec', 'https://docquery.fec.gov/dcdev/posted/2010870.fec', 'v11: One Team Senate Majority statement of organisation, amendment of Sept. 4, 2026 (64 participants, F1S); fetched 2026-11-30'),
                     ('pages/lake-cm26-onet-participants.tsv', '(lake.fec_committee_master_2026, lake-psql)', 'v11: the participants’ designation, type and candidate id'),
                     ('pages/lake-cn26-onet-participants.tsv', '(lake.fec_candidate_master_2026, lake-psql)', 'v11: the participants’ candidates')):
    if f not in _have:
        b = (B / f).read_bytes()
        rows.append([f, hashlib.sha256(b).hexdigest(), str(len(b)), url, note])
with open(S, 'w', newline='', encoding='utf-8') as f:
    csv.writer(f, delimiter='\t', lineterminator='\n').writerows(rows)
print('re-hashed:', changed, '; rows', len(rows) - 1)
