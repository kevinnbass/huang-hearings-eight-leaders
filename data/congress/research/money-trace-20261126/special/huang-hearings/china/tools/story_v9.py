"""v9: story.tsv rows 1-4, 6, 10 note the round's changes (headlines unchanged); CRLF kept. Run: python3 -I tools/story_v9.py (idempotent)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, io, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
raw = (HERE / 'story.tsv').read_bytes().decode('utf-8')
nl = '\r\n' if '\r\n' in raw else '\n'
rows = list(csv.DictReader(io.StringIO(raw), delimiter='\t'))
cols = list(rows[0])
lb = {r['member_key']: r for r in csv.DictReader(open(HERE / 'tables/lobbyists_both.tsv', encoding='utf-8'), delimiter='\t')}
NOTE = {
    '1': f' v9 (reader S2, S4): under each leader, lobbyists at either company’s firms counted apart (Moolenaar: Nvidia’s ${float(lb["moolenaar"]["nvidia_total_usd"]):,.0f}, Anthropic’s $0; Khanna $0 both); the Oct. 19 date marked as a 48-hour notice; one small-gift sentence',
    '2': ' v9: “Khanna’s Nvidia lobbyists not searched” answered (searched: $0 from either company’s firms); the Nvidia box points to card 3 for lobbyists',
    '3': ' v9 (reader S2, N3): both companies’ lobbyists by one rule (Moolenaar $2,875 at Nvidia’s firms, $2,625 named; Khanna $0; Anthropic’s firms $0 to either), with the limits; earlier years 7 people (one giver under four forms of his name); givers of $5,000 or more by name',
    '4': ' v9 (reader S3): Public First Action note quotes Anthropic’s words and the ad’s on-screen words, gives Google’s ad page days (first shown Aug. 5, last shown Aug. 24, 2026) and says the record does not show which funds paid',
    '6': ' v9 (reader N4): Anthropic’s two no-number reports name the GAIN AI Act; Nvidia’s two cite it only as Senate amendment 3505 in a defense-bill line',
    '10': ' v9: lobbyists of both companies by one rule, “not searched” gone; limits',
}
SRC = {'1': '; tables/lobbyists_both.tsv', '2': '; tables/lobbyists_both.tsv', '3': '; tables/lobbyists_both.tsv; tables/lobbyists_both_gifts.tsv; tables/nvside_2020_2024_people.tsv',
       '4': '; pages/repo-ad-moolenaar-mi2.txt', '6': '; pages/xc9-repo-lda-nvidia-2025.json', '10': '; tables/lobbyists_both.tsv; pages/lob-*; pages/fec-*'}
for r in rows:
    c = r['card']
    if c in NOTE and NOTE[c].strip() not in r['the_one_point']:
        r['the_one_point'] += NOTE[c]
        r['rows_that_prove_it'] += SRC[c]
r2 = next(r for r in rows if r['card'] == '2')
r2['the_one_point'] = r2['the_one_point'].replace('Nvidia’s side, Khanna’s Nvidia lobbyists marked not searched', 'Nvidia’s side')
out = io.StringIO()
w = csv.DictWriter(out, cols, delimiter='\t', lineterminator=nl); w.writeheader(); w.writerows(rows)
(HERE / 'story.tsv').write_bytes(out.getvalue().encode('utf-8'))
print('story.tsv rows noted:', sorted(NOTE))
