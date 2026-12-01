"""v8 (Nvidia's side round, 2026-11-30): copy, by script, the rows of the Nvidia-side measurement (saved whole in pages/nvside-*, sha256 in
pages/SOURCES.tsv) that this set prints, and compute the comparison figures from them. Writes:
  tables/nvside_gifts.tsv    every line the measurement read for Moolenaar and Khanna, 2025 on (counted and not), with filing pointers;
                             the three largest counted Nvidia lines are re-read here on the filings themselves (confirmed_on_filing)
  tables/nvside_givers.tsv   Khanna's 22 Nvidia givers (person key, as filed, gifts, dollars, states)
  tables/nvside_summary.tsv  per member: Nvidia-side figures (total, people, gifts, split by where each line is on file, median and largest gift,
                             largest 7-day sum, givers by state, 2020-2024 apart), the Anthropic side on the same basis (this set's tables/gifts.tsv and
                             M/donor_gifts.tsv), Nvidia's PAC (from its own filings) and trade-group PAC gifts
Every total is asserted equal to the measurement's by_member.tsv. Run: python3 -I tools/nvside_tables.py"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, collections, datetime as dt, re, statistics as st, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
M = HERE.parents[2]
P, T = HERE / 'pages', HERE / 'tables'
KEYS = ['moolenaar', 'khanna']


def rd(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def wr(p, rows, cols):
    with open(p, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, delimiter='\t', extrasaction='raise'); w.writeheader(); w.writerows(rows)


def fec_lines(path):
    return [ln.split('\x1c') for ln in Path(path).read_text(errors='replace').split('\n')]


GN = rd(P / 'nvside-tables-gifts_nvidia.tsv')
BM = {r['member']: r for r in rd(P / 'nvside-tables-by_member.tsv')}
BG = rd(P / 'nvside-tables-by_giver.tsv')
E24 = rd(P / 'nvside-tables-gifts_nvidia_2020_2024.tsv')
PAC = rd(P / 'nvside-tables-pac_gifts.tsv')
# v9 (reader N3): the 2020-24 givers to Khanna counted by person; one giver filed under four forms of his name (tools/v9_pages.py writes the table)
E24P = len({r['person_key'] for r in rd(T / 'nvside_2020_2024_people.tsv')})
assert E24P == 7
# v12 (committees-v3 note): the measurement counts 8 by name key (surname + first given name as filed); the set counts 7 by person (one giver's four
# name forms merged on surname, city, state, occupation and a shared first-name prefix: tables/nvside_2020_2024_people.tsv merge_basis)
_nk = lambda n: (n.split(',')[0].strip().upper(), n.split(',')[1].split()[0].upper() if ',' in n and n.split(',')[1].split() else '')
E24N = len({_nk(r['giver_as_filed']) for r in rd(T / 'nvside_2020_2024_people.tsv')})
E24F = max(len([r for r in rd(T / 'nvside_2020_2024_people.tsv') if r['person_key'] == pk]) for pk in {r['person_key'] for r in rd(T / 'nvside_2020_2024_people.tsv')})
_v3 = {r['member']: r for r in rd(HERE.parent / 'nvidia-side-20261130/spelling-v2/committees-v3/by_member_v3.tsv') if r['company'] == 'nvidia'}
assert E24N == int(_v3['khanna']['p2020_24_people_with_added']) == 8 and E24F == 4, (E24N, E24F)
DG = [r for r in rd(M / 'donor_gifts.tsv') if r['member_key'] in KEYS]
AG = rd(T / 'gifts.tsv')

# ---- nvside_gifts.tsv: the measurement's lines for the pair, as they stand, plus the filing re-read of the three largest counted lines
rows = [dict(r) for r in GN if r['member'] in KEYS]
cnt = [r for r in rows if r['kind'].startswith('counted')]
top3 = sorted(cnt, key=lambda r: -float(r['amount']))[:3]


def on_filing(r):
    """Re-read one counted line on the filing it points to: the committee's report (M/filings/<committee>/<file>.fec) or the 48-hour notice
    (pages/xc8-khanna-48h-2034953.fec). Returns the matched line's (name, employer, date, amount) or ''."""
    if r['kind'] == 'counted (notice)':
        path = P / f'xc8-khanna-48h-{r["filing"]}.fec'
        tran_i, last_i, first_i, emp_i, date_i, amt_i = 2, 5, 6, 18, 16, 17
    else:
        path = M / 'filings' / r['committee_id'] / f'{r["filing"]}.fec'
        tran_i, last_i, first_i, emp_i, date_i, amt_i = 2, 7, 8, 23, 19, 20
    for x in fec_lines(path):
        if len(x) > amt_i and x[tran_i] == r['tran']:
            ok = (x[last_i].upper() == r['giver'].split(',')[0].strip().upper() and re.search(r'\bNVIDIA\b', x[emp_i], re.I)
                  and x[date_i] == r['date'].replace('-', '') and abs(float(x[amt_i]) - float(r['amount'])) < 0.005)
            return f'{x[first_i]} {x[last_i]} | {x[emp_i]} | {x[date_i]} | {x[amt_i]} | {path.name}' if ok else ''
    return ''


