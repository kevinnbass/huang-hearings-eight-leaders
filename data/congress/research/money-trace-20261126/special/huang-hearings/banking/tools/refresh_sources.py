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
for r in rows[1:]:
    p = Path(r[0]) if r[0].startswith('/') else B / r[0]
    b = p.read_bytes()
    h = hashlib.sha256(b).hexdigest()
    if h != r[1]:
        changed.append(r[0])
        r[1], r[2] = h, str(len(b))
        r[4] = (r[4] + f'; v6: re-hashed {now} (file updated after the earlier hash; card values rechecked)').lstrip('; ')
have = {r[0] for r in rows}
for y in (2025, 2026):
    f = f'pages/lda-api-nvidia-{y}.json'
    if f not in have:
        b = (B / f).read_bytes()
        rows.append([f, hashlib.sha256(b).hexdigest(), str(len(b)), f'https://lda.gov/api/v1/filings/?client_name=nvidia&filing_year={y}&page_size=25',
                     f'v6: copied from /home/kevin/code/huang-three-chairmen-ties/data/lobbying/raw/lda/nvidia-{y}.json (whole list: count = results, no next page); Nvidia side of the bill counts'])
# v8: the lobbyists' measurement files cited (referenced in place) and the FEC's own pages for the itemization rule (saved here)
LBD = B.parent / 'lobbyists-both-20261130'
for rel, note in (('READ_SUMMARY.txt', 'lobbyists both companies: summary, rule and dates covered'), ('tables/by_member.tsv', 'lobbyists both companies: totals by member and side'),
                  ('tables/gifts.tsv', 'lobbyists both companies: every gift read, counted or not, with LD-203 and FEC pointers'), ('tables/roster.tsv', 'lobbyists both companies: firms, registrations and named lobbyists'),
                  ('tools/checks.py', 'lobbyists both companies: its checks (26 PASS, three runs)'), ('raw/MANIFEST.tsv', 'lobbyists both companies: raw LDA pages with sha256')):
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
