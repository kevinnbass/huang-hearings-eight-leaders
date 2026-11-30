#!/usr/bin/env python3
"""Checks: sums a second way, controls against the repository, the planted line, the second routes. Prints PASS/FAIL lines; exit 1 on any FAIL.
  python3 -I tools/checks.py      (runs tools/gifts.py --plant itself, which writes only to work/plant/)"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, json, glob, os, re, sys, subprocess, collections
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = _RCH
fails = 0
def check(ok, what, detail=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + (f'  [{detail}]' if detail else '')); fails += 0 if ok else 1
T = lambda p: list(csv.DictReader(open(os.path.join(O, p)), delimiter='\t'))
G = T('tables/gifts.tsv'); B = {b['member']: b for b in T('tables/by_member.tsv')}; L = T('tables/gifts_ld203.tsv')
# 1. by_member equals the sum of gifts.tsv (second sum, written independently)
tot = collections.defaultdict(float)
for g in G:
    if g['status'] != 'counted' or g['company_pac'] == 'yes': continue
    k = 'firmpac' if g['firm_pac'] == 'yes' else ('named' if g['named_for_client_that_quarter'] == 'yes' else 'other')
    tot[(g['member'], g['client_side'], k)] += float(g['amount'])
bad = [(m, s, k, tot[(m, s, k)], B[m][f'{s}_{k}_usd']) for m in B for s in ('anthropic', 'nvidia') for k in ('named', 'other', 'firmpac') if abs(tot[(m, s, k)] - float(B[m][f'{s}_{k}_usd'])) > 0.005]
check(not bad, 'by_member.tsv equals the counted rows of gifts.tsv, every member, side and kind', str(bad[:3]))
bad = [m for m in B for s in ('anthropic', 'nvidia') if abs(sum(float(B[m][f'{s}_{k}_usd']) for k in ('named', 'other', 'firmpac')) - float(B[m][f'{s}_total_usd'])) > 0.005]
check(not bad, 'each side total = named + other + firm PAC', str(bad))
# 2. an independent re-derivation of the LD-203 basis straight from the saved API pages (no code shared with gifts.py)
F = {}
for fp in glob.glob(os.path.join(O, 'raw/filings/*.json')):
    for f in json.load(open(fp))['results']:
        cn = f['client']['name'].upper()
        side = 'anthropic' if re.search(r'\bANTHROPIC\b', cn) else 'nvidia' if re.search(r'\bNVIDIA\b', cn) else None
        if not side: continue
        x = F.setdefault((f['registrant']['id'], side), dict(eff='9999', term='', q=collections.defaultdict(set)))
        if f['client'].get('effective_date'): x['eff'] = min(x['eff'], f['client']['effective_date'])
        if f.get('termination_date'): x['term'] = max(x['term'], f['termination_date'])
        per = {'first_quarter': 1, 'second_quarter': 2, 'third_quarter': 3, 'fourth_quarter': 4}.get(f['filing_period'])
        if per:
            for a in f.get('lobbying_activities') or []:
                for l in a.get('lobbyists') or []: x['q'][(f['filing_year'], per)].add(l['lobbyist']['id'])
COM = {'mast': ['MAST FOR CONGRESS', 'MAST VICTORY', 'VALOR PAC', 'BRIAN MAST'], 'meeks': ['GREGORY MEEKS', 'GREG MEEKS', 'MEEKS VICTORY', 'BUILD AMERICA PAC'],
       'crawford': ['CRAWFORD FOR CONGRESS', 'CRAWFORD VICTORY', 'RURAL AMERICA COUNTS'], 'himes': ['HIMES', 'BEEPAC'], 'moolenaar': ['MOOLENAAR', 'TULIP PAC'],
       'khanna': ['RO FOR CONGRESS', 'RO KHANNA'], 'scott': ['TIM SCOTT', 'TIMOTHY SCOTT', 'TIMOTHY EUGENE SCOTT', 'TOMORROW IS MEANINGFUL'], 'warren': ['WARREN FOR SENATE', 'ELIZABETH WARREN', 'FIGHT PAC', 'FIGHT AND WIN']}
latest = {}
reps = []
for fp in glob.glob(os.path.join(O, 'raw/ld203/reg*.json')):
    for r in json.load(open(fp))['results']:
        k = (r['registrant']['id'], (r.get('lobbyist') or {}).get('id') if r['filer_type'] == 'lobbyist' else 0, r['filing_year'], r['filing_period'])
        if k not in latest or r['dt_posted'] > latest[k]['dt_posted']: latest[k] = r
tot2 = collections.defaultdict(float); seen = set()
for r in latest.values():
    for it in r['contribution_items'] or []:
        t = (it['payee_name'] + ' ' + it['honoree_name']).upper()
        ms = [m for m, ws in COM.items() if any(re.search(r'\b' + w + r'\b', t) for w in ws)]
        if 'MILLER' in t or not ms: continue
        m = ms[0]; d = it['date']
        if d < '2023-01-01' or it['contribution_type'] != 'feca': continue
        for side in ('anthropic', 'nvidia'):
            x = F.get((r['registrant']['id'], side))
            if not x or not (x['eff'] <= d and (not x['term'] or d <= x['term'][:10])): continue
            key = (r['registrant']['id'], k, m, it['payee_name'].upper(), d, it['amount'])
            if r['filer_type'] == 'organization':
                kind = 'company' if r['registrant']['id'] in (401108320, 401109419) else 'firmpac'
            else:
                y, q = int(d[:4]), (int(d[5:7]) - 1) // 3 + 1
                kind = 'named' if r['lobbyist']['id'] in x['q'].get((y, q), ()) and d >= (x['eff'] if (y, q) == (int(x['eff'][:4]), (int(x['eff'][5:7]) - 1) // 3 + 1) else '0') else 'other'
            dk = (r['registrant']['id'], (r.get('lobbyist') or {}).get('id'), m, it['payee_name'].upper(), d, it['amount'])
            if dk in seen: continue
            seen.add(dk); tot2[(m, side, kind)] += float(it['amount'])
tot1 = collections.defaultdict(float)
for g in L:
    if g['status'] == 'not counted': continue
    k = 'company' if g['company_pac'] == 'yes' else 'firmpac' if g['firm_pac'] == 'yes' else 'named' if g['named_for_client_that_quarter'] == 'yes' else 'other'
    tot1[(g['member'], g['client_side'], k)] += float(g['amount'])
keys = set(tot1) | set(tot2)
bad = [(k, tot1[k], tot2[k]) for k in sorted(keys) if abs(tot1[k] - tot2[k]) > 0.005]
check(not bad, 'LD-203 basis re-derived from the raw pages by a second, independent reading gives the same dollars per member, side and kind', str(bad))
# 3. controls: the repository's figures (README; research/lobbyist_gifts.csv; data/money/rows/lobbyist_gifts.tsv), same window (2024-01-01 to 2026-06-30)
rep = list(csv.DictReader(open(os.path.join(REPO, 'research/lobbyist_gifts.csv'))))
rt = list(csv.DictReader(open(os.path.join(REPO, 'data/money/rows/lobbyist_gifts.tsv')), delimiter='\t'))
mine = [g for g in L if g['status'] == 'counted' and '2024-01-01' <= g['ld203_date'] <= '2026-06-30' and g['member'] in ('mast', 'moolenaar', 'crawford')]
def S(rows, m, s, f=lambda r: True): return round(sum(float(r['amount'] if 'amount' in r else r['amount_usd']) for r in rows if r['member'] == m and (r.get('client_side') or r.get('side')) == s and f(r)), 2)
for m, s, want in (('crawford', 'anthropic', 6000.0), ('crawford', 'nvidia', 1000.0), ('mast', 'nvidia', 13625.0), ('moolenaar', 'nvidia', 2875.0), ('mast', 'anthropic', 0.0), ('moolenaar', 'anthropic', 0.0)):
    check(S(mine, m, s) == want == S(rep, m, s), f'control: {m} {s} ${want:,.0f} (README / research/lobbyist_gifts.csv) reproduced, window 2024 - June 2026', f'mine {S(mine, m, s)}, repo csv {S(rep, m, s)}')
    tr = [r for r in rt if r['unit'] == m and r['side'] == s and r['kind'] == 'lobbyist_total']
    check(tr and abs(float(tr[0]['usd'] or 0) - want) < 0.005, f'control: {m} {s} equals data/money/rows/lobbyist_gifts.tsv total', tr[0]['usd'] if tr else 'none')
for m, s, want in (('crawford', 'anthropic', 3500.0), ('moolenaar', 'nvidia', 2625.0), ('mast', 'nvidia', 1500.0)):
    a = S(mine, m, s, lambda r: r['named_for_client_that_quarter'] == 'yes'); b = S(rep, m, s, lambda r: r['lobbyist_listed'] == 'yes')
    check(a == want == b, f'control: {m} {s} named lobbyists ${want:,.0f} reproduced', f'mine {a}, repo {b}')
ri = {(r['member'], r['date'], '%.2f' % float(r['amount_usd'])) for r in rep if r['side'] in ('anthropic', 'nvidia')}
mi = {(g['member'], g['ld203_date'], g['amount']) for g in mine}
check(ri == mi, 'control: item by item, the repository\'s 22 Anthropic/Nvidia rows = these rows in its window', f'only repo {sorted(ri - mi)}; only here {sorted(mi - ri)}')
extra = [g for g in L if g['status'] == 'counted' and g['member'] in ('mast', 'moolenaar', 'crawford') and g['ld203_date'] < '2024-01-01']
check(all(g['member'] == 'crawford' and g['giver'] == 'LINDSEY LEDWIN' for g in extra), 'difference from the repository outside its window explained: only Ledwin (Tiber Creek) $500 to Crawford, June 30, 2023 (the repository reads from 2024)', str([(g['member'], g['giver'], g['amount']) for g in extra]))
# 4. planted honoree line
r = subprocess.run([sys.executable, '-I', os.path.join(O, 'tools/gifts.py'), '--plant'], capture_output=True, text=True)
check('PLANT found' in r.stdout, 'control: a planted LD-203 item (Tiber Creek lobbyist, Himes for Congress, $777, May 5, 2026) is found and counted', r.stdout.strip().splitlines()[-1][:120] if r.stdout.strip() else r.stderr[-200:])
# 5. near matches all read; no honoree of the eight unbound
NF = T('tables/not_found.tsv')
check(all(n['read_as'] != 'UNREAD' for n in NF), f'all {len(NF)} near-match honoree/payee lines read (none is one of the eight)')
# 6. second routes: lake (2023-2025) and honoree search (2026)
lake = {l.split('\t')[0] for l in open(os.path.join(O, 'lake/ld203_lake.tsv'))}
miss = [g for g in L if g['status'] != 'not counted' and g['ld203_date'] < '2025-07-01' and g['ld203_filing_uuid'] not in lake]
check(not miss, 'every counted LD-203 item dated before July 2025 is also in the lake copy (lake.lda_contributions)', str([(g['member'], g['giver'], g['ld203_filing_uuid']) for g in miss][:5]))
ROST = {int(k.split('|')[1]) for k in json.load(open(os.path.join(O, 'work/roster.json')))}
reg = {r['filing_uuid'] for fp in glob.glob(os.path.join(O, 'raw/ld203/reg*-2026-*.json')) for r in json.load(open(fp))['results']}
hon = [r for fp in glob.glob(os.path.join(O, 'raw/honoree/*.json')) for r in json.load(open(fp))['results'] if r['registrant']['id'] in ROST]
check(hon and all(r['filing_uuid'] in reg for r in hon), f'2026: all {len(hon)} roster-firm reports found by the honoree search (8 names) are in the registrant pull')
# 7. every counted row has an FEC cross-check or a stated reason
nof = [g for g in G if g['status'] == 'counted' and not g['fec_filing_and_line'].startswith(('file', 'FEC bulk')) and not re.search(r'DOUBT|under \$200|not on Friends', g['note'])]
check(not nof, 'every counted gift is on the receiving committee\'s report, or the row says why not', str([(g['member'], g['giver']) for g in nof]))
# 8. saved pages hashed
import hashlib
man = [l.rstrip('\n').split('\t') for l in open(os.path.join(O, 'raw/MANIFEST.tsv'))]
badh = [m[0] for m in man if hashlib.sha256(open(os.path.join(O, m[0]), 'rb').read()).hexdigest() != m[1]]
check(not badh and len(man) == len(glob.glob(os.path.join(O, 'raw/*/*.json'))), f'raw/MANIFEST.tsv: {len(man)} saved API responses, sha256 match, none unlisted', str(badh[:3]))
print(f'{fails} FAIL'); sys.exit(1 if fails else 0)