for r in rows:
    r['confirmed_on_filing'] = on_filing(r) if r in top3 else ''
assert all(r['confirmed_on_filing'] for r in top3), [r['giver'] for r in top3 if not r['confirmed_on_filing']]
wr(T / 'nvside_gifts.tsv', rows, list(GN[0]) + ['confirmed_on_filing'])

# ---- nvside_givers.tsv
kg = [r for r in BG if r['members'] == 'khanna']
st_by = collections.defaultdict(set)
for r in cnt:
    st_by[r['giver'].upper().replace(' ', '')].add(r['state'])
wr(T / 'nvside_givers.tsv', kg, list(BG[0]))

# ---- nvside_summary.tsv
out = []
for k in KEYS:
    b = BM[k]
    c = [r for r in cnt if r['member'] == k]
    amt = [float(r['amount']) for r in c]
    usd = round(sum(amt), 2)
    assert abs(usd - float(b['nvidia_counted_usd'])) < 0.005 and len(c) == int(b['nvidia_gifts']), (k, usd, b['nvidia_counted_usd'])
    givers = [r for r in BG if r['members'] == k]
    assert len(givers) == int(b['nvidia_people']) and abs(sum(float(r['usd']) for r in givers) - usd) < 0.005
    states = collections.Counter(r['state'] for r in c)
    ca_people = sum(1 for g in givers if g['city_state_as_filed'] and all(x.strip().endswith(', CA') for x in g['city_state_as_filed'].split(';')))
    med = st.median(amt) if amt else 0.0
    best7 = 0.0
    for r in c:
        d0 = dt.date.fromisoformat(r['date'])
        best7 = max(best7, sum(float(x['amount']) for x in c if 0 <= (dt.date.fromisoformat(x['date']) - d0).days <= 6))
    by_kind = {kd: [r for r in c if r['kind'] == kd] for kd in ('counted', 'counted (conduit)', 'counted (notice)')}
    for kd, col in (('counted', 'nvidia_from_committee_reports_usd'), ('counted (conduit)', 'nvidia_conduit_only_usd'), ('counted (notice)', 'nvidia_notice_only_usd')):
        assert abs(sum(float(r['amount']) for r in by_kind[kd]) - float(b[col])) < 0.005, (k, kd)
    a = [g for g in AG if g['member_key'] == k]
    aamt = [float(g['usd']) for g in a]
    assert abs(sum(aamt) - float(b['anthropic_counted_usd'])) < 0.005 and len(a) == int(b['anthropic_gifts'])
    a_people = {g['person_key'] for g in a}
    a_ca = len({g['person_key'] for g in DG if g['member_key'] == k and g['state_as_filed'] == 'CA'})
    e = [r for r in E24 if r['member'] == k and r['kind'].startswith('counted')]
    e_usd = round(sum(float(r['amount']) for r in e), 2)
    assert abs(e_usd - float(b['nvidia_2020_2024_usd'])) < 0.005
    tp = [r for r in PAC if r['member'] == k]
    # v11 (reader r6 N4): which conduit-only gifts come from people the committee's own reports also name, and which from new people
    pk = lambda n: re.sub(r'[^A-Z]', '', n.upper())
    on_rep = {pk(r['giver']) for r in by_kind['counted']}
    cnew = [r for r in by_kind['counted (conduit)'] if pk(r['giver']) not in on_rep]
    cold = [r for r in by_kind['counted (conduit)'] if pk(r['giver']) in on_rep]
    assert len({pk(r['giver']) for r in cnew}) == int(b['nvidia_conduit_only_new_people'] or 0), (k, len({pk(r['giver']) for r in cnew}))
    out.append({
        'member_key': k, 'nv_usd': f'{usd:.2f}', 'nv_people': b['nvidia_people'], 'nv_gifts': len(c),
        'nv_first': min((r['date'] for r in c), default=''), 'nv_last': max((r['date'] for r in c), default=''),
        'nv_median_gift': f'{med:.2f}', 'nv_gifts_at_or_below_median': sum(1 for x in amt if x <= med), 'nv_gifts_100_or_less': sum(1 for x in amt if x <= 100),
        'nv_largest_gift': f'{max(amt, default=0):.2f}', 'nv_largest_giver_usd': f'{max((float(g["usd"]) for g in givers), default=0):.2f}',
        'nv_best_7day_usd': f'{best7:.2f}',
        'nv_reports_usd': f'{float(b["nvidia_from_committee_reports_usd"]):.2f}', 'nv_reports_people': b['nvidia_from_committee_reports_people'],
        'nv_reports_gifts': b['nvidia_from_committee_reports_gifts'],
        'nv_conduit_usd': f'{float(b["nvidia_conduit_only_usd"]):.2f}', 'nv_conduit_gifts': b['nvidia_conduit_only_gifts'], 'nv_conduit_new_people': b['nvidia_conduit_only_new_people'],
        'nv_conduit_new_people_gifts': len(cnew), 'nv_conduit_new_people_usd': f'{sum(float(r["amount"]) for r in cnew):.2f}',
        'nv_conduit_reported_people': len({pk(r['giver']) for r in cold}), 'nv_conduit_reported_people_gifts': len(cold),
        'nv_conduit_reported_people_usd': f'{sum(float(r["amount"]) for r in cold):.2f}',
        'nv_notice_usd': f'{float(b["nvidia_notice_only_usd"]):.2f}', 'nv_notice_gifts': b['nvidia_notice_only_gifts'],
        'nv_notice_date': (by_kind['counted (notice)'][0]['date'] if by_kind['counted (notice)'] else ''),
        'nv_notice_filing': (by_kind['counted (notice)'][0]['filing'] if by_kind['counted (notice)'] else ''),
        'nv_line_states': ';'.join(f'{s_}:{n_}' for s_, n_ in sorted(states.items())), 'nv_givers_ca': ca_people,
        'an_usd': f'{sum(aamt):.2f}', 'an_people': len(a_people), 'an_gifts': len(a), 'an_median_gift': f'{(st.median(aamt) if aamt else 0):.2f}',
        'an_largest_gift': f'{max(aamt, default=0):.2f}', 'an_givers_ca': a_ca,
        'nv_2020_2024_usd': f'{e_usd:.2f}', 'nv_2020_2024_people': (E24P if k == 'khanna' else b['nvidia_2020_2024_people']),
        'nv_2020_2024_name_keys': (E24N if k == 'khanna' else 0), 'nv_2020_2024_most_name_forms': (E24F if k == 'khanna' else 0),   # v9 (reader N3): by person (tables/nvside_2020_2024_people.tsv), not by name as filed
        'nv_2020_2024_first': min((r['date'] for r in e), default=''), 'nv_2020_2024_last': max((r['date'] for r in e), default=''),
        'trade_pac_usd': f'{sum(float(r["usd"]) for r in tp):.2f}', 'nvpac_usd': b['nvpac_usd'],
    })
    assert ca_people == (int(b['givers_in_member_state'].split(' of ')[0]) if k == 'khanna' else ca_people)

