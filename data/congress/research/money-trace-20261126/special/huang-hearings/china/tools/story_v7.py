"""v7 (audit-r3 fix round, 2026-11-30): story.tsv first. Reorders the cards (givers card moves from 8 to 2; old 2-7 become 3-8), sets the
headlines the readers' findings and the session's rulings change, every count in them computed from tables/ (never typed), and rewrites
why_it_follows for the new order. Reads story-v6.tsv (the kept v6 copy), writes story.tsv with CRLF. Run: python3 -I tools/story_v7.py"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, io, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
T = HERE / 'tables'
W = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']


def rd(n):
    return list(csv.DictReader(open(T / n, newline='', encoding='utf-8'), delimiter='\t'))


BL = {b['code']: b for b in rd('bills.tsv')}
GV = rd('givers.tsv')
rel = [b for b in BL.values() if b['in_nov12_release'] == 'yes']
a = {b['code'] for b in rel if int(b['anthropic_reports_either']) > 0}
n = {b['code'] for b in rel if int(b['nvidia_reports_either']) > 0}
# card 8 -> 2: "one or both": the three largest givers each gave to at least one of the two, and not all to both
top = sorted(GV, key=lambda r: int(r['donor_rank_members_only']))[:3]
assert [int(r['donor_rank_members_only']) for r in top] == [1, 2, 3]
assert all(float(r['usd_pair']) > 0 for r in top) and not all(r['both'] == 'yes' for r in top)
# card 4 -> 5: the second bill is H.R. 9340 (its CRS summary: large loads, e.g. data centers); Nvidia's side by the same column
g, rp = BL['hr5885'], BL['hr9340']
assert int(g['anthropic_reports_either']) > 0 and int(rp['anthropic_reports_either']) > 0
nv5 = [x for x in (g, rp) if int(x['nvidia_reports_either']) > 0]
assert nv5 == [g], 'the Nvidia clause below assumes Nvidia names the GAIN AI Act only'
raw = (HERE / 'story-v6.tsv').read_bytes().decode('utf-8')
rows = list(csv.reader(io.StringIO(raw.replace('\r\n', '\n')), delimiter='\t'))
hdr, by = rows[0], {r[0]: r for r in rows[1:]}
ix = {h: i for i, h in enumerate(hdr)}
H = {
    '8': 'The three largest givers to Congress among people who list Anthropic as their employer all gave to one or both of these two',
    '3': (f'The chairmen’s Nov. 12 call for Huang named {W[len(rel)]} chip bills; Anthropic’s lobbying reports name {W[len(a)]} of them, '
          f'and Nvidia’s name {W[len(n)]}' + (f' (not the same {W[len(n)]})' if n != a else '')),
    '4': 'Anthropic’s lobbying reports also name the GAIN AI Act, a chip bill Moolenaar sponsors, and a data-center power bill he cosponsors; Nvidia’s name the GAIN AI Act too',
    '5': 'Before Huang, the committee heard from Anthropic: both leaders questioned its co-founder, Jack Clark, at a June 2025 AI hearing',
    '6': 'Khanna: Huang “has become a symbol of elite impunity”; Moolenaar: “We cannot allow the premier company at the forefront of this to, in some way, be irresponsible”',
    '7': 'Khanna has pressed Anthropic too, for its incident logs and for its testimony',
}
for c, h in H.items():
    by[c][ix['headline']] = h
WHY = {
    '1': by['1'][ix['why_it_follows']],
    '8': 'card 1 says how much; card 2 says who: the largest givers among people who list Anthropic as their employer gave to these two (v7: moved up from 8, story reader)',
    '2': 'card 2 says who gave; card 3 says when, on one axis with what each did and Anthropic’s reports (v7: no bill-action row in its list, rule 1)',
    '3': 'card 3 shows the bills on the axis; card 4 says what the chairmen asked for and whose reports name those bills, Anthropic’s and Nvidia’s',
    '4': 'card 4 is the four bills the chairmen named; card 5 is Moolenaar’s own bill and the other bills Anthropic’s reports name',
    '5': 'card 5 closes the bills; card 6 is the time the company itself sat before them',
    '6': 'card 6 is Anthropic before them; card 7 is what they say about the man coming next',
    '7': 'card 7 is what they say about Nvidia; card 8 is what the larger recipient has said to Anthropic',
    '9': 'closes the set',
}
order = ['1', '8', '2', '3', '4', '5', '6', '7', '9']
out_rows = [hdr]
for new, old in enumerate(order, 1):
    r = list(by[old])
    r[ix['card']] = str(new)
    r[ix['why_it_follows']] = WHY[old]
    out_rows.append(r)
out = io.StringIO()
csv.writer(out, delimiter='\t', lineterminator='\r\n').writerows(out_rows)
(HERE / 'story.tsv').write_bytes(out.getvalue().encode('utf-8'))
print('story.tsv written:', [r[ix['headline']][:50] for r in out_rows[1:]])
