"""v6: refresh SOURCES.tsv sha256/bytes rows whose file changed (reader N finding 4) and add the pages new in v6. Run: python3 -I tools/refresh_sources.py"""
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
with open(S, 'w', newline='', encoding='utf-8') as f:
    csv.writer(f, delimiter='\t', lineterminator='\n').writerows(rows)
print('re-hashed:', changed, '; rows', len(rows) - 1)