# Nvidia's PAC, from its own filings (Form 1 date; the Q3 report's coverage and lines): no Schedule B line 23/24 (gift to a candidate or committee)
f1 = next(x for x in fec_lines(P / 'nvside-nvpac-2009877.fec') if x[0].startswith('F1'))
f3 = next(x for x in fec_lines(P / 'nvside-nvpac-2022059.fec') if x[0].startswith('F3X'))
forms = collections.Counter(x[0] for x in fec_lines(P / 'nvside-nvpac-2022059.fec') if x[0][:2] in ('SA', 'SB', 'SC', 'SD', 'SE'))
gifts_out = sum(n for f, n in forms.items() if f.upper().startswith(('SB23', 'SB24', 'SE', 'SB22')))
assert f1[1] == 'C00960070' and 'NVIDIA' in f1[3] and gifts_out == 0 and forms and re.fullmatch(r'\d{8}', f1[14]) and re.fullmatch(r'\d{8}', f3[13]) and re.fullmatch(r'\d{8}', f3[14]) and f3[9] == 'Q3'
for r in out:
    r['nvpac_name'] = f1[3]; r['nvpac_form1_date'] = f'{f1[14][:4]}-{f1[14][4:6]}-{f1[14][6:]}'
    r['nvpac_report_from'] = f'{f3[13][:4]}-{f3[13][4:6]}-{f3[13][6:]}'; r['nvpac_report_through'] = f'{f3[14][:4]}-{f3[14][4:6]}-{f3[14][6:]}'
    r['nvpac_gift_lines'] = gifts_out; r['nvpac_line_forms'] = ';'.join(f'{f}:{n}' for f, n in sorted(forms.items()))
# Anthropic 2020-2024 for the pair: the lake extracts the measurement saved (own committees and conduit earmarks), whole word, as its rule
lake = HERE.parent / 'nvidia-side-20261130/lake'
CM = {'C00503185': 'khanna', 'C00561530': 'moolenaar', 'C00938795': 'moolenaar', 'C00583526': 'moolenaar'}
an_e = collections.Counter()
seen = 0
for f in sorted(lake.glob('*_202[024].tsv')):
    for x in csv.DictReader(open(f, newline='', encoding='utf-8'), delimiter='\t'):
        tgt = x['cmte_id'] if f.name.startswith('own') else x.get('other_id', '')
        if tgt in CM:
            seen += 1
            if re.search(r'\b(ANTHROPIC|ANTROPIC|ANTRHOPIC|ANTHROPICAI)\b', (x['employer'] + ' ' + x['occupation']).upper()):
                an_e[CM[tgt]] += float(x['transaction_amt'])
assert seen > 0
for r in out:
    r['an_2020_2024_usd'] = f'{an_e[r["member_key"]]:.2f}'
cols = list(out[0])
wr(T / 'nvside_summary.tsv', out, cols)
print('nvside tables written:', {r['member_key']: (r['nv_usd'], r['nv_people'], r['nv_gifts'], r['nv_median_gift'], r['an_median_gift']) for r in out},
      'top3', [(r['giver'], r['amount']) for r in top3], 'lake lines seen', seen)
