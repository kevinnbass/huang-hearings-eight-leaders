"""v6 (ruling R200 round, 2026-11-30): rewrite the story rows whose numbers changed, from tables/ only (never typed). Keeps CRLF and every other field.
Cards 1 (headline, point), 2, 4, 8, 9 (point / rows). Run: python3 -I tools/story_v6.py (after build_tables.py; idempotent)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, io, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
T = HERE / 'tables'


def rd(n):
    return list(csv.DictReader(open(T / n, newline='', encoding='utf-8'), delimiter='\t'))


def usd(v):
    return f'${v:,.0f}'


S = {r['key']: r for r in rd('pair_summary.tsv')}
G = rd('gifts.tsv')
GV = rd('givers.tsv')
RA = [r for r in rd('reattributed.tsv') if r['member_key']]
GN = [r for r in rd('gain_no_number.tsv') if r['side'] == 'anthropic']
pair = sum(float(S[k]['counted_usd']) for k in ('moolenaar', 'khanna'))
raw = (HERE / 'story.tsv').read_bytes().decode('utf-8')
assert '\r\n' in raw
rows = list(csv.reader(io.StringIO(raw.replace('\r\n', '\n')), delimiter='\t'))
hdr = rows[0]
ix = {h: i for i, h in enumerate(hdr)}
by = {r[0]: r for r in rows[1:]}
by['1'][ix['headline']] = f'{usd(pair)} from people who list Anthropic as their employer to the two leaders of the committee Jensen Huang faces on Dec. 1'
by['1'][ix['the_one_point']] = (f'the chair took {usd(float(S["moolenaar"]["counted_usd"]))} and the ranking member {usd(float(S["khanna"]["counted_usd"]))} from people who list '
                                f'Anthropic as their employer (counted basis of rankings.tsv, rank_counted #{S["moolenaar"]["rank"]} and #{S["khanna"]["rank"]} of 433), all to their '
                                'campaign committees; Huang sits for a closed-door transcribed interview before their committee and two others on Dec. 1. v6 (R200): a '
                                f'reattribution counts for the person it names ({usd(sum(float(r["usd"]) for r in RA))} to Khanna, {len(RA)} lines)')
by['2'][ix['rows_that_prove_it']] = by['2'][ix['rows_that_prove_it']].replace('tables/not_counted.tsv', 'tables/reattributed.tsv')
if 'reattributed lines drawn' not in by['2'][ix['the_one_point']]:
    by['2'][ix['the_one_point']] += f' v6 (R200): the {len(RA)} reattributed lines drawn as their own marker, dated as the report dates them'
if 'without a number' not in by['4'][ix['the_one_point']]:
    by['4'][ix['the_one_point']] += (f'; v6: both columns on one basis (bill number or other-chamber version); the {len(GN)} Anthropic-side reports naming the GAIN AI Act '
                                     'without a number listed apart with the period each covers')
    by['4'][ix['rows_that_prove_it']] += '; tables/gain_no_number.tsv'
small = [r for r in GV if float(r['usd_pair']) < 300]
by['8'][ix['the_one_point']] = (f'{len(GV)} people gave; Lofgren (#1) and Ziegler (#3) gave to both, Bills (#2) to Khanna; {len(small)} givers under $300 folded into one row '
                                '(v2, CH-A1-61/62); Nvidia’s side, Khanna’s Nvidia lobbyists marked not searched; v6 (R200): the reattributed gift explained in a note, '
                                'the flagged Aug. 19, 2026 line noted')
if 'reattributed.tsv' not in by['8'][ix['rows_that_prove_it']]:
    by['8'][ix['rows_that_prove_it']] += '; tables/reattributed.tsv; tables/flagged.tsv'
if 'filings_coverage' not in by['9'][ix['rows_that_prove_it']]:
    by['9'][ix['rows_that_prove_it']] += '; tables/filings_coverage.tsv'
out = io.StringIO()
csv.writer(out, delimiter='\t', lineterminator='\r\n').writerows(rows)
(HERE / 'story.tsv').write_bytes(out.getvalue().encode('utf-8'))
print('story rows written')
